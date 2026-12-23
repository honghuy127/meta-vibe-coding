const byId = id => document.getElementById(id);
const dialog = document.querySelector("dialog");
const node = (tag, text, cls) => {
  const element = document.createElement(tag);
  element.textContent = text;
  if (cls) element.className = cls;
  return element;
};
const show = (id, text) => { byId(id).textContent = text; };
const awardName = value => ({hand:"Helping hand", rake:"Rake"}[value] ||
  value + (value === "1" ? " point" : " points"));
const houses = list => list.map(h => "#" + h).join(", ") || "none";
const time = stamp => stamp.slice(11, 19);
const title = e => "Entry " + e.id + " · " + e.actor + " · #" + e.house + " · " + awardName(e.award);

let key = location.hash.slice(1);
if (key) {
  history.replaceState(null, "", "/");
  sessionStorage.setItem("windowKey", key);
} else {
  key = sessionStorage.getItem("windowKey") || "";
}
const desk = key.startsWith("desk.");
const token = desk ? key.slice(5) : key;
let version = -1, house, award, removal, retry;
let connected = false, busy = false, reading = false;

async function api(path, data) {
  const headers = {Authorization:"Bearer " + token};
  const options = {headers, cache:"no-store"};
  if (data) {
    headers["Content-Type"] = "application/json";
    options.method = "POST";
    options.body = JSON.stringify(data);
  }
  const controller = new AbortController();
  options.signal = controller.signal;
  const timer = setTimeout(() => controller.abort(), 5000);
  try {
    const response = await fetch("/" + path, options);
    const result = await response.json();
    if (!response.ok) {
      const error = new Error(result.error);
      error.status = response.status;
      throw error;
    }
    return result;
  } finally {
    clearTimeout(timer);
  }
}

function renderDesk(data) {
  const description = {
    Owner: "See totals and remove mistakes",
    Ann: "Judge · Backup for corrections",
    Ben: "Judge · Give awards",
    Cas: "Judge · Give awards",
    Hall: "Household numbers and totals only"
  };
  for (const [name, url] of Object.entries(data.links)) {
    const link = node("a", "", name === "Hall" ? "hall" : "");
    link.href = url;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    link.append(node("strong", name), node("span", description[name]), node("b", "↗"));
    byId("links").append(link);
  }
  byId("desk").hidden = false;
}

function entryRow(e, canRemove) {
  const row = node("div", "", "entry" + (e.removed_by ? " removed" : ""));
  const body = node("div", "");
  body.append(node("small", "Entry " + e.id + " · " + time(e.stamp) + " · " + e.actor),
    node("strong", "#" + e.house + "   " + awardName(e.award)));
  if (e.removed_by) {
    body.append(node("span", "Removed by " + e.removed_by + " at " + time(e.removed_at) + " (change " + e.removal + ")"));
  } else {
    body.append(node("span", e.effect));
  }
  row.append(body);
  if (canRemove && !e.removed_by) {
    const button = node("button", "Remove", "remove");
    button.setAttribute("aria-label", "Remove entry " + e.id);
    button.onclick = () => preview(e);
    row.append(button);
  }
  return row;
}

function renderRecord(data) {
  if (data.version <= version) return;
  const owner = data.role === "Owner";
  if (version < 0) {
    document.title = data.role + " · Harvest";
    show("role", data.role + (data.role === "Ann" ? " · Backup" : ""));
    byId(owner ? "owner" : "judge").hidden = false;
    byId("work").hidden = false;
  }
  if (owner) {
    byId("standings").replaceChildren(...data.board.map(({house, total}) => {
      const row = node("div", "", total && total === data.board[0].total ? "first" : "");
      row.append(node("span", "#" + house), node("strong", total));
      return row;
    }));
  }
  const count = data.entries.filter(e => !e.removed_by).length;
  show("count", count + " active · Newest first");
  show("waiting", data.waiting.length ? "Waiting for double points · " + houses(data.waiting) : "");
  const list = byId("list");
  const offset = list.scrollTop, height = list.scrollHeight;
  list.replaceChildren(...data.entries.map(e => entryRow(e, owner || data.role === "Ann")));
  if (offset > 0) list.scrollTop = offset + list.scrollHeight - height;
  if (!data.entries.length) list.append(node("p", "No awards yet. New entries will appear here.", "empty"));
  version = data.version;
}

