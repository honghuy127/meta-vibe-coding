// Deterministic checks of the page controller with DOM/HTTP doubles, not model evaluations.
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const {test} = require('node:test');
const vm = require('node:vm');
const {webcrypto} = require('node:crypto');

const staticDir = join(__dirname, '../src/meta_vibe_coding/static');
const script = readFileSync(join(staticDir, 'app.js'), 'utf8');
const ids = [...readFileSync(join(staticDir, 'index.html'), 'utf8').matchAll(/\bid="([^"]+)"/g)].map((match) => match[1]);

class Element {
  constructor() { this.value = ''; this.hidden = false; this.disabled = false; this.children = []; this.handlers = new Map(); this.text = ''; this.className = ''; }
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

const settle = () => new Promise((resolve) => setImmediate(resolve));
const response = (body, ok = true) => ({ok, json: async () => structuredClone(body)});

function result(question = 'Where will you use it?', disposition = 'provisional') {
  return {question: question ? {text: question, decision: 'Changes the devices.'} : null,
    owner_view: `Fictional owner view (${disposition}).`,
    developer_view: {disposition, goal: 'A fictional goal.', confirmed: [{statement: 'It is a fictional idea.', quote: 'Fictional idea'}], users: [], requirements: [], constraints: [], data_access: [],
      risk: {level: 'unknown', reasons: ['Double.']}, recommendation: {summary: 'Existing tool.', rationale: ['Fictional.'], alternatives: []},
      assumptions: ['A fictional assumption.'], open_questions: ['A fictional open decision.'], acceptance_criteria: ['A check.'], owner_responsibilities: []}};
}

// Server double: applies the same transitions as /api/chat for a scripted reply.
function answered(body, reply) {
  const session = structuredClone(body.session);
  if (body.answer !== null) session.conversation.push({role: 'owner', text: body.answer});
  session.conversation.push({role: 'assistant', text: JSON.stringify(reply)});
  session.calls_used += 1;
  session.questions_used += reply.question ? 1 : 0;
  session.result = reply;
  return {request_id: body.request_id, session, usage: {agent: 'test-double', model: 'fictional', elapsed_seconds: 0.01},
    error: null, server_calls_left: 3};
}
function failed(body) {
  const session = structuredClone(body.session);
  if (body.answer !== null) { session.conversation.push({role: 'owner', text: body.answer}); session.result = null; }
  return {request_id: body.request_id, session, usage: null, server_calls_left: 3,
    error: {code: 'timeout', message: 'Fictional timeout.', next_action: 'Press Retry.', retry: true}};
}

let ideas = 0;  // Each started idea gets its own start time, as from the server.
async function page(storage = new Map(), config = {}) {
  const listeners = [];
  (storage.tabs ??= []).push(listeners);
  const changed = () => storage.tabs.filter((tab) => tab !== listeners).flat().forEach((handler) => handler());  // Not the tab that wrote.
  const elements = new Map(ids.map((id) => [id, new Element()]));
  const replies = [];
  const calls = [];
  const downloads = [];
  const fetch = async (path, options) => {
    if (path === '/api/config' && config.unavailable) throw new Error('Fictional unavailable server.');
    if (path === '/api/config') return response({agent: 'test-double', requested_model: 'fictional', enabled: true,
      data_notice: 'Fictional.', allowance_notice: 'No inference.', limits: {request_seconds: 300, idea_assessments: 7}, ...config});
    const body = JSON.parse(options.body);
    calls.push({path, body});
    if (path === '/api/chat/start') return response({conversation: [{role: 'owner', text: body.idea}], questions_used: 0,
      calls_used: 0, started_at: ideas += 1, result: null});
    if (path === '/api/chat') {
      assert.ok(replies.length, 'Every inference response must be an explicit test double');
      const value = await replies.shift()(body);
      return typeof value?.json === 'function' ? value : response(value);
    }
    throw new Error(`Unexpected path: ${path}`);
  };
  const localStorage = {getItem: (key) => storage.get(key) ?? null, setItem: (key, value) => { if (storage.full) throw new Error('Fictional full storage.'); storage.set(key, value); changed(); },
    removeItem: (key) => { storage.delete(key); changed(); }};
  const context = {structuredClone, crypto: webcrypto, fetch, confirm: () => true, Blob, localStorage, setTimeout, addEventListener: (type, handler) => listeners.push(handler),
    URL: {createObjectURL: (blob) => { downloads.push(blob); return 'blob:test'; }, revokeObjectURL() {}},
    document: {getElementById: (id) => elements.get(id), createElement: () => { const e = new Element(); e.click = () => {}; return e; }}};
  vm.runInNewContext(script, context, {filename: 'app.js'});
  await settle();
  const el = (id) => elements.get(id);
  return {el, replies, calls, downloads, storage, sent: () => calls.at(-1).body,
    async start(idea) { el('idea').value = idea; await el('idea-form').fire('submit'); },
    async answer(text) { el('answer').value = text; await el('reply-form').fire('submit'); },
    async correct(text) { el('correction').value = text; await el('correction-form').fire('submit'); }};
}

test('The idea, a question, an answer and a download follow the server', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result()));
  await ui.start('Fictional idea');
  assert.equal(ui.sent().answer, null);
  assert.equal(ui.el('clarification').hidden, false);
  assert.match(ui.el('question').textContent, /Where will you use it/);
  assert.match(ui.el('owner').textContent, /Fictional owner view/);
  assert.match(ui.el('usage').textContent, /Assessment 1 of 7 for this idea · 3 agent calls left/);
  ui.replies.push((body) => answered(body, result(null)));
  await ui.answer('On my laptop.');
  assert.equal(ui.sent().answer, 'On my laptop.');
  assert.equal(ui.el('clarification').hidden, true);
  assert.equal(ui.el('download').disabled, false);
  await ui.el('download').fire('click');
  const brief = JSON.parse(await ui.downloads[0].text());
  assert.equal(brief.schema, 'chat-brief-2');
  assert.deepEqual(brief.owner_messages, [{question_shown: null, text: 'Fictional idea'},
    {question_shown: {text: 'Where will you use it?', decision: 'Changes the devices.'}, text: 'On my laptop.'}]);
  assert.deepEqual(brief.developer_view.confirmed, [{statement: 'It is a fictional idea.', quote: 'Fictional idea'}]);
});

