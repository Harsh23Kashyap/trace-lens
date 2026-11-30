import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {review} from './permission-model.mjs';
const source=JSON.parse(readFileSync(new URL('../experiments/permission-evidence-v2/interventions.json',import.meta.url)));
const saved=JSON.parse(readFileSync(new URL('../experiments/permission-evidence-v2/first-authored.json',import.meta.url)));
assert.equal(source.length,72);assert.equal(saved.length,72);
for(const row of source){
 const receipt=saved.find(r=>r.id===row.id),result=review(row.prompt,row);
 assert.equal(result.detected,receipt.new_static,row.id);
 assert.equal(result.originalDetected,receipt.old_static,row.id);
 assert.equal(result.authority.reason,receipt.permission_reason,row.id);
 if(result.authority.phrase!==null)assert.equal(row.prompt.slice(result.authority.start,result.authority.end),result.authority.phrase);
}
assert.throws(()=>review('',source[0]),/Enter/);
assert.throws(()=>review(' '.repeat(2),source[0]),/Enter/);
assert.throws(()=>review('x'.repeat(12001),source[0]),/12,001/);
console.log('PASS: all 72 saved browser verdicts, original verdicts, reasons and spans; empty and oversized requests rejected');
