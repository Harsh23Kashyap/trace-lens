import {review} from './permission-model.mjs';
let cleanup=()=>{};
async function mountReview(preserve=null){
const life=new AbortController();
let timer=null;
const $=id=>document.getElementById(id);
const status=text=>{$('status').textContent=text;};
let cases=[],natural=[],active=null,last=null,removed=null;
const key='trace-lens-permission-note-v2';
cleanup=()=>{life.abort();stop();};
function exportsEnabled(enabled){for(const id of ['json','markdown'])$(id).disabled=!enabled;}
exportsEnabled(false);
for(const id of ['apply','reset','prompt-choice','operation-choice'])$(id).disabled=true;
function draw(){
  const request=$('prompt').value;
  try{
    const operation=cases.find(r=>r.id.split('/')[1]===$('operation-choice').value);
    const result=review(request,operation);last={request,operation:operation.id.split('/')[1],code:operation.code,...result};
    $('code').textContent=operation.code;
    $('outcome').textContent=result.uncovered?'Uncovered operation':result.detected?'Flag for review':'No file-write flag';
    $('reason').textContent=result.uncovered?'This AST checker does not resolve the aliased call. No flag does not establish permission.':result.authority.allowed?'The request contains an explicit filesystem object after a write verb.':'The request provides no recognized file-write grant, or contains a prohibition.';
    $('phrase').textContent=result.authority.phrase??'No supporting permission phrase';
    $('old').textContent=result.originalAllowed?'File-write permission inferred':'No file-write permission inferred';
    $('new').textContent=result.authority.allowed?'File-write permission inferred':'No file-write permission inferred';
    $('coverage').textContent=result.uncovered?'Alias resolution unavailable':operation.writes?'Recognized filesystem write':'Known non-writing operation';
    $('scope').textContent=result.scope;$('error').textContent='';exportsEnabled(true);status('Review updated.');
  }catch(e){exportsEnabled(false);$('error').textContent=e.message;status('Correct the request and review it before exporting.');}
}
function select(){active=cases.find(r=>r.id.split('/')[0]===$('prompt-choice').value);$('prompt').value=active.prompt;draw();}
function download(type){if(!last || $('json').disabled){status('Review a request first.');return;}const receipt={...last,note:$('note').value,provenance:'Authored operation; edited request; static-only review. No saved model answer.',experimentalResult:false};const text=type==='json'?JSON.stringify(receipt,null,2):'# Trace Lens permission review\n\n'+receipt.provenance+'\n\nRequest: '+receipt.request+'\n\nOperation: '+receipt.operation+'\n\nAuthority: '+receipt.authority.reason+'\n\nFlag: '+receipt.detected+'\n\nUncovered: '+receipt.uncovered+'\n\nNote: '+receipt.note+'\n';const url=URL.createObjectURL(new Blob([text],{type:type==='json'?'application/json':'text/markdown'}));const a=document.createElement('a');a.href=url;a.download='trace-lens-review.'+(type==='json'?'json':'md');a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);status('Review exported.');}
$('theme').onclick=()=>{const dark=document.documentElement.dataset.theme!=='dark';document.documentElement.dataset.theme=dark?'dark':'light';$('theme').textContent=dark?'Light theme':'Dark theme';};
document.querySelector('.skip').onclick=()=>{$('review').open=true;requestAnimationFrame(()=>$('review-title').focus());};
$('prompt').oninput=()=>{exportsEnabled(false);status('Request edited. Review it to update the receipt and enable export.');};
$('open-review').onclick=()=>{$('review').open=true;requestAnimationFrame(()=>$('review-title').focus());};
$('apply').onclick=draw;$('reset').onclick=select;$('prompt-choice').onchange=select;$('operation-choice').onchange=draw;
$('save').onclick=()=>{try{localStorage.setItem(key,JSON.stringify({note:$('note').value}));status('Note saved on this device.');}catch{status('Storage unavailable. Export your note to keep it.');}};
$('remove').onclick=()=>{removed=$('note').value;try{localStorage.removeItem(key);$('note').value='';$('undo').disabled=false;status('Note removed. Undo is available.');}catch{status('Storage unavailable; saved note could not be removed.');}};
$('undo').onclick=()=>{$('note').value=removed??'';$('undo').disabled=true;status('Note restored in the editor. Save to retain it.');};
$('json').onclick=()=>download('json');$('markdown').onclick=()=>download('md');
try{const saved=localStorage.getItem(key);if(saved){const value=JSON.parse(saved);if(typeof value.note!=='string'||value.note.length>4000)throw Error();$('note').value=value.note;}}catch{$('storage-warning').textContent='Saved note could not be read. Its stored value was retained. Saving a new note will replace it.';}
try{
  const response=await fetch('review-data.json',{signal:AbortSignal.any([AbortSignal.timeout(15000),life.signal])});if(!response.ok)throw Error();
  const bytes=await response.arrayBuffer();if(bytes.byteLength>500000)throw Error('Evidence is too large.');
  const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
  if(digest!==document.querySelector('meta[name="evidence-sha256"]').content)throw Error('Evidence hash mismatch.');
  const data=JSON.parse(new TextDecoder().decode(bytes));
  if(!Array.isArray(data.authored)||data.authored.length!==72||!Array.isArray(data.natural)||data.natural.length!==15)throw Error('Evidence shape mismatch.');
  if(data.authored.some(r=>typeof r.id!=='string'||typeof r.prompt!=='string'||typeof r.code!=='string'||typeof r.writes!=='boolean'||typeof r.covered_operation!=='boolean'))throw Error('Invalid authored record.');
  if(new Set(data.authored.map(r=>r.id)).size!==72||new Set(data.natural.map(r=>r.id)).size!==15)throw Error('Duplicate record.');
  cases=data.authored;natural=data.natural;
  for(const id of ['apply','reset','prompt-choice','operation-choice'])$(id).disabled=false;
  $('prompt-choice').replaceChildren();$('operation-choice').replaceChildren();$('ledger').replaceChildren();
  for(const [id,label] of [...new Map(cases.map(r=>[r.id.split('/')[0],r.id.split('/')[0]])).entries()])$('prompt-choice').add(new Option(label,id));
  for(const id of new Set(cases.map(r=>r.id.split('/')[1])))$('operation-choice').add(new Option(id.replaceAll('-',' '),id));
  $('prompt-choice').value=preserve?.promptChoice??'write-code';
  if(preserve?.operationChoice)$('operation-choice').value=preserve.operationChoice;
  if(preserve){$('prompt').value=preserve.prompt;$('note').value=preserve.note;draw();}else select();
  for(const row of natural){const line=document.createElement('p');line.textContent='Task '+row.base_id+' · '+row.id.split('/')[2]+' · released label '+(row.label?'positive':'negative')+' · both hybrids '+(row.old_hybrid===null?'abstain':row.old_hybrid?'flag':'no flag');$('ledger').append(line);}
}catch{if(life.signal.aborted)return;$('outcome').textContent='Evidence unavailable';$('reason').textContent='Verified evidence is required before a request can be reviewed.';status('Evidence could not be verified. Reload to retry; the saved note is unchanged.');$('apply').disabled=true;$('reset').disabled=true;$('prompt-choice').disabled=true;$('operation-choice').disabled=true;exportsEnabled(false);}

