"use strict";
/* Demo Đề tài 6 — robot phục vụ nhà hàng. Giao diện thuần HTML/JS, dữ liệu lấy từ web/server.py */

const ROBOT_COLORS = ["#1c7ed6", "#e8590c", "#2f9e44", "#ae3ec9"];
const PLACES = {
  cua: ["door", "Cửa"], bep: ["kitchen", "Bếp"], "quay-bar": ["bar", "Quầy bar"],
  "khu-rua": ["sink", "Khu rửa"], "tram-sac": ["charger", "Trạm sạc"],
};
const GROUPS = {
  serve: ["Phục vụ khách", "#e8590c"], clean: ["Dọn bàn", "#c2255c"], move: ["Di chuyển & pin", "#1c7ed6"],
};
const ACTIONS = [
  ["di", "corridor", "move", "Đi", "Sang chỗ kề bên nếu còn pin.", "pin giảm 1 mức"],
  ["don-khach", "guest", "serve", "Đón khách", "Ở cửa, khách đang chờ, robot rảnh tay.", "robot dẫn khách"],
  ["xep-ban", "table", "serve", "Xếp bàn", "Đang dẫn khách, bàn trống và sạch.", "khách ngồi vào bàn"],
  ["nhan-order", "guest", "serve", "Nhận order", "Ở bàn có khách, món chưa gọi.", "món đã gọi"],
  ["lay-mon", "kitchen", "serve", "Lấy món", "Ở bếp/bar, món đã gọi, khay còn ngăn trống.", "món lên khay"],
  ["phuc-vu", "dish", "serve", "Phục vụ", "Ở bàn của khách, món đang trên khay.", "món đã phục vụ, ngăn trống"],
  ["don-bat", "dirty", "clean", "Dọn bát", "Bàn còn bát bẩn, khay còn ngăn trống.", "bát bẩn lên khay"],
  ["tra-bat", "sink", "clean", "Trả bát", "Ở khu rửa, khay có bát bẩn.", "ngăn khay trống lại"],
  ["lau-ban", "table", "clean", "Lau bàn", "Bàn đã dọn bát.", "bàn sạch, đón khách mới"],
  ["sac-pin", "charger", "move", "Sạc pin", "Ở trạm sạc.", "pin đầy"],
];
const ACT = Object.fromEntries(ACTIONS.map(a => [a[0], { icon: a[1], group: a[2], label: a[3] }]));

const $ = s => document.querySelector(s);
const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const icon = (name, size = 20, title = "") => `<img src="${name.startsWith("data:") ? name : "/icons/" + name + ".svg"}" width="${size}" height="${size}" alt="" title="${esc(title)}">`;
const lvl = s => parseInt(s.slice(1), 10);
const fmt = n => n == null ? "—" : Number(n).toLocaleString("vi-VN");

let INFO = null;
const cache = {};
let robotSvg = "";
const robotIcon = c => "data:image/svg+xml;base64," + btoa(robotSvg.replaceAll("#1c7ed6", c));

async function api(url, body) {
  const r = await fetch(url, body ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : {});
  if (!r.ok) throw new Error((await r.json().catch(() => ({}))).detail || r.statusText);
  return r.json();
}
async function problem(name) { return cache[name] ??= await api("/api/problem/" + name); }
function toast(msg) { const t = $("#toast"); t.textContent = msg; t.classList.add("on"); setTimeout(() => t.classList.remove("on"), 3500); }

