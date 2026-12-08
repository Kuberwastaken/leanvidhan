/* The site turns edited words into clauses. Make 4,000 random edits, run the clauses, and check that the edited words come back. Needs site/dist. */
import fs from 'node:fs';
globalThis.document={body:{dataset:{up:''}},createElement:()=>({}),documentElement:{dataset:{}},getElementById:()=>null};globalThis.window=globalThis;globalThis.matchMedia=()=>({matches:false});globalThis.addEventListener=()=>{};
const P=await import('../site/play.js'),E=await import('../site/engine.js');
const L=JSON.parse(fs.readFileSync('site/dist/law.json','utf8'));let s=7;const r=n=>(s=(s*48271)%2147483647)%n;
const W=['health','shall not','(9) New clause.\n','may','sixteen years','"quoted"','a \\ slash'];let n=0,bad=0,sub=0;
for(let k=0;k<4000;k++){const ids=Object.keys(L.law).filter(i=>L.law[i]);const id=ids[r(ids.length)];let t=L.law[id];const m=1+r(3);for(let j=0;j<m;j++){const a=r(t.length),b=Math.min(t.length,a+r(40)),o=r(3);t=o===0?t.slice(0,a)+W[r(W.length)]+t.slice(a):o===1?t.slice(0,a)+t.slice(b):t.slice(0,a)+W[r(W.length)]+t.slice(b)}
 const C=P.clauses(id,L.law[id],t);if(t===L.law[id])continue;n++;const src='bill MyBill "x" at 20270101 where'+C.map((c,i)=>`\n  clause "${i+2}" ${c}`).join('');if(C[0]?.includes(' substitute '))sub++;
 try{const x=E.enact(E.parse(src),L.law);const want=t.trim()?t:null;if(!x.ok||x.after[id]!==want){bad++;if(bad<4)console.log(id,src.slice(0,300),x.steps.filter(y=>!y.ok))}}catch(e){bad++;if(bad<4)console.log(id,String(e),src.slice(0,300))}}
console.log('edits',n,'wrong',bad,'fell back to the whole text',sub);
if (bad || n < 3000) process.exit(1);
