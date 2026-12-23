'use strict';
const $ = id => document.getElementById(id);
const role = location.pathname.split('/')[1] || 'home';
const judge = role.startsWith('judge');
const hall = role === 'hall';
const admin = role === 'organiser';
const title = judge ? 'Judge ' + role.slice(-1) : hall ? 'Hall screen' : admin ? 'Organiser' : 'Contest screens';
document.title = title + ' · Harvest Night';
document.body.className = hall ? 'hall' : '';
const numbers = Array.from({length:30}, (_,i) => i+1);
const awards = {hand:'Helping hand',rake:'Rake'};
const describe = e => awards[e.kind] || e.points + (e.points === 1 ? ' point' : ' points');
const shapes = {
  wheat:'M4 21L19 6 M8 17Q2 16 3 10Q8 11 8 17 M12 13Q6 12 7 6Q12 7 12 13 M16 9Q10 8 11 2Q16 3 16 9 M8 17Q9 22 15 21Q14 16 8 17 M12 13Q13 18 19 17Q18 12 12 13 M16 9Q17 14 23 13Q22 8 16 9 M16 9Q16 3 22 2Q22 8 16 9',
  organiser:'M9 5H5V22H19V5H15 M9 3H15V7H9Z M8 12L11 15L16 10 M8 18H16',
  judge:'M6 2H18V22H6Z M10 5H14 M11 19H13 M9 12L11 14L15 10',
  hall:'M2 4H22V17H2Z M12 17V21 M7 21H17 M7 13V10 M12 13V7 M17 13V9',
  arrow:'M6 18L18 6 M7 6H18V17',
  paper:'M6 8V2H18V8 M6 17H2V8H22V17H18 M6 14H18V22H6Z M6 11H7',
  rake:'M12 2V15 M3 15H21 M3 15V21 M9 15V21 M15 15V21 M21 15V21',
  hand:'M2 14H5V21H2Z M5 15L10 12H15Q18 14 15 16H11 M15 16L20 13Q23 12 22 15L15 21H5 M12 9L8 5Q7 1 12 3Q17 1 16 5Z'
};
function icon(name) {
  return `<svg aria-hidden="true" viewBox="0 0 24 24"><path d="${shapes[name]}"/></svg>`;
}
function link(path, label, detail, shape) {
  return `<a class="link ${shape}" href="/${path}" target="_blank" rel="noopener">
    <span class="symbol">${icon(shape)}</span><span><b>${label}</b><small>${detail}</small></span>
    ${icon('arrow')}</a>`;
}
function setup() {
  if (hall) {
    $('app').className = 'board';
    return;
  }
  $('top').hidden = false;
  $('mark').innerHTML = icon('wheat');
  $('app').className = 'wrap ' + (judge ? 'phone' : '');
  if (role === 'home') {
    $('app').innerHTML = `
    <section class="banner">
      <div><p class="eyebrow">Offline trial &nbsp; / &nbsp; 30 households</p>
      <h1>Harvest contest</h1>
      <p id="guide">Open the organiser screen to begin.</p></div>
      <img src="/harvest.svg" alt="">
    </section>
    <div class="sectionHead"><h2>Contest screens</h2><span>Each opens in a new tab or window</span></div>
    <div class="links">
      <div>
      ${link('organiser','Organiser','Start, correct and finish scoring','organiser')}
      ${link('hall','Hall screen','Show the live totals on the projector','hall')}
      </div><div>
      ${[1,2,3].map(i=>link('judge'+i,'Judge '+i,'Give points and awards','judge')).join('')}
      </div>
    </div>
    <a class="print" target="_blank" rel="noopener" href="/paper.html">${icon('paper')} Print a backup scoring sheet ${icon('arrow')}</a>`;
  } else if (judge) {
    $('app').innerHTML = `<h1>${title}</h1>
      <section class="panel">
        <h2>Choose a household</h2>
        <div class="houses">${numbers.map(n=>`<button type="button" aria-pressed="false" data-house="${n}">${n}</button>`).join('')}</div>
        <h2 id="forHouse">Give an award</h2>
        <div class="points">${numbers.slice(0,5).map(n=>`<button disabled data-kind="score" data-points="${n}" aria-label="${describe({points:n})}">${n}</button>`).join('')}</div>
        <div class="special">${['rake','hand'].map(k=>`<button disabled class="${k}" data-kind="${k}">${icon(k)} ${awards[k]}</button>`).join('')}</div>
        <div class="message" id="message" role="status"></div>
        <button id="retry" hidden>Check or retry this entry</button>
      </section>
      <div class="sectionHead"><h2>My entries</h2><span>Latest first</span></div><div id="list"></div>`;
    document.querySelectorAll('[data-house]').forEach(b=>b.onclick=()=>{
      selected = Number(b.dataset.house);
      $('message').textContent = '';
      controls();
    });
    document.querySelectorAll('[data-kind]').forEach(b=>b.onclick=()=>{
      const data = {action:'give', contest:state.contest, receipt:receipt(), house:selected, kind:b.dataset.kind};
      if (b.dataset.points) data.points = Number(b.dataset.points);
      send(data);
    });
    $('retry').onclick = ()=>send(pending);
  } else if (admin) {
    $('app').innerHTML = `<div class="sectionHead"><h1>Organiser</h1><button class="primary" id="toggle" disabled>Start contest</button></div>
      <p id="note"></p><div class="message" id="message" role="status"></div>
      <div class="organise">
        <section><div class="sectionHead"><h2>Entry book</h2><span>Latest first</span></div><div id="list"></div></section>
        <aside><div class="sectionHead"><h2>Totals</h2></div><div id="totals" class="panel"></div>
        <h2>Saved contests</h2><div id="saved"></div></aside>
      </div>`;
    $('toggle').onclick = ()=>{
      const data = {action:state.open ? 'finish':'start', contest:state.contest};
      if (!state.open || confirm('Finish and lock this contest? Check all entries first. No further changes will be possible.')) send(data);
    };
  }
}
function receipt() {
  const bytes = crypto.getRandomValues(new Uint8Array(16));
  bytes[6] = (bytes[6] & 15) | 64;
  bytes[8] = (bytes[8] & 63) | 128;
  return [...bytes].map((b,i)=>([4,6,8,10].includes(i)?'-':'') + b.toString(16).padStart(2,'0')).join('');
}
let state, selected, pending, busy=false, connected=false, revision=0;
function controls() {
  const blocked = !connected || busy || !!pending;
  if (judge) {
    document.querySelectorAll('[data-house]').forEach(b=>{
      b.disabled = blocked || !state?.open;
      b.setAttribute('aria-pressed', String(Number(b.dataset.house) === selected));
    });
    document.querySelectorAll('[data-kind]').forEach(b=>b.disabled=blocked || !state?.open || !selected);
    $('forHouse').textContent = selected ? 'Give to household '+selected : 'Give an award';
    $('retry').hidden = !pending || busy;
    if (state && !state.open && !pending && !busy) $('forHouse').textContent = state.contest ? 'Scoring has finished' : 'Waiting for the organiser';
  }
  if (admin) {
    $('toggle').disabled = blocked || !state;
    document.querySelectorAll('[data-remove]').forEach(b=>b.disabled=blocked);
  }
}
function render(s) {
  if (hall) {
    $('app').innerHTML = s.rows.map(r=>`<div class="pair" aria-label="Household ${r.house}, ${r.total} points"><span>${r.house}</span><b>${r.total}</b></div>`).join('');
    return;
  }
  $('status').textContent = s.open ? 'Scoring open' : s.contest ? 'Scoring closed' : 'Ready to start';
  $('status').className = s.open ? 'live':'';
  if (role === 'home') {
    $('guide').textContent = s.open ? 'Scoring is open. Choose a screen below.' : s.contest ? 'Results saved. The organiser can start a new contest.' : 'Open the organiser screen to begin.';
    return;
  }
  if (admin) {
    $('toggle').textContent = s.open ? 'Finish contest' : s.contest ? 'Start new contest' : 'Start contest';
    $('note').textContent = s.open ? 'Contest '+s.contest+' · Removing an entry recalculates all later awards.' :
       s.contest ? 'Contest '+s.contest+' is locked. Starting a fresh contest keeps these results on this Mac.' : 'Start to let all three judges enter awards.';
    $('totals').innerHTML = s.rows.map(r=>`<div><span>#${r.house}</span><b>${r.total}</b></div>`).join('');
    $('saved').innerHTML = s.saved.map(c=>`<a class="download" href="/saved/${c.id}" download>Contest ${c.id} · ${c.finished.slice(0,10)}<small>Download results and entries (CSV)</small></a>`).join('') || 'Finished contests will appear here.';
  }
  $('list').innerHTML = s.entries.map(e=>`
    <div class="entry ${e.removed?'removed':''}">
      <div><small>Entry ${e.id} · ${admin?'Judge '+e.judge.slice(-1)+' · ':''}${e.sent.slice(11,19)}</small>
        <b>Household ${e.house} · ${describe(e)}</b>
        ${admin || e.removed ? '<small>'+(e.removed?'Removed':e.effect)+'</small>':''}
      </div>
      ${admin && !e.removed && s.open ? '<button data-remove="'+e.id+'">Remove</button>':''}
    </div>`).join('') || '<div class="empty">No entries yet</div>';
  if (admin) document.querySelectorAll('[data-remove]').forEach(b=>b.onclick=()=>{
    const e = s.entries.find(e=>e.id===Number(b.dataset.remove));
    if (confirm(`Remove entry ${e.id} from Judge ${e.judge.slice(-1)}?\nHousehold ${e.house} · ${describe(e)}\nAll later awards will be worked out again. This cannot be undone.`))
      send({action:'remove',contest:s.contest,entry:e.id});
  });
}
function connection(ok) {
  connected = ok;
  $('warning').hidden = ok;
  if (hall) $('app').hidden = !ok;
  controls();
}
async function request(options={}) {
  const controller = new AbortController();
  const timer = setTimeout(()=>controller.abort(), 4500);
  try {
    const response = await fetch('/api/'+role, {...options, signal:controller.signal, cache:'no-store'});
    const data = await response.json();
    if (!response.ok && response.status !== 400) throw new Error('Connection failed');
    return data;
  } finally { clearTimeout(timer); }
}
async function refresh() {
  if (busy) return;
  const id = ++revision;
  try {
    const s = await request();
    if (revision !== id) return;
    if (s.error) throw new Error(s.error);
    if (JSON.stringify(s) !== JSON.stringify(state)) {
      if (judge && state && state.contest !== s.contest && !pending) {
        selected = null;
        $('message').textContent = '';
      }
      render(s);
      state = s;
    }
    connection(true);
  } catch (error) {
    if (revision === id) connection(false);
  }
}
async function send(data) {
  if (busy) return;
  busy = true;
  ++revision;
  controls();
  $('message').textContent = 'Saving…';
  try {
    const answer = await request({method:'POST', headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
    pending = null;
    if (answer.error) {
      $('message').textContent = answer.error;
    } else if (judge) {
      selected = null;
      $('message').textContent = `Saved · Household ${data.house} · ${describe(data)}`;
    } else {
      $('message').textContent = {start:'Scoring is open.',finish:'Results saved on this Mac.',remove:'Entry removed. Totals recalculated.'}[data.action];
    }
  } catch (error) {
    connection(false);
    if (judge) pending = data;
    $('message').textContent = judge ? 'Unconfirmed · Household '+data.house+' · '+describe(data)+'. Check or retry before closing.' : 'Could not confirm. Check the entry book before trying again.';
  } finally {
    busy = false;
    await refresh();
    controls();
  }
}
setup();
(async function poll() {
  await refresh();
  setTimeout(poll, role === 'home' ? 1500 : 650);
})();