async function refresh() {
  if (reading) return;
  reading = true;
  try {
    const data = await api(desk ? "desk" : "record");
    show("book", data.name);
    if (desk) renderDesk(data); else renderRecord(data);
    connected = true;
    byId("connection").hidden = true;
  } catch (error) {
    connected = false;
    byId("connection").hidden = false;
    show("connection", error.status === 403 ? error.message :
      "Updates paused. Check the Mac and keep a paper list. Shown scores may be old.");
    if (error.status === 403) byId("work").hidden = true;
  } finally {
    reading = false;
    controls();
  }
}

function controls() {
  const locked = busy || !!retry;
  const active = !locked && connected;
  for (const button of document.querySelectorAll(".grid button")) {
    button.disabled = locked;
    const selected = button.dataset.house ? Number(button.dataset.house) === house : button.dataset.award === award;
    button.setAttribute("aria-pressed", String(selected));
  }
  for (const button of document.querySelectorAll(".remove")) button.disabled = !active;
  show("chosen", house ? "#" + house : "");
  byId("send").disabled = !active || !house || !award;
  show("send", house && award ? "Send " + awardName(award) + " to #" + house : "Send award");
  byId("retry").hidden = !retry;
  byId("retry").disabled = busy;
}

function choice(group, value, label) {
  const b = node("button", label);
  const isHouse = group === "houses";
  b.dataset[isHouse ? "house" : "award"] = value;
  b.setAttribute("aria-label", isHouse ? "Household " + value : awardName(value));
  b.onclick = () => {
    if (isHouse) house = Number(value); else award = value;
    show("receipt", "");
    controls();
  };
  byId(group).append(b);
}
for (let n = 1; n <= 30; n++) choice("houses", String(n), n);
for (let n = 1; n <= 5; n++) choice("points", String(n), n);
choice("specials", "rake", "Rake");
choice("specials", "hand", "Helping hand");

async function preview(entry) {
  if (busy || retry) return;
  busy = true;
  controls();
  try {
    const result = await api("preview", {target:entry.id});
    removal = {target:entry.id, version:result.version};
    show("target", title(entry));
    const delta = byId("delta");
    delta.replaceChildren(...result.changes.map(c => node("div", "#" + c.house + "   " + c.before + " → " + c.total)));
    if (!result.changes.length) delta.append(node("div", "No change to current totals"));
    delta.append(node("p", "Waiting for double points afterwards · " + houses(result.waiting)));
    dialog.showModal();
    byId("cancel").focus();
  } catch (error) {
    show("receipt", error.status ? error.message : "Cannot check this removal. Try again.");
  } finally {
    busy = false;
    controls();
  }
}

function ticket() {
  return Array.from(crypto.getRandomValues(new Uint8Array(16)), n => n.toString(16).padStart(2, "0")).join("");
}

async function save(path, data) {
  if (busy) return;
  busy = true;
  controls();
  show("receipt", "Saving…");
  try {
    const result = await api(path, data);
    retry = null;
    if (path === "score") {
      show("receipt", "Saved entry " + result.id + " · #" + data.house + " · " + awardName(data.award));
      house = award = undefined;
    } else {
      show("receipt", "Removed entry " + data.target + ". Totals recalculated.");
    }
  } catch (error) {
    if (error.status && error.status < 500) {
      retry = null;
      show("receipt", error.message);
    } else {
      retry = {path, data};
      show("receipt", "Save unconfirmed. Retry here to avoid counting twice, or check the record before entering again.");
    }
  } finally {
    busy = false;
    controls();
    refresh();
  }
}

byId("send").onclick = () => save("score", {house, award, ticket:ticket()});
byId("retry").onclick = () => save(retry.path, retry.data);
byId("cancel").onclick = () => dialog.close();
byId("confirm").onclick = () => {
  dialog.close();
  save("remove", {...removal, ticket:ticket()});
};
byId("print").onclick = () => window.print();
refresh();
if (!desk && key) {
  setInterval(refresh, 1000);
  document.addEventListener("visibilitychange", refresh);
}
