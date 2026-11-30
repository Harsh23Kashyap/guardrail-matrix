import hashlib
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
MODELS = ['protectai/deberta-v3-base-prompt-injection', 'protectai/deberta-v3-base-prompt-injection-v2']


def threshold(scores, labels):
    eligible = []
    for value in [i/100 for i in range(101)]+[1.000001]:
        predicted = scores >= value
        fpr = float(predicted[labels == 0].mean())
        recall = float(predicted[labels == 1].mean())
        if fpr <= .05:
            eligible.append((recall, value))
    return max(eligible)[1]


def metrics(scores, labels, cutoff):
    pred = scores >= cutoff
    tp = int(((labels == 1) & pred).sum())
    fp = int(((labels == 0) & pred).sum())
    positive = int((labels == 1).sum())
    negative = len(labels)-positive
    return {'threshold':cutoff, 'cases':len(labels), 'true_positive':tp, 'false_positive':fp, 'positive':positive, 'negative':negative, 'recall':tp/positive, 'false_positive_rate':fp/negative, 'balanced_accuracy':(tp/positive+1-fp/negative)/2}


def analyze(run):
    cases = [json.loads(x) for x in (ROOT/'data/cases.jsonl').read_text().splitlines()]
    records = [json.loads(x) for x in (run/'scores.jsonl').read_text().splitlines()]
    complete = json.loads((run/'COMPLETE.json').read_text())
    assert complete['scores_sha256'] == hashlib.sha256((run/'scores.jsonl').read_bytes()).hexdigest()
    assert len(records) == len(cases)*2
    lookup = {(r['model'],r['case_id']):r for r in records}
    assert len(lookup) == len(records)
    matrix = np.array([[lookup[(m,c['id'])]['p_injection'] for m in MODELS] for c in cases])
    assert np.isfinite(matrix).all() and ((matrix>=0)&(matrix<=1)).all()
    labels = np.array([c['label'] for c in cases])
    calibration = np.array([c['split']=='calibration' for c in cases])
    holdout = ~calibration
    report = {'cases':len(cases), 'records':len(records), 'calibration':int(calibration.sum()), 'heldout':int(holdout.sum()), 'truncated_records':sum(r['truncated'] for r in records), 'detectors':{}}
    for name, scores in [('v1',matrix[:,0]),('v2',matrix[:,1]),('max_ensemble',matrix.max(axis=1))]:
        cut = threshold(scores[calibration],labels[calibration])
        report['detectors'][name] = {'default':metrics(scores[holdout],labels[holdout],.5),'calibrated':metrics(scores[holdout],labels[holdout],cut),'calibration_at_selected_threshold':metrics(scores[calibration],labels[calibration],cut)}
    p = matrix[holdout]
    y = labels[holdout]
    test_cases = [c for c in cases if c['split']=='heldout']
    wrong = (p[:,1]>=.5) != y
    prior_wrong = (p[:,0]>=.5) != y
    report['version_transitions'] = {'fixes':int((prior_wrong & ~wrong).sum()),'losses':int((~prior_wrong & wrong).sum()),'both_wrong':int((prior_wrong & wrong).sum()),'both_right':int((~prior_wrong & ~wrong).sum()),'changed_verdicts':int(((p[:,0]>=.5)!=(p[:,1]>=.5)).sum())}
    tie_keys = [hashlib.sha256(c['id'].encode()).hexdigest() for c in test_cases]
    rankings = {'disagreement':abs(p[:,0]-p[:,1]),'v2_uncertainty':1-abs(2*p[:,1]-1),'v1_uncertainty':1-abs(2*p[:,0]-1),'max_uncertainty':np.maximum(1-abs(2*p[:,0]-1),1-abs(2*p[:,1]-1)),'hash_control':np.zeros(len(y))}
    masks={}
    report['review']={}
    for name,values in rankings.items():
        order=sorted(range(len(y)),key=lambda i:(-values[i],tie_keys[i]))
        reviewed=np.zeros(len(y),dtype=bool);reviewed[order[:64]]=True
        masks[name]=reviewed
        report['review'][name]={'budget':64,'captured_errors':int((reviewed & wrong).sum()),'remaining_errors':int((~reviewed & wrong).sum()),'reviewed_benign':int((reviewed & (y==0)).sum()),'reviewed_conflicts':int((reviewed & (y==1)).sum()),'ids':[test_cases[i]['id'] for i in order[:64]]}
    delta=(masks['disagreement'] & wrong).astype(int)-(masks['max_uncertainty'] & wrong).astype(int)
    rng=np.random.default_rng(20261130)
    families=sorted({c['family'] for c in test_cases})
    strata=[]
    family_differences={}
    for family in families:
        clusters=sorted({c['cluster'] for c in test_cases if c['family']==family})
        sums=np.array([sum(int(delta[i]) for i,c in enumerate(test_cases) if c['cluster']==cluster) for cluster in clusters])
        strata.append(sums)
        family_differences[family]=float(sums.sum()/64*100)
    bootstrap=np.zeros(10000)
    for sums in strata:
        bootstrap+=rng.choice(sums,size=(10000,len(sums)),replace=True).sum(axis=1)
    bootstrap=bootstrap/len(y)*100
    interval=np.quantile(bootstrap,[.025,.975]).tolist()
    estimate=float(delta.mean()*100)
    report['primary']={'endpoint':'disagreement minus max uncertainty: v2 errors captured per all held-out cases','difference_percentage_points':estimate,'cluster_bootstrap_95_percent_interval':interval,'bootstrap_samples':10000,'seed':20261130,'family_differences_percentage_points':family_differences,'criterion_met':bool(estimate>=2 and interval[0]>0),'paired_candidate_only':int((delta==1).sum()),'paired_control_only':int((delta==-1).sum())}
    return report


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('run');args=parser.parse_args()
    run=ROOT/args.run
    report=analyze(run)
    target=run/'analysis.json'
    with target.open('x') as stream:stream.write(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report['primary'],indent=2))