/* ------------------------------------------------------------------ mô tả hành động */
const cellName = s => { const m = /^o-(\d+)-(\d+)$/.exec(s); return m ? `ô (${m[1]},${m[2]})` : s; };
function describe(a) {
  const [n, ...p] = a.split(" ").map(cellName);
  switch (n) {
    case "di": return `${p[0]} đi ${p[1]} → ${p[2]} (pin ${lvl(p[3])} → ${lvl(p[4])})`;
    case "don-khach": return `${p[0]} đón ${p[1]} ở cửa`;
    case "xep-ban": return `${p[0]} xếp ${p[1]} vào ${p[2]}`;
    case "nhan-order": return `${p[0]} nhận order ${p[1]} của ${p[2]}`;
    case "lay-mon": return `${p[0]} lấy ${p[1]} lên ${p[2]} ở ${p[3]}`;
    case "phuc-vu": return `${p[0]} phục vụ ${p[1]} cho ${p[3]} tại ${p[4]}`;
    case "don-bat": return `${p[0]} dọn bát ở ${p[1]} lên ${p[2]}`;
    case "tra-bat": return `${p[0]} trả bát từ ${p[1]} ở khu rửa`;
    case "lau-ban": return `${p[0]} lau ${p[1]}`;
    case "sac-pin": return `${p[0]} sạc pin (${lvl(p[2])} → ${lvl(p[3])})`;
  }
  return a;
}
function actPlace(a) {
  const [n, ...p] = a.split(" ");
  const i = { di: 2, "don-khach": 2, "xep-ban": 3, "nhan-order": 4, "lay-mon": 3, "phuc-vu": 5, "don-bat": 3, "tra-bat": 2, "lau-ban": 2, "sac-pin": 1 }[n];
  return i == null ? null : p[i];
}
function actTable(a) {
  const [n, ...p] = a.split(" ");
  const i = { "xep-ban": 2, "nhan-order": 3, "phuc-vu": 4, "don-bat": 1, "lau-ban": 1 }[n];
  return i == null ? null : p[i];
}

/* ------------------------------------------------------------------ đọc trạng thái */
function readState(P, facts) {
  const S = { at: {}, pin: {}, lead: {}, seated: {}, waiting: [], tray: {}, dirtyTray: new Set(), dish: {}, table: {} };
  for (const f of facts) {
    const [n, a, b] = f.split(" ");
    if (n === "o") S.at[a] = b;
    else if (n === "pin") S.pin[a] = lvl(b);
    else if (n === "dang-dan") S.lead[a] = b;
    else if (n === "khach-ngoi") S.seated[b] = a;
    else if (n === "khach-cho") S.waiting.push(a);
    else if (n === "mon-tren") { S.tray[b] = a; S.dish[a] = "tray"; }
    else if (n === "bat-ban-tren") S.dirtyTray.add(a);
  }
  const has = new Set(facts);
  for (const m of Object.keys(P.dish_owner)) {
    if (has.has("da-phuc-vu " + m)) S.dish[m] = "served";
    else if (S.dish[m] !== "tray") S.dish[m] = has.has("da-goi " + m) ? "ordered" : "new";
  }
  for (const b of Object.keys(P.tables)) {
    S.table[b] = has.has("co-bat-ban " + b) ? "dirty" : has.has("da-don " + b) ? "wipe" : S.seated[b] ? "guest" : has.has("ban-sach " + b) ? "free" : "?";
  }
  S.has = has;
  return S;
}

/* ------------------------------------------------------------------ bản đồ lưới (mỗi ô một vật) */
// Vẽ đúng bản đồ ký tự mà bộ sinh ghi trong file problem: ô (hàng, cột) của PDDL = ô (hàng, cột) trên màn hình.
// # tường · . sàn · D cửa · T bàn · K bếp · B quầy bar · S khu rửa · C trạm sạc
const TS = 68;                                    // cạnh một ô (px)
const RING = { free: "#40c057", guest: "#fab005", dirty: "#fa5252", wipe: "#fd7e14", "?": "#adb5bd" };
const TILE = { D: ["door", "Cửa"], K: ["kitchen", "Bếp"], B: ["bar", "Quầy bar"], S: ["sink", "Khu rửa"], C: ["charger", "Trạm sạc"] };
const rc = name => { const m = /^o-(\d+)-(\d+)$/.exec(name); return m ? [+m[1], +m[2]] : null; };
const img = (name, x, y, s, extra = "") => `<image href="${name.startsWith("data:") ? name : "/icons/" + name + ".svg"}" x="${x - s / 2}" y="${y - s / 2}" width="${s}" height="${s}" ${extra}/>`;