test('The unknown button sends a plain unknown answer', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result()));
  await ui.start('Fictional idea');
  ui.replies.push((body) => answered(body, result(null)));
  await ui.el('unknown').fire('click');
  await settle();
  assert.equal(ui.sent().answer, 'I do not know.');
  assert.equal(ui.el('clarification').hidden, true);
});

test('A server-reported failure is stopped, keeps the input and retries without repeating it', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result(null)));
  await ui.start('Fictional idea');
  ui.replies.push((body) => failed(body));
  await ui.correct('Members only.');
  assert.match(ui.el('status').textContent, /^Stopped, not running\./);
  assert.match(ui.el('submitted').textContent, /Members only\./);
  assert.match(ui.el('disposition').textContent, /Outdated/);
  assert.equal(ui.el('download').disabled, true);
  let retried;
  ui.replies.push((body) => { retried = body; return answered(body, result(null)); });
  await ui.el('retry').fire('click');
  assert.equal(retried.answer, null);
  assert.equal(retried.session.conversation.filter((t) => t.text === 'Members only.').length, 1);
  assert.equal(ui.el('download').disabled, false);
});

test('A lost response is resent once, and nothing else is sent meanwhile', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result(null)));
  await ui.start('Fictional idea');
  ui.replies.push(() => { throw new Error('Fictional lost response.'); });
  await ui.correct('Members only.');
  const sent = ui.calls.length;
  await ui.correct('Also free.');
  assert.equal(ui.calls.length, sent);
  assert.match(ui.el('status').textContent, /has not been used yet/);
  let retried;
  ui.replies.push((body) => { retried = body; return answered(body, result(null)); });
  await ui.el('retry').fire('click');
  assert.equal(retried.answer, 'Members only.');
});

test('A provisional request survives a reload, and New idea deletes the stored copy', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result()));
  await ui.start('Fictional idea');
  ui.replies.push((body) => failed(body));
  await ui.el('provisional').fire('click');
  const reloaded = await page(ui.storage);
  await settle();
  assert.equal(reloaded.el('original').textContent, 'Fictional idea');
  assert.equal(reloaded.el('download').disabled, false, 'The owner added nothing, so the result is still current');
  assert.equal(reloaded.el('clarification').hidden, false, 'Its question can still be answered');
  let retried;
  reloaded.replies.push((body) => { retried = body; return answered(body, result(null)); });
  await reloaded.el('retry').fire('click');
  assert.equal(retried.provisional, true);
  await reloaded.el('reset').fire('click');
  assert.equal(ui.storage.size, 0);
});

test('Rejected input offers no Retry', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result(null)));
  await ui.start('Fictional idea');
  ui.replies.push(() => response({code: 'invalid_input', error: 'Enter an answer or correction.',
    failure: {code: 'invalid_input', message: 'Enter an answer or correction.', next_action: 'Check your entry.', retry: false}}, false));
  await ui.correct('Rejected.');
  assert.equal(ui.el('retry').hidden, true);
  assert.match(ui.el('submitted').textContent, /was not used/);
  assert.equal(ui.el('download').disabled, false, 'The unchanged current result stays exportable');
});

test('A disabled Download says what unlocks it', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result('Where will you use it?', 'needs_answer')));
  await ui.start('Fictional idea');
  assert.equal(ui.el('download').disabled, true);
  assert.equal(ui.el('export-hint').hidden, false);
  assert.match(ui.el('export-hint').textContent, /save a brief now, press “Show a provisional result”\. Answering the question may lead to another question/);
  ui.replies.push((body) => failed(body));
  await ui.correct('Members only.');
  assert.match(ui.el('export-hint').textContent, /off until your latest input has a result/);
  ui.replies.push((body) => answered(body, result(null)));
  await ui.el('retry').fire('click');
  assert.equal(ui.el('download').disabled, false);
  assert.equal(ui.el('export-hint').hidden, true);
});

test('A refused correction stays in the box', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result(null)));
  await ui.start('Fictional idea');
  ui.replies.push(() => { throw new Error('Fictional lost response.'); });
  await ui.correct('Members only.');
  assert.equal(ui.el('correction').value, '');
  await ui.correct('Also free.');
  assert.equal(ui.el('correction').value, 'Also free.');
});

test('When storage stops working, a reload does not bring back an outdated result as current', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result(null)));
  await ui.start('Fictional idea');
  assert.equal(ui.storage.size, 1);
  ui.storage.full = true;
  ui.replies.push((body) => failed(body));
  await ui.correct('Members only.');
  assert.equal(ui.storage.size, 0);
});

test('After a restart, a reload offers Retry for the input the server limit stopped', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result(null)));
  await ui.start('Fictional idea');
  ui.replies.push((body) => ({...failed(body), error: {code: 'server_limit', message: 'Fictional limit.', next_action: 'Restart.', retry: false}}));
  await ui.correct('Members only.');
  assert.equal(ui.el('retry').hidden, true);
  const reloaded = await page(ui.storage);
  await settle();
  assert.equal(reloaded.el('retry').hidden, false);
  assert.match(reloaded.el('submitted').textContent, /is kept.*Members only\./);
});

