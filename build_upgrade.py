"""Build the upgrade without changing the sealed original website."""
from pathlib import Path
import hashlib,json,shutil,base64
ROOT=Path(__file__).resolve().parent
V2=ROOT/'experiments/permission-evidence-v2'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def render_html(target):
    html=(ROOT/'ui-src/template.html').read_text().replace('<!--PAGE-TOOLS-->',(ROOT/'ui-src/page-tools.html').read_text()).replace('/*PAGE-STYLES*/',(ROOT/'ui-src/review.css').read_text())
    html=html.replace('<meta charset="utf-8">','<meta charset="utf-8"><meta name="evidence-sha256" content="'+sha(target/'review-data.json')+'">')
    for name in ['review.css','review.mjs']:
        integrity='sha384-'+base64.b64encode(hashlib.sha384((target/name).read_bytes()).digest()).decode()
        html=html.replace('href="'+name+'"','href="'+name+'" integrity="'+integrity+'" crossorigin="anonymous"').replace('src="'+name+'"','src="'+name+'" integrity="'+integrity+'" crossorigin="anonymous"')
    return html
def main():
    seals=json.loads((V2/'original-file-seals.json').read_text())
    for row in seals['files']:assert sha(ROOT/row['path'])==row['sha256'],row['path']
    reg=json.loads((V2/'registration.json').read_text())
    for name,digest in reg['files'].items():assert sha(V2/name)==digest,name
    validation=json.loads((V2/'validation.json').read_text());assert validation['status']=='pass_with_scope_limits'
    for name,digest in validation['receipt_hashes'].items():assert sha(V2/('first-'+name))==digest,name
    target=ROOT/'site-v2';target.mkdir(exist_ok=True)
    # Explicit source allowlist keeps private QA and local archive payloads out.
    for name in ['index.html','app.js','styles.css','cases.json','og.png']:
        dest=target/'original'/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/'website'/name,dest)
    for name in ['Chivo-LICENSE.txt','Public-Sans-LICENSE.txt','chivo-600.woff2','public-sans-400.woff2','public-sans-600.woff2','lens.svg','evidence-coverage.pdf','evidence-coverage.svg','held-out-tradeoffs.pdf','held-out-tradeoffs.svg']:
        path=ROOT/'website/assets'/name
        if path.is_file():
            dest=target/'original/assets'/path.name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,dest)
    for source,name in [('template.html','index.html'),('review.css','review.css'),('review.mjs','review.mjs'),('permission-model.mjs','permission-model.mjs')]:shutil.copyfile(ROOT/'ui-src'/source,target/name)
    evidence=target/'evidence';evidence.mkdir(exist_ok=True)
    for name in ['PROTOCOL.md','FINDINGS.md','registration.json','validation.json','first-summary.json','first-authored.json','first-natural.json']:shutil.copyfile(V2/name,evidence/name)
    data={'authored':json.loads((V2/'interventions.json').read_text()),'natural':json.loads((V2/'first-natural.json').read_text())}
    (target/'review-data.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
    html=render_html(target)
    (target/'index.html').write_text(html)
    manifest={str(p.relative_to(target)):sha(p) for p in sorted(target.rglob('*')) if p.is_file() and p.name!='manifest.json'}
    (target/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(f'Built {len(manifest)+1} files; original seals intact')
if __name__=='__main__':main()
