// Checks for scale-to-stock.html. Run:  node check-page.js
// It reads the page and sample.txt, changes no files, and keeps its test "memory" to itself.
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const read=name=>fs.readFileSync(path.join(__dirname,name),'utf8');
const html=read('scale-to-stock.html');
const script=id=>html.split('<script id="'+id+'">')[1].split('</script>')[0];
const els={}, store={}, saved=[];
function el(){return {textContent:'',children:[],hidden:false,disabled:false,files:[],value:'',handlers:{},
 appendChild(c){this.children.push(c)},addEventListener(e,f){this.handlers[e]=f},click(){},remove(){}}}
const ctx={TextDecoder,Blob:class{constructor(p){saved.push(p[0])}},URL:{createObjectURL:()=>'x'},
 localStorage:{getItem:k=>store[k]??null,setItem:(k,v)=>{store[k]=v}},confirm:()=>true,alert:m=>{ctx.alerted=m},
 document:{getElementById:id=>els[id]??=el(),createElement:el,body:el()}};
vm.createContext(ctx);
vm.runInContext(script('core'),ctx); vm.runInContext(script('page'),ctx);

const text=read('sample.txt');
const parse=t=>ctx.parseScaleFile(t,new Set());
const r=parse(text);
assert.strictEqual([r.total,r.collected,r.repeated,r.problems.length,r.rows.length].join(' '),'40 15 0 0 25');
const nums=r.rows.map(x=>x.number);
assert(!nums.includes('@01217'));
for (const n of ['@01218','@01221','@01234','@01235']) assert(nums.includes(n));
const csv=ctx.toCsv(r.rows);
assert(!/Placeholder|Sample|Example|call first/.test(csv));
assert.strictEqual(csv.split('\r\n')[1],'2026-11-30,FLOUR 1KG,2.267');
assert.strictEqual(ctx.toCsv(parse(text.replace(/\r?\n/g,'\r\n')).rows),csv);

// damaged weighings are listed, never guessed
for (const body of ['P RICE\nD 301126','P RICE\nW 001,000','W 001,000\nD 301126','P RICE\nD 310226\nW 001,000',
  'P RICE\nD 301126\nW 00','P RICE\nD 301126\nW -01,000','P RICE\nD 301126\nW 000,000',
  'P RICE\nD 301126\nW 001,000\nW 002,000','P RICE\nD 301126\nW 001,000\nZ ?']) {
  const x=parse('@1\n'+body);
  assert.strictEqual(x.rows.length+' '+x.problems.length,'0 1',body);
}
// a K line leaves the weighing out, even if something is missing
const k=parse('@1\nK A B\nP RICE');
assert.strictEqual(k.collected+' '+k.problems.length,'1 0');

(async()=>{
  const load=async t=>{
    if (els.counts) els.counts.children=[];
    els.file.files=[{name:'sample.txt',arrayBuffer:async()=>new TextEncoder().encode(t).buffer}];
    await els.file.handlers.change();
  };
  const counts=()=>els.counts.children.map(c=>c.textContent);
  await load(text); assert(!els.save.disabled); els.save.handlers.click();
  assert.strictEqual(saved[0],csv); assert(els.save.disabled);
  assert(!/Placeholder|Sample|RICE/.test(store['scaleToStock.saves']));
  await load(text); assert(counts().includes('25 skipped because you saved them before'));
  assert(counts().includes('0 new rows'));
  await load(text.replace('W 002,267','W 003,000')); assert(counts().includes('1 new rows'));   // number reused
  els.undo.handlers.click(); await load(text); assert(counts().includes('25 new rows'));
  await load('date,product,weight_kg\n'); assert(ctx.alerted);   // wrong file chosen
  const big=Array.from({length:300},(_,i)=>'@'+i+'\nP RICE\nD 301126\nW 001,000').join('\n');
  assert.strictEqual(parse(big).rows.length,300);
  console.log('ALL CHECKS PASSED');
})().catch(e=>{console.error(e);process.exit(1)});