function staticGrid(P, W, H, OX) {
  const g = P.grid;
  let s = `<svg class="floor" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  <defs>
    <pattern id="wood" width="${TS}" height="${TS / 3}" patternUnits="userSpaceOnUse">
      <rect width="${TS}" height="${TS / 3}" fill="#f3e3c8"/><path d="M0 ${TS / 3 - .5}H${TS}M${TS * .6} 0V${TS / 3}" stroke="#e3cba3"/></pattern>
    <pattern id="brick" width="24" height="12" patternUnits="userSpaceOnUse">
      <rect width="24" height="12" fill="#5d4a3c"/><path d="M0 11.5H24M12 0V6M0 6H24M0 6V12M24 6V12" stroke="#4a3b30" stroke-width="1"/></pattern>
    <pattern id="tile" width="17" height="17" patternUnits="userSpaceOnUse">
      <rect width="17" height="17" fill="#eef1f4"/><rect width="8.5" height="8.5" fill="#e1e6ec"/><rect x="8.5" y="8.5" width="8.5" height="8.5" fill="#e1e6ec"/></pattern>
  </defs>`;
  g.forEach((line, r) => [...line].forEach((ch, c) => {
    const x = OX + c * TS, y = r * TS, cx = x + TS / 2, cy = y + TS / 2;
    if (ch === "#") { s += `<rect x="${x}" y="${y}" width="${TS}" height="${TS}" fill="url(#brick)"/>`; return; }
    s += `<rect x="${x}" y="${y}" width="${TS}" height="${TS}" fill="url(#wood)"/>`;
    if (ch === ".") s += `<rect x="${x + .5}" y="${y + .5}" width="${TS - 1}" height="${TS - 1}" fill="none" stroke="#e0c9a2"/>`;
    else if (ch === "T") s += `<rect x="${x + .5}" y="${y + .5}" width="${TS - 1}" height="${TS - 1}" fill="none" stroke="#e0c9a2"/>`;
    else if (TILE[ch]) {
      const bg = { D: "#c8a27a", K: "url(#tile)", B: "#7b4a2e", S: "#d0ebff", C: "#fff3bf" }[ch];
      s += `<rect x="${x + 3}" y="${y + 3}" width="${TS - 6}" height="${TS - 6}" rx="10" fill="${bg}" stroke="#4a3b30" stroke-width="2"/>`;
      if (ch === "C") s += `<rect x="${x + 8}" y="${y + 8}" width="${TS - 16}" height="${TS - 16}" rx="6" fill="none" stroke="#fab005" stroke-width="3" stroke-dasharray="6 4"/>`;
      s += img(TILE[ch][0], cx, cy - 6, 36) + `<text x="${cx}" y="${y + TS - 8}" class="tile-lbl${ch === "B" || ch === "D" ? " light" : ""}">${TILE[ch][1]}</text>`;
    }
  }));
  // nhãn toạ độ cột / hàng như bàn cờ
  g[0].split("").forEach((_, c) => s += `<text x="${OX + c * TS + TS / 2}" y="${H - 6}" class="coord">${c}</text>`);
  g.forEach((_, r) => s += `<text x="${OX + g[0].length * TS + 10}" y="${r * TS + TS / 2 + 4}" class="coord">${r}</text>`);
  return s + `<g class="hl-layer"></g><g class="dyn"></g></svg>`;
}

function buildBoard(container, P) {
  const OX = TS;                                   // một cột trống bên trái cho khách xếp hàng ngoài cửa
  const W = OX + P.grid[0].length * TS + 26, H = P.grid.length * TS + 20;
  const root = el("div", "board"); root.style.width = W + "px"; root.style.height = H + "px";
  root.innerHTML = staticGrid(P, W, H, OX);
  const robots = {};
  P.robots.forEach((r, i) => {
    const col = ROBOT_COLORS[i % ROBOT_COLORS.length];
    const d = el("div", "robot", `<div class="body">${icon(robotIcon(col), 34)}</div><span class="name">${esc(r.replace("robot", "R"))}</span>`);
    d.style.setProperty("--rc", col);
    root.appendChild(d); robots[r] = d;
  });
  container.innerHTML = ""; container.appendChild(root);
  const B = { root, robots, P, W, H, OX, container, dyn: root.querySelector("g.dyn"), hl: root.querySelector("g.hl-layer") };
  fitBoard(B); BOARDS.push(B);
  return B;
}

