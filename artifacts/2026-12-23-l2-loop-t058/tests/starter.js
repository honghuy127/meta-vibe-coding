// Point 18 of Q: who begins after closing, when the browser refuses to save? node starter.js GAME.html
const fs = require('fs'), vm = require('vm'), html = fs.readFileSync(process.argv[2], 'utf8'), part = (id) => html.split(`<script id="${id}">`)[1].split('</script>')[0];
class El { constructor() { this.kids = []; this.t = ''; this.attrs = {}; } set textContent(v) { this.t = String(v); this.kids = []; } get textContent() { return this.t; } appendChild(k) { this.kids.push(k); } setAttribute(k, v) { this.attrs[k] = v; } }
function open(store, saves) { // one opening of the page; plays one game, returns who began and who won
  const els = {}, timers = []; let live, left = saves; const p = {document: {getElementById: (id) => els[id] ??= new El(), createElement: () => new El()}, location: {pathname: '/x/card-game.html'}, setTimeout: (f) => timers.push(f), Math,
    localStorage: {getItem: (k) => store[k] ?? null, setItem: (k, v) => { if (left-- <= 0) throw new Error('full'); store[k] = v; }}};
  vm.createContext(p); vm.runInContext(part('rules'), p); const make = p.Game.newGame; p.Game.newGame = (...a) => (live = make(...a)); vm.runInContext(part('screen'), p);
  const began = live.turn; for (let i = 0; live.phase !== 'over' && i < 20000; i++) { if (live.turn === 'tablet') { timers.shift()(); continue; } const b = [...els.actions.kids, ...els.theirs.kids, ...els.mine.kids].filter((e) => e.onclick); b[Math.floor(Math.random() * b.length)].onclick(); }
  return {began, won: live.winner}; }
const out = {allSaved: {games: 0, wrong: 0}, neverSaved: {games: 0, wrong: 0}, secondRefused: {games: 0, wrong: 0}};
for (let i = 0; i < 300; i++) for (const [kind, saves] of [['allSaved', [1, 1]], ['neverSaved', [0, 0]], ['secondRefused', [1, 0]]]) {
  const store = {}; open(store, saves[0]); const second = open(store, saves[1]); const third = open(store, 0).began;
  const should = kind === 'allSaved' ? (second.won === 'me' ? 'tablet' : 'me') : 'me'; out[kind].games++; if (third !== should) out[kind].wrong++; }
console.log(JSON.stringify(out));