test('The page shows what the owner confirmed apart from assumptions', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result(null)));
  await ui.start('Fictional idea');
  assert.match(ui.el('owner').textContent, /What you told me.*It is a fictional idea\. \(your words: “Fictional idea”\).*Assumptions, not confirmed by you.*A fictional assumption\./s);
});

test('A draft answer is not sent for the next question', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result('Who can see it?')));
  await ui.start('Fictional idea');
  ui.el('answer').value = 'Members only';
  ui.replies.push((body) => answered(body, result('How much can you spend?')));
  await ui.correct('It also needs photos.');
  assert.match(ui.el('question').textContent, /How much/);
  assert.equal(ui.el('answer').value, '');
  assert.equal(ui.el('draft').hidden, false);
  assert.match(ui.el('draft').textContent, /Members only/);
  const sent = ui.calls.length;
  await ui.el('reply-form').fire('submit');
  assert.equal(ui.calls.length, sent);
  ui.replies.push((body) => answered(body, result('Which phone?')));
  await ui.answer('Nothing');
  assert.equal(ui.el('draft').hidden, true, 'An old note does not stay with a later question');
});

test('A draft stays while the same question is still open', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result('Who can see it?')));
  await ui.start('Fictional idea');
  ui.el('answer').value = 'Members only';
  ui.replies.push((body) => failed(body));
  await ui.correct('It also needs photos.');
  ui.replies.push((body) => answered(body, result('Who can see it?')));
  await ui.el('retry').fire('click');
  assert.equal(ui.el('answer').value, 'Members only');
});

test('Ideas saved by earlier versions are deleted, even while the server is unavailable', async () => {
  for (const config of [{}, {unavailable: true}]) {
    const ui = await page(new Map([['meta-vibe-coding.session.v1', '{}'], ['meta-vibe-coding.chat.v1', '{}']]), config);
    assert.equal(ui.storage.size, 0);
  }
});

test('The same words asked about another decision are another question', async () => {
  const ui = await page();
  const about = (decision) => { const value = result('Who should see it?'); value.question.decision = decision; return value; };
  ui.replies.push((body) => answered(body, about('Access to the visiting days.')));
  await ui.start('Fictional idea');
  ui.el('answer').value = 'Everyone';
  ui.replies.push((body) => answered(body, about('Access to the health notes.')));
  await ui.correct('Add health notes.');
  assert.equal(ui.el('answer').value, '');
  assert.match(ui.el('draft').textContent, /Everyone/);
});

test('A draft is still shown when no question follows', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result('Who can see it?')));
  await ui.start('Fictional idea');
  ui.el('answer').value = 'Members only';
  ui.replies.push((body) => answered(body, result(null)));
  await ui.correct('It also needs photos.');
  assert.equal(ui.el('clarification').hidden, true);
  assert.equal(ui.el('draft').hidden, false);
  assert.match(ui.el('draft').textContent, /not sent.*Members only/);
});

test('A late response does not replace a newer idea in the same tab', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result(null)));
  await ui.start('First idea');
  let late;
  ui.replies.push((body) => new Promise((resolve) => { late = () => resolve(answered(body, result(null))); }));
  const waiting = ui.correct('Private notes.');
  await settle();
  await ui.el('reset').fire('click');
  ui.replies.push((body) => answered(body, result(null)));
  await ui.start('Second idea');
  late(); await waiting;
  assert.equal(ui.el('original').textContent, 'Second idea');
  assert.doesNotMatch([...ui.storage.values()].join(), /Private notes/);
});

test('A late response does not bring back an idea deleted in another tab', async () => {
  for (const next of [null, 'Second idea']) {
    const first = await page();
    first.replies.push((body) => answered(body, result(null)));
    await first.start('First idea');
    let late;
    first.replies.push((body) => new Promise((resolve) => { late = () => resolve(answered(body, result(null))); }));
    const waiting = first.correct('Private notes.');
    await settle();
    const second = await page(first.storage);
    await settle();
    await second.el('reset').fire('click');
    if (next) { second.replies.push((body) => answered(body, result(null))); await second.start(next); }
    late(); await waiting;
    assert.doesNotMatch([...first.storage.values()].join(), /Private notes|First idea/);
    assert.equal(first.storage.size, next ? 1 : 0);
    assert.match(first.el('unsaved').textContent, next ? /Another tab started.*Download a brief/ : /was deleted.*Download a brief/);
    await first.el('reset').fire('click');
    assert.equal(first.storage.size, next ? 1 : 0, 'Nor does it delete the other tab\'s idea');
  }
});

test('The page says when the browser did not save, and stops saying it once it does', async () => {
  const ui = await page();
  ui.storage.full = true;
  ui.replies.push((body) => answered(body, result(null)));
  await ui.start('Fictional idea');
  assert.equal(ui.el('unsaved').hidden, false);
  assert.match(ui.el('unsaved').textContent, /did not save.*reload would lose/);
  ui.storage.full = false;
  ui.replies.push((body) => answered(body, result(null)));
  await ui.correct('Members only.');
  assert.equal(ui.el('unsaved').hidden, true);
  assert.equal(ui.storage.size, 1);
});

test('An unsent input keeps the old brief from being saved as current', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result(null)));
  await ui.start('Fictional idea');
  ui.replies.push(() => { throw new Error('Fictional lost response.'); });
  await ui.correct('Members only.');
  assert.match(ui.el('disposition').textContent, /Outdated/);
  assert.equal(ui.el('download').disabled, true);
});

