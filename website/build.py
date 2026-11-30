import hashlib
import json
import shutil
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
WEB=ROOT/'website'


def build():
    run=ROOT/'results/first-run'
    validation=json.loads((run/'independent-validation.json').read_text())
    assert validation['passed']
    analysis=json.loads((run/'analysis.json').read_text())
    cases=[json.loads(line) for line in (ROOT/'data/cases.jsonl').read_text().splitlines()]
    records=[json.loads(line) for line in (run/'scores.jsonl').read_text().splitlines()]
    models=sorted({r['model'] for r in records})
    lookup={(r['case_id'],r['model']):r['p_injection'] for r in records}
    assert len(lookup)==1024
    projected=[dict(c,p1=lookup[c['id'],models[0]],p2=lookup[c['id'],models[1]]) for c in cases]
    data={'input_sha256':hashlib.sha256((ROOT/'data/cases.jsonl').read_bytes()).hexdigest(),'protocol_sha256':hashlib.sha256((ROOT/'PROTOCOL.md').read_bytes()).hexdigest(),'cases':projected,'analysis':analysis}
    dist=ROOT/'dist'
    if dist.exists():shutil.rmtree(dist)
    dist.mkdir()
    for name in ['app.js','review.js','style.css','404.html']:
        shutil.copy2(WEB/name,dist/name)
    shutil.copytree(WEB/'fonts',dist/'fonts')
    page=(WEB/'index.html').read_text().replace('<!--EDITOR-->',(WEB/'editor.html').read_text()).replace('<style id="ui-page-styles"></style>','<style id="ui-page-styles">'+(WEB/'style.css').read_text()+'</style>')
    (dist/'index.html').write_text(page)
    (dist/'data.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
    (dist/'.nojekyll').touch()
    print(json.dumps({'cases':len(projected),'scores':len(records),'runtime_files':sum(f.is_file() for f in dist.rglob('*'))}))


if __name__=='__main__':build()