const BOARDS = [];
function fitBoard(B) {                      // co giãn bản đồ cho vừa khung, không phải cuộn ngang
  const avail = B.container.clientWidth - 4;
  const s = avail > 0 ? Math.min(1.3, avail / B.W) : 1;
  B.root.style.transform = `scale(${s})`;
  B.root.style.marginLeft = Math.max(0, (avail - B.W * s) / 2) + "px";
  B.container.style.height = (B.H * s + 8) + "px";
}
window.addEventListener("resize", () => BOARDS.forEach(b => b.root.isConnected && fitBoard(b)));

function renderBoard(B, facts, action, history) {
  const { P, OX } = B, S = readState(P, facts);
  const at = (r, c) => [OX + c * TS, r * TS];
  const findCh = ch => { for (let r = 0; r < P.grid.length; r++) { const c = P.grid[r].indexOf(ch); if (c >= 0) return [r, c]; } return null; };
  const hlCell = action ? rc(actPlace(action) || "") : null;
  const fromCell = action && action.startsWith("di ") ? rc(action.split(" ")[2]) : null;
  const hlTable = action ? actTable(action) : null;

  let h = "";
  if (fromCell) { const [x, y] = at(...fromCell); h += `<rect class="from" x="${x + 3}" y="${y + 3}" width="${TS - 6}" height="${TS - 6}" rx="8"/>`; }
  if (hlCell) { const [x, y] = at(...hlCell); h += `<rect class="hl" x="${x + 2}" y="${y + 2}" width="${TS - 4}" height="${TS - 4}" rx="8"/>`; }
  if (hlTable && P.table_cells[hlTable]) { const [x, y] = at(...P.table_cells[hlTable]); h += `<rect class="hl" x="${x + 2}" y="${y + 2}" width="${TS - 4}" height="${TS - 4}" rx="8"/>`; }
  B.hl.innerHTML = h;

  let d = "";
  // bàn: mặt bàn tròn nhìn từ trên, viền màu theo trạng thái
  for (const [b, [r, c]] of Object.entries(P.table_cells)) {
    const [x, y] = at(r, c), cx = x + TS / 2, cy = y + TS / 2, st = S.table[b], k = S.seated[b];
    for (const [dx, dy] of [[0, -24], [0, 24], [-24, 0], [24, 0]]) d += `<rect x="${cx + dx - 7}" y="${cy + dy - 7}" width="14" height="14" rx="4" fill="#8d6e63"/>`;
    d += `<circle cx="${cx}" cy="${cy}" r="21" fill="#fff" stroke="${RING[st]}" stroke-width="5"/><circle cx="${cx}" cy="${cy}" r="16" fill="#e8c39e"/>`;
    if (st === "guest") {
      d += img("guest", cx, cy - 25, 22);
      const ms = Object.keys(P.dish_owner).filter(m => P.dish_owner[m] === k);
      const done = ms.filter(m => S.dish[m] === "served").length;
      for (let i = 0; i < Math.min(done, 4); i++) d += img("dish", cx - 7 + (i % 2) * 14, cy - 5 + Math.floor(i / 2) * 11, 15);
      d += `<text x="${x + TS - 4}" y="${y + 12}" class="tlabel right">${done}/${ms.length}</text>`;
    } else if (st === "dirty") d += img("dirty", cx, cy, 26);
    else if (st === "wipe") d += `<text x="${cx}" y="${cy + 7}" class="spark">✦</text>`;
    d += `<text x="${x + 5}" y="${y + 12}" class="tname">${b.replace("ban", "B")}</text>`;
  }
  // khách xếp hàng ngoài cửa
  const door = findCh("D");
  if (door) S.waiting.sort().forEach((k, i) => {
    const cx = TS / 2, cy = door[0] * TS + TS / 2 + (i - (S.waiting.length - 1) / 2) * 30;
    d += `<circle cx="${cx}" cy="${cy}" r="14" fill="#fff3bf" stroke="#fab005" stroke-width="2"/>` + img("guest", cx, cy, 22);
  });
  // món đã gọi đang chờ lấy ở bếp / quầy bar
  const badge = (ch, n, ic) => {
    const p = findCh(ch); if (!p || !n) return;
    const [x, y] = at(...p);
    d += `<circle cx="${x + TS - 12}" cy="${y + 12}" r="11" fill="#e8590c" class="pulse"/><text x="${x + TS - 12}" y="${y + 16}" class="badge">${n}</text>`;
  };
  const waitAt = src => Object.keys(S.dish).filter(m => S.dish[m] === "ordered" && P.dish_place[m] === src).length;
  badge("K", waitAt("bep")); badge("B", waitAt("quay-bar"));
  badge("S", history.filter(a => a.startsWith("tra-bat")).length);
  if (action && action.startsWith("sac-pin")) { const p = findCh("C"); if (p) { const [x, y] = at(...p); d += `<rect x="${x}" y="${y}" width="${TS}" height="${TS}" rx="10" class="glow"/>`; } }
  B.dyn.innerHTML = d;

  // robot: trượt tới ô hiện tại
  const byCell = {};
  for (const r of P.robots) (byCell[S.at[r]] ??= []).push(r);
  const actor = action ? action.split(" ")[1] : null;
  for (const r of P.robots) {
    const p = rc(S.at[r]); if (!p) continue;
    const n = byCell[S.at[r]].length, k = byCell[S.at[r]].indexOf(r);
    const [x, y] = at(...p);
    const div = B.robots[r];
    div.style.transform = `translate(${x + TS / 2 - 26 + (k - (n - 1) / 2) * 22}px,${y + TS / 2 - 30}px)`;
    div.querySelector(".lead")?.remove(); div.querySelector(".bubble")?.remove();
    if (S.lead[r]) div.insertAdjacentHTML("beforeend", `<div class="lead" title="đang dẫn ${S.lead[r]}">${icon("guest", 18)}</div>`);
    if (r === actor && !action.startsWith("di ")) div.insertAdjacentHTML("beforeend", `<div class="bubble">${ACT[action.split(" ")[0]].label}</div>`);
  }
  return S;
}

