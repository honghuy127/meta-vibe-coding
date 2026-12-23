const board = document.querySelector("main");
const statusLine = document.querySelector("p");
let previous = "";
let pending = false;
async function refresh() {
  if (pending) return;
  pending = true;
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 3500);
  try {
    const response = await fetch("/totals", {signal: controller.signal, cache: "no-store"});
    if (!response.ok) throw Error();
    const totals = await response.json();
    const key = JSON.stringify(totals);
    if (key !== previous) {
      board.replaceChildren(...totals.map(({house, total}) => {
        const row = document.createElement("div");
        const label = document.createElement("span");
        label.textContent = "#" + house;
        row.append(label, String(total));
        row.setAttribute("aria-label", "Household " + house + ", " + total + " points");
        if (total && total === totals[0].total) row.className = "first";
        return row;
      }));
      previous = key;
    }
    statusLine.hidden = true;
    board.hidden = false;
  } catch {
    board.hidden = true;
    statusLine.textContent = "Totals paused";
    statusLine.hidden = false;
  } finally {
    clearTimeout(timeout);
    pending = false;
  }
}
refresh();
setInterval(refresh, 1000);
document.addEventListener("visibilitychange", refresh);
