// Runs the real page controller (app.js) with DOM doubles and shows a simulated
// participant only what the page displays. Every HTTP request goes back to the Python
// orchestrator over stdio, so no network port is opened. Evaluation tooling, not product.
//
//   node scripts/page_driver.cjs
// stdin/stdout carry JSON lines: commands in, {"fetch": ...} requests and results out.
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const vm = require('node:vm');
const readline = require('node:readline');
const {webcrypto} = require('node:crypto');

const staticDir = join(__dirname, '../src/meta_vibe_coding/static');
const html = readFileSync(join(staticDir, 'index.html'), 'utf8');
const script = readFileSync(join(staticDir, 'app.js'), 'utf8');

class Element {
  constructor(tag) { this.tag = tag; this.value = ''; this.hidden = false; this.disabled = false; this.open = false;
    this.children = []; this.handlers = new Map(); this.text = ''; this.className = ''; }
  set textContent(value) { this.text = value; this.children = []; }
  get textContent() { return this.text + this.children.map((child) => child.textContent).join(' '); }
  append(...children) { this.children.push(...children); }
  replaceChildren(...children) { this.text = ''; this.children = children; }
  addEventListener(type, handler) { this.handlers.set(type, handler); }
  async fire(type) {
    if (type === 'click' && this.disabled) return false;
    await this.handlers.get(type)?.({preventDefault() {}});
    return true;
  }
}
const elements = new Map([...html.matchAll(/<(\w+)[^>]*\bid="([^"]+)"/g)].map((m) => [m[2], new Element(m[1])]));
const hiddenInHtml = new Set([...html.matchAll(/<\w+[^>]*\bid="([^"]+)"[^>]*\bhidden\b/g)].map((m) => m[1]));
for (const id of hiddenInHtml) elements.get(id).hidden = true;
const developerViewOpen = {value: false};
// Fixed text a real visitor reads, taken from the HTML so it cannot drift from the page.
const fixed = (pattern) => (html.match(pattern)?.[1] ?? '').replace(/<[^>]+>/g, '').trim();
const tagline = fixed(/<header>[\s\S]*?<p>([\s\S]*?)<\/p>/);
const storageNotice = fixed(/<p>(Your current idea[\s\S]*?)<\/p>/);
const briefCaution = fixed(/<\/summary><p>([\s\S]*?)<\/p>/);
const briefPurpose = fixed(/<p class="muted">(The brief is[\s\S]*?)<\/p>/);
const settleHint = fixed(/<form id="settle-form"[\s\S]*?<p class="muted">([\s\S]*?)<\/p>/);
const footer = fixed(/<footer>([\s\S]*?)<\/footer>/);

// --- stdio plumbing -------------------------------------------------------------------
let nextId = 0;
const waiting = new Map();
const commands = [];
let wakeCommand = null;
const lines = readline.createInterface({input: process.stdin});
lines.on('line', (line) => {
  const message = JSON.parse(line);
  if (message.fetch_reply !== undefined) {
    waiting.get(message.fetch_reply)(message);
    waiting.delete(message.fetch_reply);
  } else {
    commands.push(message);
    if (wakeCommand) { wakeCommand(); wakeCommand = null; }
  }
});
function emit(value) { process.stdout.write(JSON.stringify(value) + '\n'); }
function fetch(path, options = {}) {
  const id = nextId++;
  emit({fetch: {id, path, method: options.method || 'GET', body: options.body ?? null}});
  return new Promise((resolve) => waiting.set(id, (message) => resolve({
    ok: message.status < 400, status: message.status, json: async () => message.body})));
}

const downloads = [];
const stored = new Map();  // One participant's browser storage; a page that cannot save shows a warning.
const context = {structuredClone, crypto: webcrypto, fetch, confirm: () => true, Blob, setTimeout,
  localStorage: {getItem: (key) => stored.get(key) ?? null, setItem: (key, value) => { stored.set(key, value); },
    removeItem: (key) => { stored.delete(key); }},
  URL: {createObjectURL: (blob) => { downloads.push(blob); return 'blob:simulation'; }, revokeObjectURL() {}},
  document: {getElementById: (id) => elements.get(id), createElement: (tag) => {
    const element = new Element(tag); element.click = () => {}; return element; }}};
vm.runInNewContext(script, context, {filename: 'app.js'});

// --- what the participant sees ----------------------------------------------------------
const el = (id) => elements.get(id);
const visible = (id) => el(id) && !el(id).hidden;
const settleList = () => el('settle-list').children;
// Until a caller asks for the boxes, open decisions are a plain list, as on the page before T049: a participant
// without an action for the boxes must not be invited to use them.
let boxesShown = false;
function ownerPart() {
  const text = serialize(el('owner'));
  if (boxesShown || !visible('settle-form')) return text;
  const list = `\n### Open decisions\n${settleList().map((label) => `- ${label.text}`).join('\n')}`;
  const next = '\n### What a solution should satisfy';
  return text.includes(next) ? text.replace(next, () => `${list}\n${next}`) : `${text}\n${list}`;
}
function serialize(node) {
  if (node.hidden) return '';
  if (node.tag === 'h3') return `\n### ${node.textContent}`;
  if (node.tag === 'li') return `- ${node.textContent}`;
  const own = node.text ? [node.text] : [];
  return [...own, ...node.children.map(serialize)].filter(Boolean).join('\n');
}
function view() {
  const out = [];
  const add = (label, id) => { if (visible(id) && el(id).textContent.trim()) out.push(`${label}${el(id).textContent}`); };
  out.push(`META VIBE CODING · LEVEL 0 — Start with what you need.\n${tagline}`);
  add('Notice: ', 'agent'); add('', 'data-notice'); add('', 'allowance-notice');
  out.push(storageNotice);
  if (visible('entry')) out.push('[Text box: "What would you like to accomplish?"] [Button: Explore my idea]');
  add('Status: ', 'status'); add('', 'submitted'); add('', 'unsaved');
  if (visible('workspace')) {
    out.push(`\n## Your idea   [Button: New idea]\n${el('original').textContent}`);
    add('', 'draft');
    if (visible('clarification')) out.push(`\n## One thing that could change the solution\n${el('question').textContent}\n${el('why').textContent}\n[Text box: Your answer] [Button: Use this answer] [Button: I don't know]`);
    if (visible('provisional')) out.push('[Button: Show a provisional result]');
    if (visible('result')) {
      out.push(`\n## What this means for you   [${el('disposition').textContent}]`);
      out.push(ownerPart());
      if (boxesShown && visible('settle-form')) out.push(`\n### Open decisions\n${settleHint}\n${settleList().map((label, index) => `${index + 1}. ${label.text} [Text box]`).join('\n')}\n[Button: Update the plan with these answers]`);
      add('', 'settle-draft');
      out.push(developerViewOpen.value ? `\nDeveloper View · JSON brief (opened):\n${briefCaution}\n${el('brief').textContent}` : '\n[Folded section: Developer View · JSON brief]');
      out.push(briefPurpose);
      out.push(`[Button: Download brief${el('download').disabled ? ' (disabled)' : ''}]`);
      add('', 'export-hint');
    }
    out.push('\n[Text box: "Change or correct anything"] [Button: Reconsider with this change]');
    if (visible('retry')) out.push('[Button: Retry the failed step]');
    add('', 'usage');
  }
  out.push(`\n${footer}`);
  // A real browser shows its own download notice; the page itself does not.
  if (downloads.length) out.push(`\n[Browser: engineering-brief.json saved to Downloads${downloads.length > 1 ? ` (${downloads.length} copies)` : ''}]`);
  return out.join('\n');
}
function actions() {
  const list = [];
  if (visible('entry') && !el('start').disabled) list.push('describe_idea');
  if (visible('workspace')) {
    if (visible('clarification')) { list.push('answer'); if (!el('unknown').disabled) list.push('i_dont_know'); }
    if (visible('provisional') && !el('provisional').disabled) list.push('provisional');
    list.push('correct');
    if (visible('retry')) list.push('retry');
    if (visible('result') && visible('settle-form') && boxesShown && !el('settle').disabled) list.push('settle');
    if (visible('result')) { list.push('open_developer_view'); if (!el('download').disabled) list.push('download'); }
  }
  return list;
}

// Some handlers start a request without returning its promise ("I don't know"), so
// wait until no request has been outstanding for a few ticks before showing the page.
async function quiesce() {
  for (let idle = 0; idle < 3;) { await new Promise((r) => setTimeout(r, 1)); idle = waiting.size ? 0 : idle + 1; }
}
async function act(command) {
  const {action, text} = command;
  if (!actions().includes(action)) return {refused: `Action ${action} is not available on the page now.`};
  if (action === 'describe_idea') { el('idea').value = text; await el('idea-form').fire('submit'); }
  if (action === 'answer') { el('answer').value = text; await el('reply-form').fire('submit'); }
  if (action === 'i_dont_know') await el('unknown').fire('click');
  if (action === 'provisional') await el('provisional').fire('click');
  if (action === 'correct') { el('correction').value = text; await el('correction-form').fire('submit'); }
  if (action === 'settle') {
    for (const {number, text: typed} of command.answers) {
      const box = settleList()[number - 1].children[0];
      box.value = typed;
      await box.fire('input');
    }
    await el('settle-form').fire('submit');
  }
  if (action === 'retry') await el('retry').fire('click');
  if (action === 'open_developer_view') developerViewOpen.value = true;
  if (action === 'download') {
    const before = downloads.length;
    await el('download').fire('click');
    if (downloads.length > before) return {downloaded: await downloads[downloads.length - 1].text()};
  }
  return {};
}

(async () => {
  await new Promise((resolve) => setTimeout(resolve, 0));
  // Let the config request settle before the first view.
  for (let i = 0; i < 20 && el('agent').textContent.startsWith('Checking'); i++) await new Promise((r) => setTimeout(r, 5));
  while (true) {
    if (!commands.length) await new Promise((resolve) => { wakeCommand = resolve; });
    const command = commands.shift();
    if (command.cmd === 'quit') break;
    await quiesce();  // The config request, answered once Python reads its first line, settles first.
    if (command.cmd === 'show_boxes') boxesShown = true;
    const extra = command.cmd === 'act' ? await act(command)
      : command.cmd === 'brief' ? {brief: el('brief').textContent, can_save: !el('download').disabled,
        open_decisions: visible('settle-form') ? settleList().map((label) => label.text) : []} : {};
    await quiesce();
    emit({result: {...extra, page: view(), actions: actions()}});
  }
  process.exit(0);
})();
