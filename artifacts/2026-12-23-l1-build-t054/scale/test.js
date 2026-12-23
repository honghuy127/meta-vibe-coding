// Run with: node test.js   (uses only made-up data; needs sample.txt beside it)
const fs = require('fs');
const path = require('path');
const assert = require('assert');

const read = f => fs.readFileSync(path.join(__dirname, f), 'utf8');
const logic = /<script id="logic">([\s\S]*?)<\/script>/.exec(read('scale-to-stock.html'))[1];
const { readScaleFile, readStockList, makeCsv, countAlreadyThere } =
  new Function(logic + 'return { readScaleFile, readStockList, makeCsv, countAlreadyThere };')();

let failed = 0;
function test(name, fn) {
  try { fn(); console.log('ok   ' + name); }
  catch (e) { failed++; console.log('FAIL ' + name + '\n     ' + e.message); }
}
const file = (...lines) => lines.join('\r\n') + '\r\n';
const good = ['D 301126', 'P RICE', 'W 002,267'];
const numbers = list => list.map(x => x.number);

test('sample week: 25 added, 15 collections, nothing held', () => {
  const r = readScaleFile(read('sample.txt'));
  assert.deepStrictEqual([r.total, r.added.length, r.collections, r.held.length, r.askFood.length], [40, 25, 15, 0, 0]);
  assert.deepStrictEqual(r.added[0], { number: '@01201', date: '2026-11-30', food: 'FLOUR 1KG', weight: '2.267' });
  for (const n of ['@01221', '@01234', '@01235']) assert(numbers(r.added).includes(n), n);
});

test('sample week: no collector name in the result or the CSV', () => {
  const r = readScaleFile(read('sample.txt'));
  const all = JSON.stringify(r) + makeCsv(r.added);
  for (const name of ['Ines', 'Maria', 'Tom Example', 'Placeholder', 'call first']) assert(!all.includes(name), name);
});

test('names in unexpected places never reach the result', () => {
  const text = file('Zed Secret',
    '@1', 'D 301126', 'P Zed Secret', 'W 001,000',
    '@2', ...good, 'Zed Secret',
    '@3', 'D Zed Secret', 'P RICE', 'W Zed Secret',
    '@4 Zed Secret', ...good,
    '@5', ...good, 'T Zed Secret', 'U Zed Secret', 'N Zed Secret',
    '@6', 'D 301126', 'P ZED SECRET', 'W 001,000',
    '@7', ...good, 'K ZED SECRET');
  const r = readScaleFile(text);
  assert(!/zed|secret/i.test(JSON.stringify(r) + makeCsv(r.added)));
  assert.deepStrictEqual(numbers(r.added), ['@5']);
});

test('missing or bad values are held with the number', () => {
  const r = readScaleFile(file(
    '@1', 'P RICE', 'W 001,000',
    '@2', 'D 301126', 'W 001,000',
    '@3', 'D 301126', 'P RICE',
    '@4', 'D 310226', 'P RICE', 'W 001,000',
    '@5', 'D 301126', 'P RICE', 'W 1,0',
    '@6', 'D 301126', 'P RICE', 'W 000,000',
    '@7', ...good, 'X ?'));
  assert.strictEqual(r.added.length, 0);
  assert.deepStrictEqual(numbers(r.held), ['@1', '@2', '@3', '@4', '@5', '@6', '@7']);
});

test('weighings run together or repeated numbers are reported', () => {
  const merged = readScaleFile(file('@1', ...good, ...good, 'K A Person'));
  assert.deepStrictEqual(numbers(merged.held), ['@1']);
  const repeated = readScaleFile(file('@1', ...good, '@1', ...good));
  assert.strictEqual(repeated.added.length, 0);
  assert.strictEqual(repeated.held.length, 2);
});

