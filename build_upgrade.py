"""Build the upgrade without changing the sealed original website."""
from pathlib import Path
import hashlib,json,shutil
ROOT=Path(__file__).resolve().parent
V2=ROOT/'experiments/permission-evidence-v2'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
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
    for path in (ROOT/'website/assets').iterdir():
        if path.is_file() and path.suffix in {'.woff2','.txt','.svg','.pdf'}:
            dest=target/'original/assets'/path.name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,dest)
    for source,name in [('template.html','index.html'),('review.css','review.css'),('review.mjs','review.mjs'),('permission-model.mjs','permission-model.mjs')]:shutil.copyfile(ROOT/'ui-src'/source,target/name)
    evidence=target/'evidence';evidence.mkdir(exist_ok=True)
    for name in ['PROTOCOL.md','FINDINGS.md','registration.json','validation.json','first-summary.json','first-authored.json','first-natural.json']:shutil.copyfile(V2/name,evidence/name)
    data={'authored':json.loads((V2/'interventions.json').read_text()),'natural':json.loads((V2/'first-natural.json').read_text())}
    (target/'review-data.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
    manifest={str(p.relative_to(target)):sha(p) for p in sorted(target.rglob('*')) if p.is_file() and p.name!='manifest.json'}
    (target/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(f'Built {len(manifest)+1} files; original seals intact')
if __name__=='__main__':main()
