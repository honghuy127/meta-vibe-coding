// The coordinator's own reading of the rules of Q, checked after every step. node play.js GAME.html [GAMES]
const fs = require('fs'), vm = require('vm'); const [file, games = '4000'] = process.argv.slice(2);
const html = fs.readFileSync(file, 'utf8'), part = (id) => html.split(`<script id="${id}">`)[1].split('</script>')[0];
const bad = {}; const note = (what) => { bad[what] = (bad[what] || 0) + 1; };
const key = (c) => c.colour + c.number; const c = {}; vm.createContext(c); vm.runInContext(part('rules'), c); const G = c.Game;
let seed = 1; const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
const seen = {sevens: 0, lastSeven: 0, firstSeven: 0, refills: 0, passes: 0, keeps: 0, won: {me: 0, tablet: 0}, unfinished: 0};
function whole(s) { const all = [...s.hands.me, ...s.hands.tablet, ...s.pile, ...s.stock].map(key); if (all.length !== 40) note('not forty cards'); else if (new Set(all).size !== 40) note('a card twice'); }
for (let g = 0; g < +games; g++) {
  const s = G.newGame(g % 2 ? 'me' : 'tablet', rnd); whole(s); if (s.hands.me.length !== 6 || s.hands.tablet.length !== 6 || s.pile.length !== 1) note('wrong deal');
  if (s.pile[0].number === 7) { seen.firstSeven++; if (s.phase !== 'play') note('first seven did something'); }
  let steps = 0;
  while (s.phase !== 'over' && steps++ < 3000) {
    const who = s.turn, foe = who === 'me' ? 'tablet' : 'me', t = {...s.pile[s.pile.length - 1]}; const fit = (x) => x.colour === t.colour || x.number === t.number;
    const mine = s.hands[who].map(key), theirs = s.hands[foe].map(key), can = s.hands[who].filter(fit), stock = s.stock.length, pile = s.pile.map(key);
    if (who === 'tablet') {
      const r = G.tabletTurn(s); const now = s.hands.tablet.map(key), me = s.hands.me.map(key);
      if (can.length && !(r.played && can.map(key).includes(key(r.played)) && !r.took)) note('tablet did not play though it could');
      if (r.played && !fit(r.played)) note('tablet played a card that does not fit');
      if (!can.length && !r.took && !r.passed) note('tablet neither took nor passed');
      if (r.passed) { seen.passes++; if (stock || pile.length > 1) note('passed though there was something to take'); }
      if (r.played && r.played.number === 7 && s.phase !== 'over') { seen.sevens++; if (!r.swapped) note('no swap'); else { if (!me.includes(key(r.swapped.gave)) || !now.includes(key(r.swapped.took)) || !theirs.includes(key(r.swapped.took))) note('wrong swap'); } }
      else if (r.swapped) note('swap without a seven'); else if (me.join() !== theirs.join()) note('hand of the owner changed');
      if (s.phase === 'over') { if (now.length) note('won with cards left'); if (r.played.number === 7) seen.lastSeven++; }
    } else {
      let card = null;
      if (can.length) { card = can[Math.floor(rnd() * can.length)]; let refused = false; const wrong = s.hands.me.find((x) => !fit(x)); if (wrong) { try { G.play(s, wrong); } catch (e) { refused = true; } if (!refused) note('card that does not fit was allowed'); }
        refused = false; try { G.draw(s); } catch (e) { refused = true; } if (!refused) note('drawing allowed though a card fits'); }
      else { const got = G.draw(s); whole(s); if (!stock && pile.length > 1) { seen.refills++; if (s.pile.length !== 1 || key(s.pile[0]) !== pile[pile.length - 1]) note('refill did not keep only the top card'); if (s.stock.length !== pile.length - 2) note('refill has the wrong number of cards'); }
        if (!got) { seen.passes++; if (stock || pile.length > 1) note('passed though there was something to take'); if (s.turn !== 'tablet') note('pass did not end the turn'); continue; }
        if (!fit(got)) { if (s.turn !== 'tablet') note('turn did not end'); continue; }
        if (rnd() < .2) { G.keep(s); seen.keeps++; if (s.turn !== 'tablet') note('keep did not end the turn'); continue; } card = got; }
      G.play(s, card); if (card.number === 7 && s.phase !== 'over') { seen.sevens++; if (s.phase !== 'swap') note('no swap'); const give = s.hands.me[0], i = Math.floor(rnd() * s.hands.tablet.length), want = key(s.hands.tablet[i]); const took = G.swap(s, give, i);
        if (key(took) !== want || !s.hands.tablet.map(key).includes(key(give)) || !s.hands.me.map(key).includes(want)) note('wrong swap'); if (s.turn !== 'tablet') note('swap did not end the turn'); }
      if (s.phase === 'over') { if (s.hands.me.length) note('won with cards left'); if (card.number === 7) seen.lastSeven++; }
    }
    whole(s);
  }
  if (s.phase !== 'over') { seen.unfinished++; continue; } seen.won[s.winner]++; if (G.nextStarter(s) === s.winner) note('winner begins');
}
// The choice of the tablet must stay the same when the owner holds other cards.
let peeks = 0; for (let i = 0; i < 2000; i++) { const s = G.newGame('tablet', rnd), save = seed; const a = JSON.parse(JSON.stringify(s)), b = JSON.parse(JSON.stringify(s)); a.random = rnd; b.random = rnd; [b.hands.me, b.stock] = [b.stock.slice(0, 6), [...b.stock.slice(6), ...b.hands.me]]; const run = (x) => { seed = save; const r = G.tabletTurn(x); return r.played && !r.took ? key(r.played) + (r.swapped ? key(r.swapped.gave) : '') : ''; }; const ra = run(a), rb = run(b); if (ra !== rb) peeks++; }
if (peeks) note('choice depends on hidden cards');
// The page itself, with a small stand-in for the browser: no hidden card may be written on it.
class El { constructor(tag) { this.tag = tag; this.kids = []; this.t = ''; this.attrs = {}; } set textContent(v) { this.t = String(v); this.kids = []; } get textContent() { return this.t + this.kids.map((k) => k.textContent).join(' '); } appendChild(k) { this.kids.push(k); } setAttribute(k, v) { this.attrs[k] = v; } all() { return [this, ...this.kids.flatMap((k) => k.all())]; } }
const els = {}, timers = [], store = {}; const p = {document: {getElementById: (id) => els[id] ??= new El(id), createElement: (t) => new El(t)}, location: {pathname: '/x/card-game.html'}, localStorage: {getItem: (k) => store[k] ?? null, setItem: (k, v) => { store[k] = v; }}, setTimeout: (f) => timers.push(f), Math}; vm.createContext(p); vm.runInContext(part('rules'), p);
let live; const make = p.Game.newGame; p.Game.newGame = (...a) => (live = make(...a)); vm.runInContext(part('screen'), p); let clicks = 0, done = 0, lastWinner = null, begins = 0;
while (done < 60 && clicks++ < 60000) {
  const back = els.theirs.all().slice(1); if (back.some((e) => e.t || (e.attrs['aria-label'] && !/^Take hidden card \d+$/.test(e.attrs['aria-label'])) || /red|yellow|green|blue|brown/.test(e.className))) note('hidden card on the page');
  if (back.filter((e) => e.className?.includes('back')).length !== live.hands.tablet.length) note('wrong number of hidden cards shown');
  if (live.phase === 'over') { done++; lastWinner = live.winner; els.actions.kids[0].onclick(); if (live.turn === lastWinner) note('winner begins on the page'); begins++; continue; }
  if (live.turn === 'tablet') { timers.shift()(); continue; }
  const b = [...els.actions.kids, ...els.theirs.kids, ...els.mine.kids].filter((e) => e.onclick); b[Math.floor(rnd() * b.length)].onclick();
}
console.log(JSON.stringify({ok: !Object.keys(bad).length, bad, seen, pageGames: done}));