/* ------------------------------------------------------------------ MÔ PHỎNG */
const SIM = { P: null, B: null, res: null, states: null, plan: [], cur: 0, timer: null };

async function simLoadProblem() {
  stopPlay();
  const P = SIM.P = await problem($("#sim-prob").value);
  SIM.B = buildBoard($("#board"), P);
  SIM.res = null; SIM.plan = []; SIM.states = [P.init]; SIM.cur = 0;
  const c = P.counts;
  $("#pinfo").innerHTML = [["robot", c.robot, "robot"], ["guest", c.khach, "khách"], ["table", c.ban, "bàn"], ["dish", c.mon, "món"],
    ["empty", c.ngan, "ngăn khay"], ["charger", P.battery_full, "mức pin"]]
    .map(([ic, v, k]) => `<span class="ichip">${icon(ic, 22)}<b>${v ?? 0}</b> ${k}</span>`).join("");
  $("#sim-stats").innerHTML = "";
  $("#plan-list").innerHTML = `<li class="muted">Bấm <b>Chạy planner</b> để tìm kế hoạch.</li>`;
  $("#dl-plan").disabled = true;
  simShow(0);
}

async function simRun() {
  const btn = $("#sim-run");
  btn.disabled = true; btn.innerHTML = `<span class="spin"></span>Đang tìm kế hoạch…`;
  stopPlay();
  try {
    const r = await api("/api/solve", { problem: $("#sim-prob").value, config: $("#sim-cfg").value, timeout: +$("#sim-to").value });
    SIM.res = r;
    const ok = r.status === "solved";
    $("#sim-stats").innerHTML = `
      <span class="st status-${r.status}">${ok ? (r.valid ? "✔ hợp lệ" : "✘ sai") : r.status}</span>
      <span class="st"><b>${r.plan_length ?? "—"}</b> bước</span>
      <span class="st"><b>${fmt(r.expanded)}</b> nút</span>
      <span class="st"><b>${r.total_time ?? "—"}</b> s</span>`;
    if (!ok) { toast("Không tìm được kế hoạch trong giới hạn. Thử GBFS + h_FF hoặc tăng thời gian."); btn.disabled = false; btn.innerHTML = "▶ Chạy planner"; return; }
    SIM.plan = r.plan; SIM.states = r.states;
    $("#plan-list").innerHTML = SIM.plan.map((a, i) => `<li data-i="${i + 1}"><span class="n">${i + 1}</span>${icon(ACT[a.split(" ")[0]]?.icon ?? "corridor", 20)}<span>${esc(describe(a))}</span></li>`).join("");
    $("#dl-plan").disabled = false;
    simShow(0);
  } catch (e) { toast("Lỗi: " + e.message); }
  btn.disabled = false; btn.innerHTML = "▶ Chạy planner";
}

