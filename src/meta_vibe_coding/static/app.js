// The Level 0 page (D030). The server applies every step; this page only sends the owner's
// input, keeps the session in this browser and builds the brief from the current result.
const $ = (id) => document.getElementById(id);
const BUILD = '__BUILD__';  // Filled in by the server, so that a page from before an update is told to reload.
const STORE = 'meta-vibe-coding.chat.v3';  // A new name whenever the saved fields change.
const EARLIER = 'meta-vibe-coding.chat.v2';
// Ideas saved by still earlier versions, which this page can no longer show or delete with “New idea”.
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
let leftOut = [];  // What the owner sent and no result will ever cover. Only a new idea clears it.
let lastProvisional = false;
let shownQuestion = null;
let settling = new Map();  // Open decisions of the result, each with its text box.
let drafts = [];  // Text typed for an open decision and not sent, as {asked, text}.
let storedRevision = null;  // Marks the copy this page last put in, or read from, the browser's storage.
// A copy saved before revisions existed is told apart by its whole text.
const revisionOf = (raw) => (raw === null ? null : JSON.parse(raw)?.revision ?? raw);

async function api(path, data) {
  const response = await fetch(path, {method: 'POST', headers: {'Content-Type': 'application/json', 'X-App-Build': BUILD}, body: JSON.stringify(data)});
  const result = await response.json();
  if (!response.ok) {
    const error = new Error(result.error || 'The request failed. Your answers are still on this page.');
    error.failure = result.failure || null;
    throw error;
  }
  return result;
}
function unsaved(reason) {
  $('unsaved').textContent = reason ? `${reason} A reload would lose this idea. Download a brief to keep it.` : '';
  $('unsaved').hidden = !reason;
}
function conflict(copy) {
  // Writing now would bring back an idea deleted in another tab, or replace what was entered there.
  unsaved(copy?.session?.started_at === session.started_at
    ? 'This idea was also changed in another tab. That version is the saved one, not this one.'
    : copy ? 'Another tab started a new idea, so this one is no longer saved in this browser.'
      : 'This idea was deleted from this browser, for example in another tab.');
}
function save() {
  let stored = null;
  try {
    const raw = localStorage.getItem(STORE);
    const copy = JSON.parse(raw);
    stored = revisionOf(raw);
    const ours = storedRevision !== null && stored === storedRevision;
    if (!session) {
      if (ours) localStorage.removeItem(STORE);  // What another tab saved is not this page's to delete.
      storedRevision = null;
      unsaved('');
    } else if (storedRevision !== null && !ours) {
      conflict(copy);
    } else {
      const revision = crypto.randomUUID();
      localStorage.setItem(STORE, JSON.stringify({session, previous, unsent, failure, leftOut, lastProvisional, drafts, revision}));
      storedRevision = revision;
      unsaved('');
    }
  } catch (error) {
    // An older copy would come back on reload as a current result, without the latest input.
    if (stored === storedRevision) try { localStorage.removeItem(STORE); } catch (blocked) { /* private window or blocked storage */ }
    storedRevision = null;
    unsaved(session ? 'This browser did not save the latest step.' : '');
  }
}
// The browser tells the other tabs when one of them writes, also while nothing happens on this page.
globalThis.addEventListener?.('storage', () => {
  try {
    const raw = localStorage.getItem(STORE);
    if (session && storedRevision !== null && revisionOf(raw) !== storedRevision) conflict(JSON.parse(raw));
  } catch (error) { /* the next save reports storage that cannot be read */ }
});
function showEarlier() {
  // Another version kept different things, and one of its tabs may still be open, so its idea is not carried over.
  let saved = null;
  try { saved = JSON.parse(localStorage.getItem(EARLIER)); } catch (error) { /* blocked storage or no idea in it */ }
  if (!saved?.session) return;
  const texts = saved.session.conversation.filter((turn) => turn.role === 'owner');
  const unused = [saved.failure?.kept, ...(saved.leftOut ?? []), saved.unsent?.answer].filter(Boolean).map((text) => ({text}));
  status(`${$('status').textContent} The app was updated. The idea you had here and its result can no longer be shown or continued, and starting a new idea deletes them. Copy what you need from what you wrote: ${quoted(texts)}${unused.length ? ` Written too, but never used in a result: ${quoted(unused)}` : ''}${saved.failure?.stopped === false ? ` ${END_IT}` : ''}`.trim());
}
function restore() {
  try {
    const raw = localStorage.getItem(STORE);
    const saved = JSON.parse(raw);
    if (!saved?.session) return;
    ({session, previous = null, unsent = null, failure = null, leftOut = [], lastProvisional = false, drafts = []} = saved);
    leftOut = leftOut.map((item) => (typeof item === 'string' ? {text: item} : item));
    storedRevision = revisionOf(raw);
    if (unsent && !failure) failure = {message: 'The page was reloaded before a result arrived.',
      next_action: LOST, retry: true};
    if (failure?.code === 'old_page') failure = {...failure, message: 'The app was updated, so nothing was sent.',
      next_action: failure.retry ? 'Press Retry.' : 'Send your latest input again.'};
    // These end when whoever runs the app connects the agent or restarts the server.
    if (configured && serverCallsLeft !== 0 && ['server_limit', 'disabled'].includes(failure?.code)) {
      failure = {...failure, next_action: 'The app can take requests again. Press Retry.', retry: true};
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
  // Two questions can share their words and differ only in what they decide.
  const asked = question ? JSON.stringify([question.text, question.decision]) : null;
  if (asked !== shownQuestion) {
    $('draft').hidden = !draft;
    $('draft').textContent = draft ? `Your answer was not sent, because the question changed. You had typed: “${draft}”` : '';
    $('answer').value = '';
    shownQuestion = asked;
  }
  $('clarification').hidden = !question;
  if (!question) return;
  $('question').textContent = question.text;
  $('why').textContent = `Why this matters: ${question.decision}`;
}
function showOpenDecisions(questions) {
  settling = new Map();
  $('settle-list').replaceChildren();
  for (const asked of new Set(questions)) {
    const label = document.createElement('label'); label.textContent = asked;
    const box = document.createElement('textarea'); box.rows = 1; box.maxLength = 8000;
    box.value = drafts.find((draft) => draft.asked === asked)?.text ?? '';
    box.addEventListener('input', () => {
      drafts = [...drafts.filter((draft) => draft.asked !== asked), ...(box.value.trim() ? [{asked, text: box.value}] : [])];
      save();
    });
    settling.set(asked, box);
    label.append(box); $('settle-list').append(label);
  }
  $('settle-form').hidden = !settling.size;
  // Text whose decision has no box now is shown, never sent for something else.
  const apart = drafts.filter((draft) => !settling.has(draft.asked));
  $('settle-draft').textContent = apart.length ? `You typed this for an open decision and did not send it. Copy it if you need it: ${quoted(apart)}` : '';
  $('settle-draft').hidden = !apart.length;
}
function ownerMessages() {
  // A short reply such as “Yes” means nothing without the question that was on the page.
  return session.conversation.flatMap((turn, index) => {
    if (turn.role !== 'owner') return [];
    const before = session.conversation[index - 1];
    if (turn.asked) return [{question_shown: {text: turn.asked}, text: turn.text}];
    const asked = before?.role === 'assistant' ? JSON.parse(before.text).question ?? null : null;
    return [{question_shown: asked, text: turn.text}];
  });
}
function setPending(value) {
  pending = value;
  for (const id of ['reply', 'unknown', 'provisional', 'revise', 'retry', 'start', 'settle']) $(id).disabled = value;
  $('start').disabled = value || !configured;
  $('download').disabled = value || !brief;
  showExportHint();
}
function showExportHint() {
  // A disabled Download button says nothing by itself; say what unlocks it.
  let text = '';
  if (session && !pending && !brief && !$('result').hidden) {
    if ($('disposition').textContent.startsWith('Outdated')) text = 'Saving a brief is off until your latest input has a result.';
    else if (failure?.code === 'limit') text = 'No brief can be saved: this result still needs an answer, and this idea has reached its limit.';
    else if (serverCallsLeft === 0 || ideaOver()) text = 'No brief can be saved: this result still needs an answer, and no agent call is left.';
    // Answering can bring another question, so the reliable way to a brief comes first.
    else if (!$('provisional').hidden) text = $('clarification').hidden ? 'To save a brief, press “Show a provisional result”.'
      : 'To save a brief now, press “Show a provisional result”. Answering the question may lead to another question first.';
  }
  $('export-hint').textContent = text;
  $('export-hint').hidden = !text;
}
const ideaOver = () => session.calls_used >= ideaLimit || failure?.code === 'limit';  // Nothing can be sent for it again.
const answeredTo = () => session.conversation.findLastIndex((turn) => turn.role === 'assistant') + 1;
const latestInput = () => {  // What the newest result answers.
  const turns = session.conversation.slice(0, -1);
  return turns.slice(turns.findLastIndex((turn) => turn.role === 'assistant') + 1).map(input);
};
// What the owner typed and, for an open decision, the page's words it answers, which are never the owner's.
const input = ({text, asked}) => (asked ? {asked, text} : {text});
const typedIn = ({answer = null, answers = []}) => [...answers, ...(answer === null ? [] : [{text: answer}])];
const same = (one, other) => one.text === other.text && one.asked === other.asked;
const quoted = (inputs) => inputs.map(({text, asked}) => `“${text}”${asked ? ` (your answer to: ${asked})` : ''}`).join(' ');
const LOST = 'The agent may still be running. Press Retry to send your input again.';
const END_IT = 'An agent process may still be running. Whoever runs this app should end the one named in its log.';
const NO_CALLS = 'No agent call is left. Whoever runs this app must restart it; then reload this page and press Retry.';
function showFailure() {
  const last = session?.conversation[session.conversation.length - 1];
  const waiting = !session?.result && last?.role === 'owner';  // Sent before, and still without a result.
  // A refused entry does not stop what was waiting before it.
  const refusedAfter = ['too_long', 'invalid_input', 'old_page'].includes(failure?.code) && !failure.retry && waiting && !ideaOver();
  const noCalls = serverCallsLeft === 0 && (failure?.retry !== false || refusedAfter);  // Another idea can use up the allowance.
  const goOn = refusedAfter && !noCalls;
  $('retry').hidden = !goOn && (!failure || failure.retry === false || noCalls);
  // Everything sent since the last reply, without the idea itself, which the page always shows.
  const kept = !failure ? [] : [...(waiting ? session.conversation.slice(Math.max(1, answeredTo())).map(input) : []),
    ...(unsent ? typedIn(unsent) : [])];
  const [yours, is, was, them] = kept.length > 1 ? ['Your latest inputs', 'are', 'were', 'them'] : ['Your last input', 'is', 'was', 'it'];
  const lines = [];
  if (kept.length) lines.push(!unsent && ideaOver() ? `${yours} ${was} not used. Copy ${them} if you need ${them}: ${quoted(kept)}`
    : `${yours} ${is} kept and will be used on the next attempt: ${quoted(kept)}`);
  if (leftOut.length) lines.push(`This input was not used.${session.result ? ' This result covers it only if you sent it again in another form.' : ''} Copy it if you need it: ${quoted(leftOut)}`);
  $('submitted').textContent = lines.join(' ');
  $('submitted').hidden = !lines.length;
  if (!failure) return;
  // Only the server knows that the agent has stopped; a failure without its code is the page's own guess.
  const ended = !failure.code || failure.stopped === false ? 'Stopped waiting.' : failure.ran === false ? 'Not sent to the agent.' : 'Stopped, not running.';
  status(`${ended} ${failure.message} ${failure.stopped === false ? `${END_IT} ` : ''}${noCalls ? NO_CALLS : failure.next_action || ''}${goOn ? ' Or press Retry to go on without it.' : ''}`.trim(), 'stopped');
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
    const partial = current && leftOut.length > 0;
    const view = partial && result.developer_view.disposition === 'ready'
      ? {...result.developer_view, disposition: 'provisional'} : result.developer_view;
    $('disposition').textContent = !current ? 'Outdated · awaiting a new result'
      : view.disposition.replaceAll('_', ' ') + (partial ? ' · without all of your input' : '');
    const text = document.createElement('p'); text.textContent = result.owner_view;
    $('owner').append(text);
    section('What you told me', view.confirmed?.map((item) => `${item.statement} (your words: “${item.quote}”)`));
    section('Assumptions, not confirmed by you', view.assumptions);
    const saveable = current && view.disposition !== 'needs_answer';
    // The page's own question comes first, and answers need an agent call.
    const settle = saveable && !result.question && !ideaOver() && serverCallsLeft !== 0;
    showOpenDecisions(settle ? view.open_questions : []);
    if (!settle) section('Open decisions', view.open_questions);
    section('What a solution should satisfy', view.acceptance_criteria);
    if (current) showQuestion(ideaOver() ? null : result.question);  // It stays in the open decisions.
    $('provisional').hidden = !current || serverCallsLeft === 0 || ideaOver()
      || (!result.question && view.disposition !== 'needs_answer');
    if (saveable) {
      // The brief is the current structured reply and the owner's own messages, nothing else.
      brief = {schema: 'chat-brief-2', raw_intent: session.conversation[0].text, owner_messages: ownerMessages(),
        ...(partial ? {not_assessed: {messages: leftOut.map(({text, asked}) => ({...(asked ? {question_shown: {text: asked}} : {}), text})), meaning: 'The owner sent this too, but this result does not take it into account. It counts below only if the owner said it again in owner_messages.'}} : {}),
        owner_view: result.owner_view, developer_view: view};
      $('brief').textContent = JSON.stringify(brief, null, 2);
    } else $('brief').textContent = current ? JSON.stringify(view, null, 2) : 'Outdated result. Export is disabled until the current input is assessed.';
  }
  $('download').disabled = pending || !brief;
  showExportHint();
}
function canSend() {
  if (pending) return false;
  if (ideaOver() && !unsent) {
    // Refused here, the text stays in its box and does not push out input that was refused before.
    status('Nothing was sent: this idea has reached its limit. Start a new idea to continue.', 'stopped');
    return false;
  }
  if (serverCallsLeft === 0 && !unsent) {
    // The server would refuse it, and the last brief would stay locked until a restart.
    status('Nothing was sent: no agent call is left. Whoever runs this app must restart it; then reload this page.', 'stopped');
    return false;
  }
  if (!unsent) return true;
  // Sending something else would silently drop the kept input.
  status(`Your last input has not been used yet. ${serverCallsLeft === 0 ? NO_CALLS : 'Press Retry to send it, or start a new idea.'}`, 'stopped');
  return false;
}
async function send(answer = null, provisional = false, resend = false, answers = []) {
  if (!session || pending || (!resend && !canSend())) return;
  const requestId = crypto.randomUUID();
  currentRequest = requestId;
  const waitingProvisional = lastProvisional;
  lastProvisional = provisional;
  if (session.result) previous = session.result;
  unsent = {answer, provisional, answers};
  failure = null;
  save();
  brief = null;
  $('result').hidden = !previous;
  if (previous) $('disposition').textContent = 'Outdated · updating';
  $('clarification').hidden = true;
  $('settle-form').hidden = true;
  $('retry').hidden = true;
  $('submitted').hidden = true;
  setPending(true);
  status(`Running: the agent is considering the goal, consequences, and simplest useful option. This can take up to ${Math.ceil(requestSeconds / 60)} minutes.`, 'running');
  try {
    const result = await api('/api/chat', {session, request_id: requestId, answer, provisional, answers});
    if (currentRequest !== requestId) return;
    if (result.request_id !== requestId) throw new Error('The response belongs to another request, so it was not used.');
    session = result.session;
    unsent = null;
    failure = result.error;
    if (result.server_calls_left !== undefined) serverCallsLeft = result.server_calls_left;
    const refused = failure?.code === 'too_long' ? typedIn({answer, answers}) : [];
    if (refused.length) lastProvisional = waitingProvisional;  // Retry goes on with what was waiting before.
    dropUnusable(refused);
    if (!failure) {  // The same words sent again are covered now.
      const covered = latestInput();
      leftOut = leftOut.filter((item) => !covered.some((turn) => same(turn, item)));
    }
    setPending(false);
    if (!failure) status('Finished. Check the interpretation and any open decisions.', 'done');
    showFailure();
    showUsage(result.usage);
  } catch (error) {
    if (currentRequest !== requestId) return;
    failure = error.failure || {message: error.message, next_action: LOST, retry: true};
    if (failure.code === 'old_page' && !typedIn({answer, answers}).length) {  // Nothing was typed, so nothing has to be sent again.
      failure = {...failure, next_action: 'Then press Retry.', retry: true}; unsent = null;
    } else if (failure.retry === false) { unsent = null; lastProvisional = waitingProvisional; dropUnusable(typedIn({answer, answers})); }
    setPending(false);
    showFailure();
  }
  save();
  render();
}
function dropUnusable(refused) {
  // `refused` is what the server did not take into the conversation. Past the idea's limit, what was
  // waiting there can never be used either, and holding on to it would lock the last brief.
  const over = failure?.code === 'limit' && !session.result && previous;
  if (!over) { leftOut = [...leftOut, ...refused]; return; }
  leftOut = [...leftOut, ...session.conversation.slice(answeredTo()).map(input), ...refused];
  session = {...session, conversation: session.conversation.slice(0, answeredTo()), result: previous};
}
function retry() {
  if (unsent) return send(unsent.answer, unsent.provisional, true, unsent.answers);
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
    storedRevision = null;  // A new idea replaces whatever idea this browser held.
    try { localStorage.removeItem(EARLIER); } catch (error) { /* blocked storage holds nothing */ }
    session = started; previous = null; unsent = null; failure = null; leftOut = []; drafts = []; setPending(false);
    if (serverCallsLeft === 0) {
      // Keep the idea, so that it can be sent after the restart that the page asks for.
      unsent = {answer: null, provisional: false};
      failure = {code: 'server_limit', message: 'Your idea is kept here.', retry: true, ran: false};
      save(); showFailure(); showUsage(); render();
      return;
    }
    render();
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
$('settle-form').addEventListener('submit', async (event) => {
  event.preventDefault();
  const answers = [...settling].map(([asked, box]) => ({asked, text: box.value.trim()})).filter((item) => item.text);
  if (!answers.length || !canSend()) return;
  drafts = drafts.filter((draft) => !settling.has(draft.asked));  // From here they are kept as sent input.
  await send(null, true, false, answers);  // The owner is settling, so the result asks nothing new first.
});
$('retry').addEventListener('click', () => retry());
$('correction-form').addEventListener('submit', async (event) => {
  event.preventDefault(); const value = $('correction').value.trim();
  if (!value || !canSend()) return;  // Refused text stays in the box.
  $('correction').value = ''; await send(value);
});
$('reset').addEventListener('click', () => {
  if (!confirm('Start a new idea? This clears the current session from the page.')) return;
  currentRequest = null; session = null; previous = null; brief = null; unsent = null; failure = null; leftOut = []; drafts = []; setPending(false);
  save();
  for (const id of ['idea', 'answer', 'correction']) $(id).value = '';
  for (const id of ['original', 'owner', 'brief', 'question', 'why', 'draft', 'usage', 'disposition']) $(id).textContent = '';
  $('draft').hidden = true; shownQuestion = null; showOpenDecisions([]);
  $('retry').hidden = true; $('submitted').hidden = true; status(''); render();
});
$('download').addEventListener('click', () => {
  if (!brief || pending) return;
  const url = URL.createObjectURL(new Blob([JSON.stringify(brief, null, 2)], {type: 'application/json'}));
  const link = document.createElement('a'); link.href = url; link.download = 'engineering-brief.json'; link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  if (drafts.length) status(`The brief was saved without what you typed for open decisions. ${drafts.some((draft) => settling.has(draft.asked)) ? 'Press “Update the plan with these answers” and save it again to include it.' : 'It is still shown on this page.'}`);
});
try { for (const key of OLD_STORES) localStorage.removeItem(key); } catch (error) { /* blocked storage holds nothing */ }
fetch('/api/config').then((r) => { if (!r.ok) throw new Error('Backend unavailable'); return r.json(); }).then((config) => {
  $('agent').textContent = `${config.agent} · ${config.requested_model || 'model selected by the agent'}`;
  $('data-notice').textContent = config.data_notice;
  $('allowance-notice').textContent = config.allowance_notice;
  requestSeconds = config.limits?.request_seconds || 300;
  ideaLimit = config.limits?.idea_assessments || 7;
  configured = config.enabled === true;
  serverCallsLeft = config.server_calls_left ?? null;
  $('start').disabled = pending || !configured;
  if (!configured) status('The coding agent is not connected yet. Configure it before exploring an idea.');
  restore();
  if (session) { showFailure(); showUsage(); render(); } else showEarlier();
}).catch(() => { $('agent').textContent = 'Agent unavailable'; $('start').disabled = true; });
