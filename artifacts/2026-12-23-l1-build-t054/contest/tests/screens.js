// Run the actual page scripts against the in-memory Python handlers using
// a small stand-in for browser elements. No browser or external packages needed.
const {spawn} = require("node:child_process");
const {readFileSync} = require("node:fs");
const {createInterface} = require("node:readline");
const {runInNewContext} = require("node:vm");
const {webcrypto} = require("node:crypto");
const assert = require("node:assert/strict");
process.chdir(require("node:path").join(__dirname, ".."));

const python = spawn("python3", ["-u", "-c", `
import json,sys
sys.path.insert(0, "tests")
from test_harvest import Pages
p=Pages()
p.setUp()
try:
    print(json.dumps(p.trial.url))
    for line in sys.stdin:
        path,key,data,hall=json.loads(line)
        role=p.trial.private.roles.get(key)
        print(json.dumps(p.request(path,role,data,hall)))
finally:
    p.doCleanups()
`], {stdio:["pipe","pipe","inherit"]});
const lines = createInterface({input:python.stdout})[Symbol.asyncIterator]();
async function read() {
  const line = await lines.next();
  assert(!line.done, "The test server stopped early");
  return JSON.parse(line.value);
}

class Element {
  constructor() { this.dataset = {}; this.children = []; this.scrollTop = 0; }
  append(...items) { this.children.push(...items); }
  replaceChildren(...items) { this.children = items; }
  setAttribute(k, v) { this[k] = v; }
  focus() {}
  showModal() { this.open = true; }
  close() { this.open = false; }
  click() { assert(!this.disabled); return this.onclick(); }
}
async function screen(url, hall=false) {
  const elements = {};
  const html = readFileSync(hall ? "web/hall.html" : "web/index.html","utf8");
  for (const match of html.matchAll(/id="(\w+)"/g)) elements[match[1]] = new Element();
  const dialog = new Element(), board = new Element(), message = new Element();
  const document = {
    createElement: () => new Element(),
    getElementById: id => elements[id],
    querySelector: selector => ({dialog,main:board,p:message})[selector],
    querySelectorAll: selector => selector === ".grid button" ?
      [...elements.houses.children,...elements.points.children,...elements.specials.children] :
      elements.list.children.flatMap(e => e.children.filter(b => b.className === "remove")),
    addEventListener() {}
  };
  let tick, requests = 0;
  async function fetch(path, options) {
    requests++;
    python.stdin.write(JSON.stringify([path,options.headers?.Authorization,
      options.body ? JSON.parse(options.body) : null,hall]) + "\n");
    const result = await read();
    requests--;
    return {ok:true,json:async () => result};
  }
  runInNewContext(readFileSync(hall ? "web/hall.js" : "web/app.js","utf8"), {
    document, location:{hash:new URL(url,"http://127.0.0.1").hash}, sessionStorage:{setItem() {}},
    history:{replaceState() {}}, crypto:webcrypto, fetch, AbortController, setTimeout, clearTimeout,
    setInterval(fn) { tick = fn; }
  });
  async function settle() {
    for (let i=0; requests && i<1000; i++) await new Promise(done => setTimeout(done,2));
    assert.equal(requests,0);
  }
  await settle();
  return {...elements,dialog,board,tick,settle};
}
async function test() {
  const desk = await screen(await read());
  const pages = {};
  for (const link of desk.links.children) {
    const name = link.children[0].textContent;
    pages[name] = await screen(link.href,name === "Hall");
  }
  const {Ann,Ben,Cas,Owner,Hall} = pages;
  assert.equal(Hall.board.children.length,30);
  assert.equal(Owner.standings.children.length,30);
  async function send(person, house, kind, number) {
    person.houses.children[house-1].click();
    [...person.points.children,...person.specials.children].find(b=>b.dataset.award===kind).click();
    await person.send.click();
    await person.settle();
    assert(person.receipt.textContent.includes("Saved entry " + number));
    assert(person.send.disabled);
  }
  async function check(total) {
    await Hall.tick();
    const row = Hall.board.children.find(row => row.children[0].textContent === "#5");
    assert.equal(row.children[1],String(total));
  }
  await send(Ann,5,"hand",1);
  await send(Ben,5,"3",2);
  await check(6);
  await send(Cas,4,"rake",3);
  await check(0);
  for (const judge of [Ben,Cas]) {
    await judge.tick();
    assert.equal(judge.list.children[0].children.length,1);
  }
  for (const [person,index,total] of [[Ann,0,6],[Owner,2,3]]) {
    await person.tick();
    await person.list.children[index].children[1].click();
    assert(person.dialog.open);
    assert(person.delta.children[0].textContent.endsWith("→ " + total));
    person.confirm.click();
    await person.settle();
    await check(total);
  }
  console.log("Simulated windows passed. Three submissions, private records, hall totals and both removals checked.");
}
test().catch(e => {console.error(e);process.exitCode=1;}).finally(() => python.stdin.end());