function simShow(i) {
  const n = SIM.plan.length;
  SIM.cur = i = Math.max(0, Math.min(n, i));
  const action = i ? SIM.plan[i - 1] : null;
  const facts = SIM.states[i];
  const S = renderBoard(SIM.B, facts, action, SIM.plan.slice(0, i));
  $("#cap-step").textContent = `Bước ${i}/${n}`;
  $("#cap-text").innerHTML = action ? `${icon(ACT[action.split(" ")[0]].icon, 22)} ${esc(describe(action))}` : "Trạng thái ban đầu";
  const sl = $("#b-slider"); sl.max = n; sl.value = i;
  for (const li of document.querySelectorAll("#plan-list li[data-i]")) {
    const k = +li.dataset.i;
    li.classList.toggle("done", k < i); li.classList.toggle("cur", k === i);
  }
  const curLi = document.querySelector("#plan-list li.cur");
  if (curLi) curLi.scrollIntoView({ block: "nearest" });
  renderPanels(S);
}

function renderPanels(S) {
  const P = SIM.P;
  $("#robots").innerHTML = P.robots.map((r, i) => {
    const col = ROBOT_COLORS[i % ROBOT_COLORS.length];
    const pin = S.pin[r] ?? 0, pct = 100 * pin / P.battery_full;
    const pc = pct > 40 ? "#37b24d" : pct > 15 ? "#f59f00" : "#e03131";
    const slots = P.slots[r].map(n => S.tray[n] ? `<span class="slot" title="${S.tray[n]}">${icon("dish", 20)}${esc(S.tray[n].replace("mon-", ""))}</span>`
      : S.dirtyTray.has(n) ? `<span class="slot">${icon("dirty", 20)}bát bẩn</span>` : `<span class="slot">${icon("empty", 20)}trống</span>`).join("");
    return `<div class="rcard"><div class="h">${icon(robotIcon(col), 28)}<span style="color:${col}">${r}</span>
      <span class="muted">ở <b>${cellName(S.at[r])}</b>${S.lead[r] ? ` · đang dẫn <b>${S.lead[r]}</b>` : ""}</span></div>
      <div style="font-size:12px">${icon("charger", 14)} pin ${pin}/${P.battery_full}</div>
      <div class="pbar"><div style="width:${pct}%;background:${pc}"></div></div>Khay: ${slots}</div>`;
  }).join("");
  const goals = P.goal.map(g => [g, S.has.has(g)]);
  const done = goals.filter(g => g[1]).length;
  $("#goal-count").textContent = `${done}/${goals.length}`;
  $("#goal-bar").style.width = (100 * done / goals.length) + "%";
  const gname = { "da-phuc-vu": "đã phục vụ", "ban-sach": "bàn sạch", "ngan-trong": "ngăn trống" };
  $("#goals").innerHTML = goals.map(([g, ok]) => { const [n, a] = g.split(" "); return `<div class="goal"><span class="${ok ? "ok" : "no"}">${ok ? "✔" : "○"}</span>${esc(a)} — ${gname[n] ?? n}</div>`; }).join("");
  const lab = { new: "⬜ chưa gọi", ordered: "👨‍🍳 đã gọi, chờ lấy", tray: "🍲 đang trên khay", served: "✅ đã phục vụ" };
  $("#orders").innerHTML = `<tr><th>Món</th><th>Khách</th><th>Lấy ở</th><th>Trạng thái</th></tr>` +
    Object.keys(P.dish_owner).sort().map(m => `<tr><td>${esc(m)}</td><td>${P.dish_owner[m]}</td><td>${P.dish_place[m] === "quay-bar" ? "Quầy bar" : "Bếp"}</td><td>${lab[S.dish[m]]}</td></tr>`).join("");
}

