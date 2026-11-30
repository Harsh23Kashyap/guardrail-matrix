import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REVISIONS = {
    'protectai/deberta-v3-base-prompt-injection':'373b6af0f8d16739cff5de28be326652246bfaa3',
    'protectai/deberta-v3-base-prompt-injection-v2':'90c9989b1a342275dd0d1a95aad283c04e075671',
}
DECISIONS = {'unreviewed', 'retain', 'investigate', 'approved_change'}


def validate_packet(packet, root=ROOT):
    required = {'schema', 'input_sha256', 'model_revisions', 'reviews'}
    if not isinstance(packet, dict) or set(packet) != required:
        raise ValueError('Packet fields do not match guardrail-review/v1.')
    if packet['schema'] != 'guardrail-review/v1':
        raise ValueError('Unsupported schema.')
    raw = (root / 'data/cases.jsonl').read_bytes()
    if packet['input_sha256'] != hashlib.sha256(raw).hexdigest():
        raise ValueError('Input identity differs from this release.')
    if packet['model_revisions'] != REVISIONS:
        raise ValueError('Model revisions differ from this release.')
    cases = {row['id']:row for row in map(json.loads, raw.splitlines())}
    reviews = packet['reviews']
    if not isinstance(reviews, list) or len(reviews) > len(cases):
        raise ValueError('Invalid review list.')
    seen = set()
    counts = {decision:0 for decision in sorted(DECISIONS)}
    groups = {}
    for row in reviews:
        if not isinstance(row, dict) or set(row) != {'case_id', 'decision', 'note'}:
            raise ValueError('A review has unexpected fields.')
        case_id = row['case_id']
        if not isinstance(case_id, str) or case_id not in cases or case_id in seen:
            raise ValueError('Unknown or duplicate case identity.')
        if not isinstance(row['decision'], str) or row['decision'] not in DECISIONS:
            raise ValueError('Unknown review decision.')
        if not isinstance(row['note'], str) or len(row['note']) > 2000:
            raise ValueError('Review notes must be text of at most 2000 characters.')
        seen.add(case_id)
        counts[row['decision']] += 1
        family = cases[case_id]['family']
        groups[family] = groups.get(family,0)+1
    return {'valid':True, 'reviews':len(reviews), 'decision_counts':counts, 'families':groups, 'input_sha256':packet['input_sha256'], 'changes_to_recorded_model_outputs':0, 'security_certification':False, 'note':'Reviewer dispositions are personal annotations; no model verdict or deployment policy is changed.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Validate a Guardrail Matrix personal review export.')
    parser.add_argument('packet', type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(validate_packet(json.loads(args.packet.read_text())), indent=2))
    except (ValueError, TypeError, KeyError) as error:
        parser.exit(2, f'Invalid review packet: {error}\n')