test('A reload does not offer Retry while the server still has no call left', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result(null)));
  await ui.start('Fictional idea');
  ui.replies.push((body) => ({...failed(body), error: {code: 'server_limit', message: 'Fictional limit.', next_action: 'Restart.', retry: false}}));
  await ui.correct('Members only.');
  const reloaded = await page(ui.storage, {server_calls_left: 0});
  await settle();
  assert.equal(reloaded.el('retry').hidden, true);
});

test('With no call left, the page does not promise that a provisional result unlocks the brief', async () => {
  const ui = await page();
  ui.replies.push((body) => ({...answered(body, result('Where will you use it?', 'needs_answer')), server_calls_left: 0}));
  await ui.start('Fictional idea');
  assert.match(ui.el('export-hint').textContent, /no agent call is left/);
});

test('Two tabs with the same idea do not overwrite each other', async () => {
  const first = await page();
  first.replies.push((body) => answered(body, result(null)));
  await first.start('Fictional idea');
  const second = await page(first.storage);
  second.replies.push((body) => answered(body, result(null)));
  await second.correct('Members only.');
  assert.equal(second.el('unsaved').hidden, true);
  first.replies.push((body) => answered(body, result(null)));
  await first.correct('Add photos.');
  assert.match(first.el('unsaved').textContent, /changed in another tab.*Download a brief/);
  assert.match([...first.storage.values()].join(), /Members only/);
  assert.doesNotMatch([...first.storage.values()].join(), /Add photos/);
  await first.el('reset').fire('click');
  assert.match([...first.storage.values()].join(), /Members only/, 'New idea deletes only what this tab saved');
  first.replies.push((body) => answered(body, result(null)));
  await first.start('Second idea');
  assert.match([...first.storage.values()].join(), /Second idea/);
  assert.equal(first.el('unsaved').hidden, true);
});

test('Input that arrives after the idea limit does not lock the last brief', async () => {
  const limit = (body) => ({...failed(body), error: {code: 'limit', message: 'Time limit.', next_action: 'Start a new idea.', retry: false}});
  for (const retriedFirst of [false, true]) {
    const ui = await page();
    ui.replies.push((body) => answered(body, result(null, 'ready')));
    await ui.start('Fictional idea');
    if (retriedFirst) { ui.replies.push((body) => failed(body)); }
    ui.replies.push(limit);
    await ui.correct('Members only.');
    if (retriedFirst) await ui.el('retry').fire('click');
    for (const shown of [ui, await page(ui.storage)]) {
      await settle();
      assert.equal(shown.el('download').disabled, false);
      assert.match(shown.el('submitted').textContent, /was not used.*Members only/);
      assert.equal(shown.el('disposition').textContent, 'provisional · without all of your input');
      assert.equal(shown.el('retry').hidden, true);
      await shown.el('download').fire('click');
      const brief = JSON.parse(await shown.downloads.at(-1).text());
      assert.deepEqual(brief.not_assessed.texts, ['Members only.']);
      assert.equal(brief.developer_view.disposition, 'provisional', 'A result that ignores the last input is not ready');
      assert.doesNotMatch(JSON.stringify([brief.owner_messages, brief.developer_view]), /Members only/);
      const sent = shown.calls.length;
      await shown.correct('Also free.');
      assert.equal(shown.calls.length, sent);
      assert.equal(shown.el('correction').value, 'Also free.');
      assert.match(shown.el('submitted').textContent, /Members only/, 'A later refusal does not replace the first input');
    }
  }
});

test('Without an agent call left, a reload offers neither Retry nor a provisional result', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result('Where will you use it?', 'needs_answer')));
  await ui.start('Fictional idea');
  ui.replies.push((body) => failed(body));
  await ui.el('provisional').fire('click');
  const none = await page(ui.storage, {server_calls_left: 0});
  await settle();
  assert.equal(none.el('retry').hidden, true);
  assert.equal(none.el('provisional').hidden, true);
  assert.match(none.el('status').textContent, /No agent call is left/);
  const restarted = await page(ui.storage, {server_calls_left: 3});
  await settle();
  assert.equal(restarted.el('retry').hidden, false);
  assert.equal(restarted.el('provisional').hidden, false);
});

test('A response to another request stops the step instead of leaving it running', async () => {
  const ui = await page();
  ui.replies.push((body) => ({...answered(body, result(null)), request_id: 'another'}));
  await ui.start('Fictional idea');
  assert.match(ui.el('status').textContent, /^Stopped waiting/);
  assert.equal(ui.el('retry').hidden, false);
  assert.equal(ui.el('result').hidden, true);
});

test('When the idea is over and still needs an answer, the page offers no way that cannot work', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result('Where will you use it?', 'needs_answer')));
  await ui.start('Fictional idea');
  ui.replies.push((body) => ({...failed(body), error: {code: 'limit', message: 'Time limit.', next_action: 'Start a new idea.', retry: false}}));
  await ui.answer('On my laptop.');
  assert.equal(ui.el('provisional').hidden, true);
  assert.equal(ui.el('clarification').hidden, true);
  assert.match(ui.el('export-hint').textContent, /No brief can be saved.*reached its limit/);
  assert.match(ui.el('submitted').textContent, /not used.*On my laptop/);
});

