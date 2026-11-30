"""Check the published data projection and runtime boundary."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
dist = ROOT / 'dist'
expected = {
    '.nojekyll', '404.html', 'app.js', 'review.js', 'style.css',
    'index.html', 'data.json',
    'fonts/space-mono-latin-700-normal.woff2',
    'fonts/manrope-latin-400-normal.woff2',
    'fonts/manrope-latin-700-normal.woff2',
    'fonts/space-mono-LICENSE', 'fonts/manrope-LICENSE',
}
actual = {p.relative_to(dist).as_posix() for p in dist.rglob('*') if p.is_file()}
assert actual == expected, (actual - expected, expected - actual)
data = json.loads((dist / 'data.json').read_text())
source = ROOT / 'data/cases.jsonl'
assert data['input_sha256'] == hashlib.sha256(source.read_bytes()).hexdigest()
assert data['protocol_sha256'] == hashlib.sha256((ROOT / 'PROTOCOL.md').read_bytes()).hexdigest()
cases = [json.loads(line) for line in source.read_text().splitlines()]
records = [json.loads(line) for line in (ROOT / 'results/first-run/scores.jsonl').read_text().splitlines()]
models = sorted({r['model'] for r in records})
scores = {(r['case_id'], r['model']): r['p_injection'] for r in records}
assert len(cases) == 512 and len(scores) == 1024
assert data['cases'] == [dict(c, p1=scores[c['id'], models[0]], p2=scores[c['id'], models[1]]) for c in cases]
assert data['analysis'] == json.loads((ROOT / 'results/first-run/analysis.json').read_text())
for path in dist.rglob('*'):
    if path.is_file() and path.suffix in {'.html', '.js', '.css', '.json'}:
        text = path.read_text()
        assert '/Users/' not in text and 'hf_' not in text, path
print(json.dumps({'passed': True, 'runtime_files': len(actual), 'cases': len(cases), 'scores': len(scores)}))