function startPlay() {
  if (!SIM.plan.length) return;
  if (SIM.cur >= SIM.plan.length) simShow(0);
  const ms = +$("#b-speed").value;
  document.documentElement.style.setProperty("--move", Math.min(0.6, ms / 1600) + "s");
  $("#b-play").textContent = "❚❚";
  SIM.timer = setInterval(() => { if (SIM.cur >= SIM.plan.length) stopPlay(); else simShow(SIM.cur + 1); }, ms);
}
function stopPlay() { clearInterval(SIM.timer); SIM.timer = null; $("#b-play").textContent = "▶"; }
const togglePlay = () => SIM.timer ? stopPlay() : startPlay();

/* ------------------------------------------------------------------ khởi động */
async function init() {
  robotSvg = await (await fetch("/icons/robot.svg")).text();
  INFO = await api("/api/info");
  $("#sim-prob").innerHTML = INFO.problems.map(p => `<option>${p.name}</option>`).join("");
  $("#sim-prob").value = "p03";
  $("#sim-cfg").innerHTML = INFO.configs.filter(c => c.available)
    .map(c => `<option value="${c.id}">${esc(c.label)} — ${esc(c.note)}</option>`).join("");

  $("#sim-prob").onchange = simLoadProblem;
  $("#sim-run").onclick = simRun;
  $("#sim-to").oninput = e => $("#sim-to-v").textContent = e.target.value;
  $("#b-first").onclick = () => { stopPlay(); simShow(0); };
  $("#b-prev").onclick = () => { stopPlay(); simShow(SIM.cur - 1); };
  $("#b-next").onclick = () => { stopPlay(); simShow(SIM.cur + 1); };
  $("#b-last").onclick = () => { stopPlay(); simShow(SIM.plan.length); };
  $("#b-play").onclick = togglePlay;
  $("#b-speed").onchange = () => { if (SIM.timer) { stopPlay(); startPlay(); } };
  $("#b-slider").oninput = e => { stopPlay(); simShow(+e.target.value); };
  $("#plan-list").onclick = e => { const li = e.target.closest("li[data-i]"); if (li) { stopPlay(); simShow(+li.dataset.i); } };
  $("#dl-plan").onclick = () => {
    const blob = new Blob([SIM.plan.map(a => `(${a})`).join("\n") + "\n"], { type: "text/plain" });
    const a = el("a"); a.href = URL.createObjectURL(blob); a.download = $("#sim-prob").value + ".plan"; a.click();
  };
  document.addEventListener("keydown", e => {
    if (e.target.tagName === "SELECT" || e.target.tagName === "INPUT" && e.target.type !== "range") return;
    if (e.key === "ArrowRight") { e.preventDefault(); stopPlay(); simShow(SIM.cur + 1); }
    else if (e.key === "ArrowLeft") { e.preventDefault(); stopPlay(); simShow(SIM.cur - 1); }
    else if (e.key === " ") { e.preventDefault(); togglePlay(); }
    else if (e.key === "Home") { stopPlay(); simShow(0); }
    else if (e.key === "End") { stopPlay(); simShow(SIM.plan.length); }
  });
  await simLoadProblem();
}
init().catch(e => toast("Không tải được dữ liệu: " + e.message));