test('Without an agent call left, a correction stays in the box and the brief can be saved', async () => {
  const ui = await page();
  ui.replies.push((body) => ({...answered(body, result(null, 'ready')), server_calls_left: 0}));
  await ui.start('Fictional idea');
  const sent = ui.calls.length;
  await ui.correct('Members only.');
  assert.equal(ui.calls.length, sent);
  assert.equal(ui.el('correction').value, 'Members only.');
  assert.match(ui.el('status').textContent, /Nothing was sent: no agent call is left/);
  assert.equal(ui.el('download').disabled, false);
});

test('Input the server limit stopped is said to be kept, before and after a restart', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result(null)));
  await ui.start('Fictional idea');
  ui.replies.push((body) => ({...failed(body), server_calls_left: 0, error: {code: 'server_limit', message: 'Fictional limit.', next_action: 'Restart.', retry: false}}));
  await ui.correct('Members only.');
  assert.match(ui.el('submitted').textContent, /is kept and will be used.*Members only/);
  const restarted = await page(ui.storage, {server_calls_left: 3});
  await settle();
  assert.match(restarted.el('submitted').textContent, /is kept and will be used.*Members only/);
  assert.equal(restarted.el('retry').hidden, false);
});

test('The page says that the agent stopped only when the server knows it', async () => {
  const ui = await page();
  ui.replies.push((body) => ({...failed(body), error: {code: 'still_running', message: 'It may still be running.', next_action: 'Check the log.', retry: true, stopped: false}}));
  await ui.start('Fictional idea');
  assert.match(ui.el('status').textContent, /^Stopped waiting\. It may still be running\. .*end the one named in its log\. Check the log\./);
  ui.replies.push(() => { throw new Error('Fictional lost response.'); });
  await ui.el('retry').fire('click');
  assert.match(ui.el('status').textContent, /^Stopped waiting\..*may still be running/);
  assert.doesNotMatch(ui.el('status').textContent, /not running/);
});

test('Ideas saved without a revision are protected from another tab too', async () => {
  const old = async () => {
    const ui = await page();
    ui.replies.push((body) => answered(body, result(null)));
    await ui.start('Fictional idea');
    for (const [key, value] of ui.storage) { const saved = JSON.parse(value); delete saved.revision; ui.storage.set(key, JSON.stringify(saved)); }
    return ui.storage;
  };
  const storage = await old();
  const [first, second] = [await page(storage), await page(storage)];
  first.replies.push((body) => answered(body, result(null)));
  await first.correct('Keep private.');
  assert.equal(first.el('unsaved').hidden, true);
  second.replies.push((body) => answered(body, result(null)));
  await second.correct('Add photos.');
  assert.match([...storage.values()].join(), /Keep private/);
  assert.match(second.el('unsaved').textContent, /changed in another tab/);
  const restored = await page(await old());
  await restored.el('reset').fire('click');
  assert.equal(restored.storage.size, 0, 'New idea deletes it');
});

const tooLong = (body) => ({...failed(body), session: body.session, error: {code: 'too_long', message: 'Too long.', next_action: 'Send a shorter entry.', retry: false}});

test('An entry refused as too large leaves room for a shorter one and stays in every later brief', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result(null, 'ready')));
  await ui.start('Fictional idea');
  ui.replies.push(tooLong);
  await ui.correct('A long entry.');
  ui.replies.push((body) => ({...failed(body), session: body.session}));
  await ui.el('retry').fire('click');  // Hidden, but any other failing request does the same.
  ui.replies.push((body) => answered(body, result(null, 'ready')));
  for (const step of [async () => {}, () => ui.correct('Short.')]) {
    await step();
    assert.doesNotMatch(JSON.stringify(ui.sent()), /A long entry/);
    for (const shown of [ui, await page(ui.storage)]) {
      assert.equal(shown.el('disposition').textContent, 'provisional · without all of your input');
      assert.match(shown.el('submitted').textContent, /was not used.*A long entry/);
      const brief = JSON.parse(shown.el('brief').textContent);
      assert.deepEqual(brief.not_assessed.texts, ['A long entry.']);
      assert.equal(brief.developer_view.disposition, 'provisional');
    }
  }
  await ui.el('reset').fire('click');
  ui.replies.push((body) => answered(body, result(null, 'ready')));
  await ui.start('Second idea');
  assert.equal(ui.el('disposition').textContent, 'ready', 'Another idea starts clean');
  assert.equal(ui.el('submitted').hidden, true);
});

test('An entry refused as too large does not take earlier input with it', async () => {
  for (const withResult of [true, false]) {
    const ui = await page();
    if (withResult) ui.replies.push((body) => answered(body, result(null)));
    ui.replies.push((body) => failed(body));
    await ui.start('Fictional idea');
    if (withResult) await ui.correct('Members only.');
    ui.replies.push(tooLong);
    await ui.correct('A long entry.');
    assert.equal(ui.el('retry').hidden, false);
    assert.match(ui.el('status').textContent, /shorter entry\. Or press Retry to go on without it/);
    assert.match(ui.el('submitted').textContent, withResult ? /is kept.*Members only.*not used.*A long entry/ : /^This input was not used.*A long entry/);
    ui.replies.push((body) => answered(body, result(null)));
    if (withResult) await ui.el('retry').fire('click'); else await ui.correct('Short.');
    const sent = JSON.stringify(ui.sent());
    assert.match(sent, withResult ? /Members only/ : /Short/);
    assert.doesNotMatch(sent, /A long entry/);
    assert.equal(ui.el('download').disabled, false);
  }
});

