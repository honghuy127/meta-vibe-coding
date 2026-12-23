// Run the real screen script with a small stand-in for browser elements and transport.
const vm = require('node:vm'), fs = require('node:fs'), assert = require('node:assert/strict');
const {spawn} = require('node:child_process');
const {createInterface} = require('node:readline');
const script = fs.readFileSync('web/app.js', 'utf8');
const python = spawn('python3',['-B','-u','-c',`
import sys,json
sys.path.insert(0,'tests')
from test_harvest import http,Book
book=Book(':memory:')
for line in sys.stdin:
    path,body=json.loads(line)
    code,result=http(book,path[1:],body)
    print(json.dumps([code,json.loads(result)]))
`], {stdio:['pipe','pipe','inherit']});
const queue=[];
createInterface({input:python.stdout}).on('line',line=>queue.shift()(JSON.parse(line)));
async function fetch(url,options) {
  const [status,data]=await new Promise(resolve=>{
    queue.push(resolve);
    python.stdin.write(JSON.stringify([url,options.body ? JSON.parse(options.body):null])+'\n');
  });
  return {status,ok:status===200,json:async()=>data};
}
function screen(role) {
  const ids=new Map(), groups=new Map();
  class Element {
    constructor(){this.dataset={};this.textContent='';this.markup='';}
    setAttribute(k,v){this[k]=v}
    set innerHTML(value) {
      this.markup=value;
      if (this === ids.get('list')) groups.set('[data-remove]',[]);
      for (const m of value.matchAll(/<[^>]+>/g)){
        const el=new Element();
        const id=m[0].match(/ id="([^"]+)"/);
        if(id) ids.set(id[1],el);
        for(const a of m[0].matchAll(/ data-(\w+)="([^"]+)"/g)){
          const key='[data-'+a[1]+']';
          if (!groups.has(key)) groups.set(key,[]);
          groups.get(key).push(el);
          el.dataset[a[1]]=a[2];
        }
      }
    }
  }
  const root=new Element();
  root.innerHTML=fs.readFileSync('web/index.html','utf8');
  const byId=id=>ids.get(id), select=key=>groups.get(key) || [];
  let tick;
  const ctx={document:{body:root,getElementById:byId,querySelectorAll:select},
   location:{pathname:role==='home'?'/':'/'+role},confirm:()=>true,crypto:require('node:crypto').webcrypto,
   AbortController,fetch,setTimeout:(fn,ms)=>{if(ms<4000)tick=fn},clearTimeout:()=>{}};
  vm.createContext(ctx);
  const ready=vm.runInContext(script,ctx);
  return {ready,byId,select,poll:()=>tick(),ctx};
}
async function wait(screen) {
  for(let i=0;i<200;i++){
    if (!vm.runInContext('busy',screen.ctx) && !['Saving…'].includes(screen.byId('message').textContent)) return;
    await new Promise(r=>setTimeout(r,3));
  }
  throw Error('screen stayed busy');
}
async function click(screen,element){
  assert.ok(!element.disabled);
  element.onclick();
  await wait(screen);
}
async function give(j,h,v){
  await click(j,j.select('[data-house]')[h-1]);
  await click(j,j.select('[data-kind]').find(e=>e.dataset.kind===v || e.dataset.points===String(v)));
}
async function main(){
  const screens=['home','organiser','hall','judge1','judge2','judge3'].map(screen);
  const [home,o,h,a,b,c]=screens;
  await Promise.all(screens.map(s=>s.ready));
  const refresh=async()=>{await Promise.all(screens.map(s=>s.poll()));for(const s of screens)assert.ok(s.byId('warning').hidden)};
  assert.equal(a.select('[data-house]').length,30);
  assert.equal(a.select('[data-house]')[0].disabled,true);
  await click(o,o.byId('toggle'));
  await refresh();
  await give(a,8,'hand');
  await give(b,8,4);
  await refresh();
  assert.match(h.byId('app').markup,/Household 8, 8 points/);
  assert.equal((h.byId('app').markup.match(/class="pair"/g)||[]).length,30);
  assert.doesNotMatch(a.byId('list').markup,/4 points/);
  await give(c,7,'rake');
  await give(b,8,2);
  await refresh();
  assert.match(h.byId('app').markup,/Household 8, 2 points/);
  await click(o,o.select('[data-remove]').find(e=>e.dataset.remove==='2'));
  await refresh();
  assert.match(h.byId('app').markup,/Household 8, 4 points/);
  assert.match(b.byId('list').markup,/Removed/);
  const real=a.ctx.fetch;
  a.ctx.fetch=async(url,opts)=>{const r=await real(url,opts);if(opts.method==='POST') throw Error('lost response');return r};
  await give(a,10,3);
  assert.equal(a.byId('retry').hidden,false);
  a.ctx.fetch=real;
  await click(a,a.byId('retry'));
  await refresh();
  assert.match(h.byId('app').markup,/Household 10, 3 points/);
  await click(o,o.byId('toggle'));
  await refresh();
  assert.equal(c.select('[data-house]')[0].disabled,true);
  assert.match(o.byId('saved').markup,/saved\/1/);
  await click(o,o.byId('toggle'));
  await refresh();
  assert.match(h.byId('app').markup,/Household 8, 0 points/);
  assert.equal(a.select('[data-house]')[0].disabled,false);
  console.log('All screen simulations passed');
}
main().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>python.stdin.end());
