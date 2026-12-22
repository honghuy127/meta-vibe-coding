// The Level 0 page (D030). The server applies every step; this page only sends the owner's
// input, keeps the session in this browser and builds the brief from the current result.
const $ = (id) => document.getElementById(id);
const STORE = 'meta-vibe-coding.chat.v2';
// Ideas saved by earlier versions, which this page can no longer show or delete with “New idea”.
const OLD_STORES = ['meta-vibe-coding.session.v1', 'meta-vibe-coding.chat.v1'];
let session = null;
let previous = null;
let brief = null;
let currentRequest = null;
let pending = false;
let configured = false;
let requestSeconds = 300;
let ideaLimit = 7;
let serverCallsLeft = null;
let unsent = null;
let failure = null;
let lastProvisional = false;
let shownQuestion = null;

async function api(path, data) {
  const response = await fetch(path, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data)});
  const result = await response.json();
  if (!response.ok) {
    const error = new Error(result.error || 'The request failed. Your answers are still on this page.');
    error.failure = result.failure || null;
    throw error;
  }
  return result;
}
function save() {
  try {
    if (session) localStorage.setItem(STORE, JSON.stringify({session, previous, unsent, failure, lastProvisional}));
    else localStorage.removeItem(STORE);
  } catch (error) {
    // An older copy would come back on reload as a current result, without the latest input.
    try { localStorage.removeItem(STORE); } catch (blocked) { /* private window or blocked storage */ }
  }
}
function restore() {
  try {
    for (const key of OLD_STORES) localStorage.removeItem(key);
    const saved = JSON.parse(localStorage.getItem(STORE) || 'null');
    if (!saved?.session) return;
    ({session, previous = null, unsent = null, failure = null, lastProvisional = false} = saved);
    if (unsent && !failure) failure = {message: 'The page was reloaded before a result arrived.',
      next_action: 'Press Retry to send your input again.', retry: true};
    // These end when whoever runs the app restarts or connects it, which the page cannot see.
    if (configured && ['server_limit', 'disabled'].includes(failure?.code)) {
      failure = {...failure, next_action: 'If the app was restarted since then, press Retry.', retry: true};
    }
  } catch (error) { session = null; }
}
function status(text, kind = '') { $('status').textContent = text; $('status').className = kind; }
function section(title, items) {
  if (!items?.length) return;
  const heading = document.createElement('h3'); heading.textContent = title;
  const list = document.createElement('ul');
  for (const value of items) { const item = document.createElement('li'); item.textContent = value; list.append(item); }
  $('owner').append(heading, list);
}
function showQuestion(question) {
  // A draft written for one question must not be sent as the answer to the next.
  const draft = $('answer').value.trim();
  if (question.text !== shownQuestion) {
    $('draft').hidden = !draft;
    $('draft').textContent = draft ? `Not sent, because the question changed. You had typed: “${draft}”` : '';
    $('answer').value = '';
    shownQuestion = question.text;
  }
  $('question').textContent = question.text;
  $('why').textContent = `Why this matters: ${question.decision}`;
}
function ownerMessages() {
  // A short reply such as “Yes” means nothing without the question that was on the page.
  return session.conversation.flatMap((turn, index) => {
    if (turn.role !== 'owner') return [];
    const before = session.conversation[index - 1];
    const asked = before?.role === 'assistant' ? JSON.parse(before.text).question?.text ?? null : null;
    return [{question_shown: asked, text: turn.text}];
  });
}
function setPending(value) {
  pending = value;
  for (const id of ['reply', 'unknown', 'provisional', 'revise', 'retry', 'start']) $(id).disabled = value;
  $('start').disabled = value || !configured;
  $('download').disabled = value || !brief;
  showExportHint();
}
function showExportHint() {
  // A disabled Download button says nothing by itself; say what unlocks it.
  let text = '';
  if (!pending && !brief && !$('result').hidden) {
    if ($('disposition').textContent.startsWith('Outdated')) text = 'Saving a brief is off until your latest input has a result.';
    // Answering can bring another question, so the reliable way to a brief comes first.
    else if (!$('provisional').hidden) text = $('clarification').hidden ? 'To save a brief, press “Show a provisional result”.'
      : 'To save a brief now, press “Show a provisional result”. Answering the question may lead to another question first.';
  }
  $('export-hint').textContent = text;
  $('export-hint').hidden = !text;
}
function showFailure() {
  $('retry').hidden = !failure || failure.retry === false;
  $('submitted').hidden = true;
  if (!failure) return;
  status(`Stopped, not running. ${failure.message} ${failure.next_action || ''}`.trim(), 'stopped');
  const last = session?.conversation[session.conversation.length - 1];
  const waiting = last?.role === 'owner' && session.conversation.length > 1 ? last.text : null;
  const text = unsent?.answer ?? failure.kept ?? waiting;
  if (text) {
    $('submitted').hidden = false;
    $('submitted').textContent = failure.retry === false
      ? `Your last input was not used. Copy it if you need it: “${text}”`
      : `Your last input is kept and will be used on the next attempt: “${text}”`;
  }
}
function showUsage(usage = null) {
  if (!session) { $('usage').textContent = ''; return; }
  const parts = usage ? [usage.agent, usage.model || 'model not reported', `${usage.elapsed_seconds.toFixed(1)}s`] : [];
  parts.push(`Assessment ${session.calls_used} of ${ideaLimit} for this idea`);
  if (serverCallsLeft !== null) parts.push(`${serverCallsLeft} agent call${serverCallsLeft === 1 ? '' : 's'} left on this server`);
  $('usage').textContent = parts.join(' · ');
}
function render() {
  $('workspace').hidden = !session;
  $('entry').hidden = !!session;
  if (!session) return;
  $('original').textContent = session.conversation[0].text;
  const current = !!session.result && !unsent;
  const result = session.result || previous;
  $('result').hidden = !result;
  $('clarification').hidden = true;
  $('provisional').hidden = true;
  $('owner').replaceChildren();
  brief = null;
  $('brief').textContent = '';
  if (result) {
    const view = result.developer_view;
    $('disposition').textContent = current ? view.disposition.replaceAll('_', ' ') : 'Outdated · awaiting a new result';
    const text = document.createElement('p'); text.textContent = result.owner_view;
    $('owner').append(text);
    section('What you told me', view.confirmed?.map((item) => `${item.statement} (your words: “${item.quote}”)`));
    section('Assumptions, not confirmed by you', view.assumptions);
    section('Open decisions', view.open_questions);
    section('What a solution should satisfy', view.acceptance_criteria);
    if (current && result.question) {
      $('clarification').hidden = false;
      showQuestion(result.question);
    }
    $('provisional').hidden = !current || (!result.question && view.disposition !== 'needs_answer');
    if (current && view.disposition !== 'needs_answer') {
      // The brief is the current structured reply and the owner's own messages, nothing else.
      brief = {schema: 'chat-brief-2', raw_intent: session.conversation[0].text, owner_messages: ownerMessages(),
        owner_view: result.owner_view, developer_view: view};
      $('brief').textContent = JSON.stringify(brief, null, 2);
    } else $('brief').textContent = current ? JSON.stringify(view, null, 2) : 'Outdated result. Export is disabled until the current input is assessed.';
  }
  $('download').disabled = pending || !brief;
  showExportHint();
}
function canSend() {
  if (pending) return false;
  if (!unsent) return true;
  // Sending something else would silently drop the kept input.
  status('Your last input has not been used yet. Press Retry to send it, or start a new idea.', 'stopped');
  return false;
}
async function send(answer = null, provisional = false, resend = false) {
  if (!session || pending || (!resend && !canSend())) return;
  const requestId = crypto.randomUUID();
  currentRequest = requestId;
  lastProvisional = provisional;
  if (session.result) previous = session.result;
  unsent = {answer, provisional};
  failure = null;
  save();
  brief = null;
  $('result').hidden = !previous;
  if (previous) $('disposition').textContent = 'Outdated · updating';
  $('clarification').hidden = true;
  $('retry').hidden = true;
  $('submitted').hidden = true;
  setPending(true);
  status(`Running: the agent is considering the goal, consequences, and simplest useful option. This can take up to ${Math.ceil(requestSeconds / 60)} minutes.`, 'running');
  try {
    const result = await api('/api/chat', {session, request_id: requestId, answer, provisional});
    if (currentRequest !== requestId || result.request_id !== requestId) return;
    session = result.session;
    unsent = null;
    failure = result.error;
    if (result.server_calls_left !== undefined) serverCallsLeft = result.server_calls_left;
    setPending(false);
    if (!failure) status('Finished. Check the interpretation and any open decisions.', 'done');
    showFailure();
    showUsage(result.usage);
  } catch (error) {
    if (currentRequest !== requestId) return;
    failure = error.failure || {message: error.message, next_action: 'Press Retry to send your input again.', retry: true};
    if (failure.retry === false) { failure = {...failure, kept: unsent?.answer ?? null}; unsent = null; }
    setPending(false);
    showFailure();
  }
  save();
  render();
}
function retry() {
  if (unsent) return send(unsent.answer, unsent.provisional, true);
  // A server-reported failure already holds the owner's message; ask again without repeating it.
  return send(null, lastProvisional);
}
$('idea-form').addEventListener('submit', async (event) => {
  event.preventDefault();
  if (pending || !configured) return;
  const startId = crypto.randomUUID(); currentRequest = startId; setPending(true);
  try {
    const started = await api('/api/chat/start', {idea: $('idea').value.trim()});
    if (currentRequest !== startId) return;
    session = started; previous = null; unsent = null; failure = null; setPending(false); render();
    // The idea itself is the first owner message, so the first request carries no answer.
    await send(null, false);
  } catch (error) { if (currentRequest === startId) { setPending(false); status(error.message, 'stopped'); } }
});
$('reply-form').addEventListener('submit', async (event) => {
  event.preventDefault();
  const value = $('answer').value.trim();
  if (!value || !session?.result?.question || !canSend()) return;
  $('answer').value = '';
  await send(value);
});
$('unknown').addEventListener('click', () => { if (session?.result?.question) send('I do not know.'); });
$('provisional').addEventListener('click', () => send(null, true));
$('retry').addEventListener('click', () => retry());
$('correction-form').addEventListener('submit', async (event) => {
  event.preventDefault(); const value = $('correction').value.trim();
  if (!value || !canSend()) return;  // Refused text stays in the box.
  $('correction').value = ''; await send(value);
});
$('reset').addEventListener('click', () => {
  if (!confirm('Start a new idea? This clears the current session from the page.')) return;
  currentRequest = null; session = null; previous = null; brief = null; unsent = null; failure = null; setPending(false);
  save();
  for (const id of ['idea', 'answer', 'correction']) $(id).value = '';
  for (const id of ['original', 'owner', 'brief', 'question', 'why', 'draft', 'usage', 'disposition']) $(id).textContent = '';
  $('draft').hidden = true; shownQuestion = null;
  $('retry').hidden = true; $('submitted').hidden = true; status(''); render();
});
$('download').addEventListener('click', () => {
  if (!brief || pending) return;
  const url = URL.createObjectURL(new Blob([JSON.stringify(brief, null, 2)], {type: 'application/json'}));
  const link = document.createElement('a'); link.href = url; link.download = 'engineering-brief.json'; link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
fetch('/api/config').then((r) => { if (!r.ok) throw new Error('Backend unavailable'); return r.json(); }).then((config) => {
  $('agent').textContent = `${config.agent} · ${config.requested_model || 'model selected by the agent'}`;
  $('data-notice').textContent = config.data_notice;
  $('allowance-notice').textContent = config.allowance_notice;
  requestSeconds = config.limits?.request_seconds || 300;
  ideaLimit = config.limits?.idea_assessments || 7;
  configured = config.enabled === true;
  $('start').disabled = pending || !configured;
  if (!configured) status('The coding agent is not connected yet. Configure it before exploring an idea.');
  restore();
  if (session) { showFailure(); showUsage(); render(); }
}).catch(() => { $('agent').textContent = 'Agent unavailable'; $('start').disabled = true; });