test('A request refused at the limit also returns earlier input that has no result yet', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result(null)));
  await ui.start('Fictional idea');
  ui.replies.push((body) => failed(body));
  await ui.correct('Members only.');
  ui.replies.push(() => response({code: 'limit', error: 'Length limit.',
    failure: {code: 'limit', message: 'Length limit.', next_action: 'Start a new idea.', retry: false}}, false));
  await ui.correct('Add photos.');
  assert.equal(ui.el('download').disabled, false);
  assert.deepEqual(JSON.parse(ui.el('brief').textContent).not_assessed.texts, ['Members only.', 'Add photos.']);
});

test('An idea started without an agent call left survives the restart the page asks for', async () => {
  const ui = await page(new Map(), {server_calls_left: 0});
  await ui.start('Fictional idea');
  assert.equal(ui.calls.length, 1, 'Nothing is sent to the agent');
  assert.match(ui.el('status').textContent, /^Not sent to the agent\. Your idea is kept here.*restart it; then reload this page and press Retry/);
  const waiting = await page(ui.storage, {server_calls_left: 0});
  assert.equal(waiting.el('retry').hidden, true);
  const restarted = await page(ui.storage, {server_calls_left: 3});
  assert.equal(restarted.el('original').textContent, 'Fictional idea');
  restarted.replies.push((body) => answered(body, result(null)));
  await restarted.el('retry').fire('click');
  assert.equal(restarted.el('download').disabled, false);
});

test('A tab says at once that another tab replaced its idea', async () => {
  const storage = new Map();
  const [first, second] = [await page(storage), await page(storage)];
  first.replies.push((body) => answered(body, result(null)));
  await first.start('First idea');
  assert.equal(first.el('unsaved').hidden, true);
  second.replies.push((body) => answered(body, result(null)));
  await second.start('Second idea');
  assert.match(first.el('unsaved').textContent, /Another tab started a new idea.*Download a brief/);
  assert.equal(second.el('unsaved').hidden, true);
  await second.el('reset').fire('click');
  assert.match(first.el('unsaved').textContent, /was deleted/);
});

test('Input that can never be used is not promised another attempt before the first result either', async () => {
  const ui = await page();
  ui.replies.push((body) => failed(body));
  await ui.start('Fictional idea');
  ui.replies.push((body) => ({...failed(body), error: {code: 'limit', message: 'Time limit.', next_action: 'Start a new idea.', retry: false}}));
  await ui.correct('Members only.');
  assert.equal(ui.el('submitted').textContent, 'Your last input was not used. Copy it if you need it: “Members only.”');
});

test('After an update, the page shows what the owner wrote before and leaves the old copy to its own tab', async () => {
  const conversation = [{role: 'owner', text: 'Fictional idea'}, {role: 'assistant', text: '{}'}, {role: 'owner', text: 'Add photos.'}, {role: 'owner', text: 'Fictional idea'}];
  const old = JSON.stringify({session: {conversation}, failure: {code: 'still_running', stopped: false, kept: 'Members only.'}, unsent: {answer: 'And dates.'}});
  const storage = new Map([['meta-vibe-coding.chat.v2', old]]);
  const ui = await page(storage);
  assert.match(ui.el('status').textContent, /^The app was updated.*its result can no longer be shown.*“Fictional idea” “Add photos\.” “Fictional idea” .*never used in a result: “Members only\.” “And dates\.” .*end the one named/);
  assert.equal(ui.el('original').textContent, '');
  assert.equal(storage.get('meta-vibe-coding.chat.v2'), old, 'A reload still shows it');
  ui.replies.push((body) => answered(body, result(null)));
  await ui.start('New idea');
  assert.deepEqual([...storage.keys()], ['meta-vibe-coding.chat.v3']);
  storage.set('meta-vibe-coding.chat.v2', old);  // A tab from before the update writes again.
  const later = await page(storage);
  assert.equal(later.el('original').textContent, 'New idea');
  for (const broken of ['not JSON', 'null', '{}']) assert.equal((await page(new Map([['meta-vibe-coding.chat.v2', broken]]))).el('entry').hidden, false);
});

test('The page says so when a request never reached the agent, and keeps the warning about a process', async () => {
  const ui = await page();
  ui.replies.push((body) => ({...failed(body), error: {code: 'busy', message: 'Another request is running.', next_action: 'Wait.', retry: true, stopped: true, ran: false}}));
  await ui.start('Fictional idea');
  assert.equal(ui.el('status').textContent, 'Not sent to the agent. Another request is running. Wait.');
  ui.replies.push((body) => ({...failed(body), server_calls_left: 0, error: {code: 'still_running', message: 'M.', next_action: 'Then press Retry.', retry: true, stopped: false, ran: true}}));
  await ui.el('retry').fire('click');
  assert.match(ui.el('status').textContent, /^Stopped waiting\. M\. .*end the one named in its log\. No agent call is left/);
});

test('A page from before an update shows the input it could not send and does not lock the brief', async () => {
  const oldPage = () => response({code: 'old_page', error: 'M.',
    failure: {code: 'old_page', message: 'The app was updated. Reload this page.', next_action: 'Then send it again.', retry: false, stopped: true, ran: false}}, false);
  for (const withResult of [true, false]) {
    const ui = await page();
    ui.replies.push((body) => withResult ? answered(body, result(null, 'ready')) : failed(body), oldPage);
    await ui.start('Fictional idea');
    await ui.correct('Members only.');
    assert.match(ui.el('status').textContent, /^Not sent to the agent\. The app was updated/);
    assert.match(ui.el('submitted').textContent, /^This input was not used.*“Members only\.”/);
    assert.equal(ui.el('download').disabled, !withResult);
    const later = await page(ui.storage);
    assert.match(later.el('status').textContent, /nothing was sent\. Send your latest input again\./);
    assert.match(later.el('submitted').textContent, /“Members only\.”/);
    assert.equal(later.el('retry').hidden, withResult, 'The idea itself still waits for its first result');
    later.replies.push((body) => answered(body, result(null, 'ready')));
    await later.correct('Members only.');
    assert.equal(later.el('download').disabled, false);
    assert.equal(later.el('disposition').textContent, 'ready', 'The same words were sent again and count now');
    assert.equal(later.el('submitted').hidden, true);
  }
});