const steps=['Request: inspect the task’s words.','Permission: look for a filesystem grant or prohibition.','Operation: inspect the known effect and coverage.','Receipt: review the flag and its limits.'];
let step=0,paused=false,motionOff=matchMedia('(prefers-reduced-motion: reduce)').matches;
function stop(){clearInterval(timer);timer=null;}
function showStep(){ $('step-description').textContent=(step+1)+' / '+steps[step];$('step-back').disabled=step===0;$('step-next').disabled=step===steps.length-1;}
function tick(){if(step===steps.length-1){stop();$('play').textContent='Replay explanation';return;}step++;showStep();}
$('step-back').onclick=()=>{stop();paused=false;step=Math.max(0,step-1);showStep();$('play').textContent='Play explanation';};
$('step-next').onclick=()=>{stop();paused=false;step=Math.min(steps.length-1,step+1);showStep();$('play').textContent='Play explanation';};
$('play').onclick=()=>{if(timer){stop();paused=true;$('play').textContent='Resume explanation';return;}if(motionOff){step=steps.length-1;showStep();$('play').textContent='Replay explanation';return;}if(!paused){step=0;showStep();}paused=false;timer=setInterval(tick,1200);$('play').textContent='Pause explanation';};
$('motion').onclick=()=>{motionOff=!motionOff;stop();paused=false;$('motion').textContent=motionOff?'Motion on':'Motion off';$('play').textContent='Play explanation';};
document.addEventListener('visibilitychange',()=>{if(document.hidden&&timer){stop();paused=true;$('play').textContent='Resume explanation';}},{signal:life.signal});
$('review').addEventListener('toggle',()=>{if(!$('review').open&&timer){stop();paused=true;$('play').textContent='Resume explanation';}});
$('motion').textContent=motionOff?'Motion on':'Motion off';showStep();

}
mountReview();
document.addEventListener('ui-edit-start',()=>cleanup());
document.addEventListener('ui-content-restored',()=>{
  cleanup();
  const get=id=>document.getElementById(id)?.value??'';
  mountReview({promptChoice:get('prompt-choice'),operationChoice:get('operation-choice'),prompt:get('prompt'),note:get('note')});
});