test('a collection is left out even if damaged', () => {
  const r = readScaleFile(file('@1', 'K A Person', '@2', 'k\tA Person', 'P RICE'));
  assert.deepStrictEqual([r.collections, r.added.length, r.held.length], [2, 0, 0]);
});

test('a new food is asked about; one in the stock list is accepted', () => {
  const text = file('@1', 'D 301126', 'P LENTILS', 'W 001,000');
  assert.strictEqual(readScaleFile(text).askFood[0].food, 'LENTILS');
  assert.strictEqual(readScaleFile(text, ['LENTILS']).added.length, 1);
});

test('a cut-off file is noticed', () => {
  assert(readScaleFile('@1\r\nD 301126').cutOff);
  assert(!readScaleFile(read('sample.txt')).cutOff);
});

test('CSV output, with a comma in a food name', () => {
  assert.strictEqual(makeCsv([{ date: '2026-11-30', food: 'BEANS, DRIED', weight: '3.000' }]),
    'date,product,weight_kg\r\n2026-11-30,"BEANS, DRIED",3.000\r\n');
});

test('repeat warning works with several spreadsheet styles', () => {
  const rows = readScaleFile(read('sample.txt')).added;
  const same = readStockList(makeCsv(rows));
  assert.strictEqual(countAlreadyThere(rows, same.rows).length, 25);
  const other = readStockList('date;product;weight_kg\r\n30/11/2026;FLOUR 1KG;2,267\r\n');
  assert.strictEqual(countAlreadyThere(rows, other.rows).length, 1);
  assert.strictEqual(readStockList('date,product,weight_kg\nsoon,RICE,1\n').unread, 1);
});

test('the supplied stock list can be read', () => {
  if (!fs.existsSync(path.join(__dirname, 'stock-list.csv'))) return;
  const s = readStockList(read('stock-list.csv'));
  assert.deepStrictEqual([s.rows.length, s.unread], [3, 0]);
});

// The on-screen part, run against a simple stand-in for the browser (not a real browser).
async function screenTest() {
  const element = () => ({ children: [], textContent: '', appendChild(c) { this.children.push(c); },
    click() { this.onclick && this.onclick(); }, remove() {} });
  const byId = { scale: element(), stock: element(), result: element() };
  Object.defineProperty(byId.result, 'textContent', { set() { this.children = []; }, get: () => '' });
  const document = { getElementById: id => byId[id], createElement: element, body: element() };
  const screen = /<script id="screen">([\s\S]*?)<\/script>/.exec(read('scale-to-stock.html'))[1];
  new Function('document', logic + screen)(document);
  const all = e => [e, ...e.children.flatMap(all)];
  const shown = () => all(byId.result).map(e => e.textContent).join('\n');
  const choose = async text => {
    byId.scale.files = [{ text: async () => text }];
    byId.stock.files = [];
    await byId.scale.onchange();
  };

  await choose(read('sample.txt'));
  assert(shown().includes('40 weighings in the file: 25 to add, 15 collections left out, 0 for you to check.'));
  assert(!/Ines|Maria|Placeholder/.test(shown()));
  assert(shown().includes('Save these 25 rows as a CSV file'));

  await choose(file('@1', 'D 301126', 'P LENTILS', 'W 001,000', '@2', 'D 301126'));
  assert(shown().includes('0 to add, 0 collections left out, 2 for you to check.'));
  const box = all(byId.result).find(e => e.type === 'checkbox');
  box.checked = true;
  box.onchange();
  assert(shown().includes('1 to add, 0 collections left out, 1 for you to check.'));

  await choose('date,product\r\n');
  assert(shown().includes('No weighings found'));
}

screenTest()
  .then(() => console.log('ok   the screen shows counts, ticks and warnings'))
  .catch(e => { failed++; console.log('FAIL screen\n     ' + e.message); })
  .then(finish);

function finish() {
console.log(failed ? failed + ' test(s) failed' : 'All tests passed');
process.exitCode = failed ? 1 : 0;
}