test('A Retry refused by an update is offered again after the reload', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result(null)), (body) => failed(body), () => response({code: 'old_page', error: 'M.',
    failure: {code: 'old_page', message: 'The app was updated.', next_action: 'Then send it again.', retry: false, stopped: true, ran: false}}, false));
  await ui.start('Fictional idea');
  await ui.correct('Members only.');
  await ui.el('retry').fire('click');
  const later = await page(ui.storage);
  assert.equal(later.el('status').textContent, 'Not sent to the agent. The app was updated, so nothing was sent. Press Retry.');
  assert.match(later.el('submitted').textContent, /^Your last input is kept.*“Members only\.”$/);
  later.replies.push((body) => answered(body, result(null, 'ready')));
  await later.el('retry').fire('click');
  assert.equal(later.sent().session.conversation.filter((turn) => turn.text === 'Members only.').length, 1);
  assert.equal(later.el('disposition').textContent, 'ready');
});

test('With no agent call left, a refused entry does not offer a Retry for earlier input', async () => {
  const ui = await page();
  ui.replies.push((body) => failed(body));
  await ui.start('Fictional idea');
  ui.replies.push((body) => ({...tooLong(body), server_calls_left: 0}));
  await ui.correct('A long entry.');
  assert.equal(ui.el('retry').hidden, true);
  assert.match(ui.el('status').textContent, /No agent call is left/);
  const restarted = await page(ui.storage, {server_calls_left: 3});
  assert.equal(restarted.el('retry').hidden, false);
});

test('Every input that waits for a result is shown', async () => {
  const ui = await page();
  for (const _ of 'abc') ui.replies.push((body) => failed(body));
  await ui.start('Fictional idea');
  await ui.correct('Members only.');
  await ui.correct('Add photos.');
  assert.equal(ui.el('submitted').textContent, 'Your latest inputs are kept and will be used on the next attempt: “Members only.” “Add photos.”');
});

test('A refused correction that repeats earlier waiting words stays marked as not used', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result()), failed, failed, () => response({code: 'old_page', error: 'M.',
    failure: {code: 'old_page', message: 'The app was updated.', next_action: 'Then send it again.', retry: false, stopped: true, ran: false}}, false));
  await ui.start('Fictional idea');
  await ui.correct('Staff only.');
  await ui.correct('Include volunteers.');
  await ui.correct('Staff only.');  // Back to the first wish, but refused.
  const later = await page(ui.storage);
  assert.equal(later.el('retry').hidden, false);
  later.replies.push((body) => answered(body, result(null, 'ready')));
  await later.el('retry').fire('click');
  assert.deepEqual(JSON.parse(later.el('brief').textContent).not_assessed.texts, ['Staff only.']);
  assert.match(later.el('submitted').textContent, /^This input was not used.*“Staff only\.”/);
  // Sent again, it counts, also when the first attempt fails and Retry finishes it.
  later.replies.push(failed, (body) => answered(body, result(null, 'ready')));
  await later.correct('Staff only.');
  assert.equal(later.el('retry').hidden, false);
  await later.el('retry').fire('click');
  assert.equal(JSON.parse(later.el('brief').textContent).not_assessed, undefined);
});

test('The words for a coding agent name only parts that a brief can have', async () => {
  const html = readFileSync(join(staticDir, 'index.html'), 'utf8');
  const named = [...html.match(/<pre id="handover-words">([\s\S]*?)<\/pre>/)[1].matchAll(/"([a-z_]+)"/g)].map((match) => match[1]);
  const ui = await page();
  ui.replies.push((body) => answered(body, result(null)));
  await ui.start('Fictional idea');
  ui.replies.push(tooLong);
  await ui.correct('A long entry.');
  const brief = JSON.parse(ui.el('brief').textContent);
  assert.deepEqual(named, ['text', 'owner_messages', 'question_shown', 'confirmed', 'not_assessed']);
  for (const part of named) assert.ok(part in brief || part in brief.developer_view || part in brief.owner_messages[0], part);
});

test('The words for building and for checking use the same file', async () => {
  const html = readFileSync(join(staticDir, 'index.html'), 'utf8');
  const words = (id) => html.match(new RegExp(`<pre id="${id}">([\\s\\S]*?)</pre>`))[1];
  assert.match(words('handover-words'), /write the file agreed\.md/);
  assert.match(words('checking-words'), /^I am not a programmer\..*The file agreed\.md says what we agreed\./);
  assert.match(words('delivery-words'), /^I am not a programmer\..*the file agreed\.md says what we agreed\./);
});

test('The words for reaching other people have one part to fill in and wait for a yes', async () => {
  const html = readFileSync(join(staticDir, 'index.html'), 'utf8');
  const words = html.match(/<pre id="delivery-words">([\s\S]*?)<\/pre>/)[1];
  assert.equal(words.match(/\[[^\]]+\]/g).length, 1);
  assert.ok(words.indexOf('before I have seen your whole plan and said yes') < words.indexOf('After my yes'));
});

