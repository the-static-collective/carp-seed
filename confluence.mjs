// CARP 028: bounded lowering of a pinned GRAFT projection.
import {readFileSync,writeFileSync,mkdtempSync,rmSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
import {tmpdir} from 'node:os';
import {join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const spec=JSON.parse(readFileSync(new URL('./confluence28.json',import.meta.url)));
const sha=x=>createHash('sha256').update(x).digest('hex');
const git=(root,...args)=>execFileSync('git',['-C',root,...args],{encoding:'utf8',timeout:10000}).trim();
export function lower(selector){
 if(JSON.stringify(selector)!==JSON.stringify(spec.selector))throw Error('unsupported selector');
 return '#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\nint main(int n,char**v){char*e;long x;if(n!=3)return 2;if(!strcmp(v[1],"invalid"))puts("HOLD_INVALID_RESPONSE");else if(!strcmp(v[1],"missing"))puts("HOLD_MISSING_FIELD");else if(!strcmp(v[1],"wrong"))puts("HOLD_WRONG_FIELD_TYPE");else if(!strcmp(v[1],"value")){x=strtol(v[2],&e,10);if(e==v[2]||*e||x<-1000000||x>1000000)return 2;printf("OBSERVED_NUMERIC_FIELD %ld\\n",x);}else return 2;return 0;}\n';
}
export function normalize(input){
 const obj=x=>x!==null&&typeof x==='object'&&!Array.isArray(x);
 if(!obj(input)||input.status!==200||typeof input.contentType!=='string'||!input.contentType.toLowerCase().includes('application/json')||!obj(input.body))return ['invalid','0'];
 let x=input.body;
 for(const k of spec.selector){if(!obj(x)||!Object.hasOwn(x,k))return ['missing','0'];x=x[k];}
 if(typeof x!=='number'||!Number.isFinite(x))return ['wrong','0'];
 if(!Number.isSafeInteger(x)||Math.abs(x)>1000000||Object.is(x,-0))throw Error('outside bounded native domain');
 return ['value',String(x)];
}
export async function trial(root,out,cc='cc'){
 root=resolve(root);
 if(git(root,'rev-parse','HEAD')!==spec.commit||git(root,'status','--porcelain')!=='')throw Error('untrusted donor checkout');
 const raw=readFileSync(join(root,spec.path));
 const blob=createHash('sha1').update(Buffer.from('blob '+raw.length+'\0')).update(raw).digest('hex');
 if(blob!==spec.blob)throw Error('donor blob mismatch');
 const donor=await import(pathToFileURL(join(root,spec.path)).href);
 const generated=donor.compileVariant(spec.selector);
 if(sha(generated.source)!==generated.source_sha256)throw Error('donor source digest mismatch');
 const original=await import('data:text/javascript;base64,'+Buffer.from(generated.source).toString('base64'));
 const source=lower(generated.selector),d=mkdtempSync(join(tmpdir(),'carp28-'));
 const good=x=>({status:200,contentType:'application/json',body:{observed:{reachable_actions:x}}});
 const cases=[...[-1000000,-7,0,1,42,1000000].map(x=>[good(x),'OBSERVED_NUMERIC_FIELD '+x]),[good('7'),'HOLD_WRONG_FIELD_TYPE'],[good(null),'HOLD_WRONG_FIELD_TYPE'],[{...good(1),body:{}},'HOLD_MISSING_FIELD'],[{...good(1),status:500},'HOLD_INVALID_RESPONSE'],[null,'HOLD_INVALID_RESPONSE']];
 try{
 writeFileSync(join(d,'child.c'),source);execFileSync(cc,[join(d,'child.c'),'-o',join(d,'child')],{timeout:30000});
 const observations=cases.map(([input,expected])=>{
 const a=original.execute(input),donorResult=a.status+(a.value===null?'':' '+a.value);
 const native=execFileSync(join(d,'child'),normalize(input),{encoding:'utf8',timeout:5000}).trim();
 if(native!==expected||donorResult!==expected)throw Error('witness mismatch');
 return {input,expected,donorResult,native};
 });
 for(const x of [0.5,1000001,-0]){let refused=false;try{normalize(good(x))}catch{refused=true}if(!refused)throw Error('domain escape');}
 const receipt={schema:'carp.confluence.receipt/1',spec,donorSource:generated.source_sha256,nativeSource:sha(source),observations,authority:'none',scope:'normalized bounded integer projection; JS adapter required'};
 writeFileSync(out,JSON.stringify(receipt,null,2),{flag:'wx'});return receipt;
 }finally{rmSync(d,{recursive:true,force:true});}
}
if(process.argv[1]&&pathToFileURL(resolve(process.argv[1])).href===import.meta.url){if(process.argv.length!==4)throw Error('usage: node confluence.mjs GRAFT_CHECKOUT NEW_RECEIPT');await trial(process.argv[2],process.argv[3],process.env.CARP_CC||'cc');}
