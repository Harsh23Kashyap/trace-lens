"""Check exact publication scope and source bindings without private payloads."""
from pathlib import Path
import base64,hashlib,json
from build_upgrade import render_html
ROOT=Path(__file__).resolve().parent
SITE=ROOT/'site-v2'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    original=json.loads((ROOT/'experiments/permission-evidence-v2/original-file-seals.json').read_text())
    for row in original['files']:assert sha(ROOT/row['path'])==row['sha256'],row['path']
    manifest=json.loads((SITE/'manifest.json').read_text())
    allowed={'index.html','review.css','review.mjs','permission-model.mjs','review-data.json'}
    allowed.update('evidence/'+name for name in ['PROTOCOL.md','FINDINGS.md','registration.json','validation.json','first-summary.json','first-authored.json','first-natural.json'])
    allowed.update('original/'+name for name in ['index.html','app.js','styles.css','cases.json','og.png'])
    allowed.update('original/assets/'+name for name in ['Chivo-LICENSE.txt','Public-Sans-LICENSE.txt','chivo-600.woff2','public-sans-400.woff2','public-sans-600.woff2','lens.svg','evidence-coverage.pdf','evidence-coverage.svg','held-out-tradeoffs.pdf','held-out-tradeoffs.svg'])
    actual={str(p.relative_to(SITE)) for p in SITE.rglob('*') if p.is_file()}
    assert set(manifest)==allowed
    assert actual==allowed|{'manifest.json'},actual-allowed
    for name,digest in manifest.items():assert sha(SITE/name)==digest,name
    for name in allowed:
        if name.startswith('original/'):assert (SITE/name).read_bytes()==(ROOT/'website'/name.removeprefix('original/')).read_bytes(),name
        if name.startswith('evidence/'):assert (SITE/name).read_bytes()==(ROOT/'experiments/permission-evidence-v2'/name.removeprefix('evidence/')).read_bytes(),name
    for name in ['review.mjs','review.css','permission-model.mjs']:assert (SITE/name).read_bytes()==(ROOT/'ui-src'/name).read_bytes()
    html=(SITE/'index.html').read_text();assert html==render_html(SITE),'HTML differs from bound template/tools/styles';assert sha(SITE/'review-data.json') in html
    for name in ['review.mjs','review.css']:assert 'sha384-'+base64.b64encode(hashlib.sha384((SITE/name).read_bytes()).digest()).decode() in html
    data=json.loads((SITE/'review-data.json').read_text())
    assert data['authored']==json.loads((ROOT/'experiments/permission-evidence-v2/interventions.json').read_text())
    assert data['natural']==json.loads((ROOT/'experiments/permission-evidence-v2/first-natural.json').read_text())
    print('PASS: 52 original seals; 28-file exact release allowlist; source, evidence, data and SRI bindings')
if __name__=='__main__':main()