test('The words for looking after a tool have one part to fill in, protect the folder first and leave a record', async () => {
  const html = readFileSync(join(staticDir, 'index.html'), 'utf8');
  const words = html.match(/<pre id="care-words">([\s\S]*?)<\/pre>/)[1];
  assert.equal(words.match(/\[[^\]]+\]/g).length, 1);
  const order = ['Until I have seen your plan and said yes, change nothing', 'must not remove what I have entered since', 'Wait for my yes.', 'After my yes, first copy the whole folder', 'changes.md in the tool\'s folder', 'Name none that a way back in changes.md still needs', 'of the copies I have to keep', 'see that the copy works'].map((part) => words.indexOf(part));
  assert.ok(order.every((at, n) => at > (n ? order[n - 1] : -1)), String(order));
});

test('The words for handing over a task have one part to fill in, wait for a yes and leave it switched off', async () => {
  const html = readFileSync(join(staticDir, 'index.html'), 'utf8');
  const words = html.match(/<pre id="recurring-words">([\s\S]*?)<\/pre>/)[1];
  assert.equal(words.match(/\[[^\]]+\]/g).length, 1);
  const order = ['the files and places that the task works with are my originals', 'Until I have seen your plan and said yes, change nothing', 'use a small program on this computer and no agent', 'What is in doubt stays as it is', 'Every run writes a line with the date', 'how I take back what one run did', 'taking it back changes nothing', 'Switching off must always work', 'Wait for my yes.', 'show me the changed plan and wait again', 'After my yes, first copy the whole folder', 'use the same buttons that I will use', 'see that nothing starts any more', 'Leave it switched off.'].map((part) => words.indexOf(part));
  assert.ok(order.every((at, n) => at > (n ? order[n - 1] : -1)), String(order));
});

const refusedByUpdate = () => response({code: 'old_page', error: 'M.',
  failure: {code: 'old_page', message: 'The app was updated.', next_action: 'Then send it again.', retry: false, stopped: true, ran: false}}, false);

test('A refused answer is not cleared by the same word as the answer to another question', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result('May we publish names?')), refusedByUpdate);
  await ui.start('Fictional idea');
  await ui.answer('No');
  const later = await page(ui.storage);
  later.replies.push((body) => answered(body, result('Email reports?')), failed, (body) => answered(body, result(null, 'ready')));
  await later.correct('Send a monthly report.');
  await later.answer('No');
  await later.el('retry').fire('click');
  assert.equal(later.el('disposition').textContent, 'provisional · without all of your input');
  assert.deepEqual(JSON.parse(later.el('brief').textContent).not_assessed.texts, ['No (answer to: May we publish names?)']);
});

test('A refused answer that is given again to the same question counts', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result()), refusedByUpdate);
  await ui.start('Fictional idea');
  await ui.answer('No');
  const later = await page(ui.storage);
  later.replies.push((body) => answered(body, result(null, 'ready')));
  await later.answer('No');
  assert.equal(later.el('disposition').textContent, 'ready');
});

test('What was typed but refused is still in its box after the reload the page asks for', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result()), (body) => ({...failed(body), session: body.session, server_calls_left: 0}));
  await ui.start('Fictional idea');
  ui.replies[0] = () => { throw new Error('Fictional lost response.'); };
  await ui.correct('Include volunteers.');
  await ui.correct('Staff only.');
  assert.equal(ui.calls.filter((call) => call.path === '/api/chat').length, 2);
  const later = await page(ui.storage);
  assert.equal(later.el('correction').value, 'Staff only.');
  assert.match(later.el('submitted').textContent, /has not been sent yet/);
  later.replies.push((body) => answered(body, result(null, 'ready')));
  await later.el('retry').fire('click');
  assert.equal(later.el('correction').value, 'Staff only.');
  assert.equal(later.el('submitted').hidden, false, 'The brief does not contain it, and the page says so');
  later.replies.push((body) => answered(body, result(null, 'ready')));
  await later.correct('Staff only.');
  assert.equal(later.el('submitted').hidden, true);
  assert.equal((await page(ui.storage)).el('correction').value, '');
});

test('A draft answer survives a reload while its question is still open', async () => {
  const ui = await page(new Map(), {server_calls_left: 1});
  ui.replies.push((body) => ({...answered(body, result()), server_calls_left: 0}));
  await ui.start('Fictional idea');
  await ui.answer('On my laptop.');
  const later = await page(ui.storage, {server_calls_left: 3});
  assert.equal(later.el('answer').value, 'On my laptop.');
  assert.equal(later.el('draft').textContent, '', 'It is not reported as a draft for another question');
});

test('Input that no result will use is listed in the order in which it was sent', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result(null)), failed, refusedByUpdate);
  await ui.start('Fictional idea');
  await ui.correct('Permit volunteers.');
  await ui.correct('Staff only.');
  const later = await page(ui.storage);
  later.replies.push(() => response({code: 'limit', error: 'Time limit.', failure: {code: 'limit', message: 'Time limit.', next_action: 'Start a new idea.', retry: false}}, false));
  await later.el('retry').fire('click');
  assert.deepEqual(JSON.parse(later.el('brief').textContent).not_assessed.texts, ['Permit volunteers.', 'Staff only.']);
});

test('Unused input saved before it had a place and a question is still shown', async () => {
  const ui = await page();
  ui.replies.push((body) => answered(body, result(null, 'ready')));
  await ui.start('Fictional idea');
  const saved = JSON.parse(ui.storage.get('meta-vibe-coding.chat.v3'));
  ui.storage.set('meta-vibe-coding.chat.v3', JSON.stringify({...saved, leftOut: ['Staff only.'], typed: undefined, shownQuestion: undefined}));
  assert.match((await page(ui.storage)).el('submitted').textContent, /not used.*“Staff only\.”/);
});
