// SAVRAN Lab mobil paneli — dashboard.json (Actions üretir) + GitHub API'den canlı workflow durumu (anahtarsız).
"use strict";

const state = { data: null, live: null, liveErr: null, tab: location.hash.slice(1) || "ozet", sub: {} };
const $ = (s) => document.querySelector(s);
const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const num = (v, d = 0) => (v === null || v === undefined || v === "" ? "–" : Number(v).toLocaleString("tr-TR", { maximumFractionDigits: d }));
const badge = (t, cls) => `<span class="badge ${esc(cls ?? t)}">${esc(t)}</span>`;
const ev = (c) => (c ? `<span class="badge ev" title="kanıt sınıfı">${esc(c)}</span>` : "");

function ago(iso) {
  if (!iso) return "–";
  const s = (Date.now() - new Date(iso).getTime()) / 1000;
  if (s < 90) return "az önce";
  if (s < 3600) return `${Math.round(s / 60)} dk önce`;
  if (s < 86400) return `${Math.round(s / 3600)} sa önce`;
  return `${Math.round(s / 86400)} gün önce`;
}
const STATUS_TR = { success: "başarılı", failure: "başarısız", cancelled: "iptal", in_progress: "çalışıyor",
  queued: "sırada", skipped: "atlandı", ok: "başarılı", error: "hata", incorrect: "yanlış", timeout: "süre aşımı" };
const tr = (s) => STATUS_TR[s] || s || "–";

// --- veri ---------------------------------------------------------------------------------------
async function loadData() {
  try {
    const r = await fetch(`dashboard.json?t=${Date.now()}`, { cache: "no-store" });
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    state.data = await r.json();
  } catch (e) {
    if (!state.data) $("#view").innerHTML = `<p class="pad err">dashboard.json okunamadı (${esc(e.message)}).</p>`;
  }
}

async function loadLive() {
  const repo = state.data?.repo;
  if (!repo) return;
  try {
    const r = await fetch(`https://api.github.com/repos/${repo}/actions/runs?per_page=15`,
      { headers: { Accept: "application/vnd.github+json" } });
    if (!r.ok) throw new Error(r.status === 403 ? "GitHub saatlik sınırı (60 istek) doldu" : `HTTP ${r.status}`);
    const j = await r.json();
    state.live = (j.workflow_runs || []).map((w) => ({ name: w.name, status: w.status, conclusion: w.conclusion,
      event: w.event, started: w.run_started_at || w.created_at, updated: w.updated_at, url: w.html_url, title: w.display_title }));
    state.liveErr = null;
  } catch (e) {
    state.liveErr = e.message;
  }
}

async function refresh() {
  $("#refresh").disabled = true;
  await loadData();
  await loadLive();
  $("#refresh").disabled = false;
  render();
}

// --- küçük markdown çevirici (haftalık rapor) ---------------------------------------------------
function md(src) {
  const inline = (t) => esc(t)
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
    .replace(/_([^_]+)_/g, "<em>$1</em>")
    .replace(/\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
  const lines = src.split("\n");
  let out = "", i = 0;
  while (i < lines.length) {
    const l = lines[i];
    if (/^\|/.test(l)) {
      const rows = [];
      while (i < lines.length && /^\|/.test(lines[i])) rows.push(lines[i++]);
      const cells = (r) => r.replace(/^\||\|$/g, "").split("|").map((c) => c.trim());
      const body = rows.filter((r) => !/^\|\s*-/.test(r));
      out += '<div class="scroll"><table>' + body.map((r, k) =>
        "<tr>" + cells(r).map((c) => (k ? `<td>${inline(c)}</td>` : `<th>${inline(c)}</th>`)).join("") + "</tr>").join("") + "</table></div>";
      continue;
    }
    const h = l.match(/^(#{1,4})\s+(.*)/);
    if (h) { out += `<h${Math.min(h[1].length, 3)}>${inline(h[2])}</h${Math.min(h[1].length, 3)}>`; i++; continue; }
    if (/^\s*[-*]\s+/.test(l)) {
      out += "<ul>";
      while (i < lines.length && /^\s*[-*]\s+/.test(lines[i])) out += `<li>${inline(lines[i++].replace(/^\s*[-*]\s+/, ""))}</li>`;
      out += "</ul>";
      continue;
    }
    if (/^```/.test(l)) {
      i++; let code = "";
      while (i < lines.length && !/^```/.test(lines[i])) code += lines[i++] + "\n";
      i++; out += `<pre class="mono">${esc(code)}</pre>`;
      continue;
    }
    if (/^>\s?/.test(l)) { out += `<p class="muted">${inline(l.replace(/^>\s?/, ""))}</p>`; i++; continue; }
    if (l.trim()) out += `<p>${inline(l)}</p>`;
    i++;
  }
  return out;
}

// --- bölümler ----------------------------------------------------------------------------------
function liveRunsCard(limit = 15) {
  if (state.liveErr) return `<div class="card small muted">Canlı durum alınamadı: ${esc(state.liveErr)}. Aşağıdaki liste son veri güncellemesine aittir.</div>`;
  if (!state.live) return `<div class="card small muted">Canlı durum yükleniyor…</div>`;
  const rows = state.live.slice(0, limit).map((w) => {
    const st = w.status === "completed" ? w.conclusion : w.status;
    return `<tr><td><a href="${esc(w.url)}" target="_blank" rel="noopener">${esc(w.name)}</a><div class="muted small">${esc(w.event)} · ${ago(w.started)}</div></td>
      <td class="n">${badge(tr(st), st)}</td></tr>`;
  }).join("");
  return `<div class="card"><table>${rows || '<tr><td class="muted">Çalışma yok</td></tr>'}</table></div>`;
}

function viewOzet(d) {
  const t = d.totals;
  const running = (state.live || []).filter((w) => w.status !== "completed");
  const now = running.length
    ? running.map((w) => `<p><span class="dot"></span><strong>${esc(w.name)}</strong> ${badge(tr(w.status), w.status)}<br>
        <span class="muted small">${esc(w.title || "")} · ${ago(w.started)} başladı</span></p>`).join("")
    : `<p class="muted">Şu an çalışan iş yok.${state.live && state.live[0] ? ` Son iş: <strong>${esc(state.live[0].name)}</strong> ${ago(state.live[0].updated)} (${tr(state.live[0].conclusion)}).` : ""}</p>`;
  const focus = (d.focus || []).map((f) => `<li>${md(f).replace(/^<p>|<\/p>$/g, "")}</li>`).join("");
  const bt = d.gaps?.backtest;
  const s = (k, label) => `<div class="stat"><b>${num(t[k])}</b><span>${label}</span></div>`;
  return `
  <h2>Şu an</h2>
  <div class="card ${running.length ? "live" : ""}">${now}</div>
  <h2>Odak (sıradaki işler)</h2>
  <div class="card small"><ol style="margin:0;padding-left:18px">${focus || "<li class='muted'>HANDOFF.md'de liste yok</li>"}</ol></div>
  <h2>Sayılar</h2>
  <div class="grid">
    ${s("records", "kayıt")}${s("scans", "tarama")}${s("experiments", "deney")}
    ${s("hypotheses", "hipotez")}${s("gap_items", "boşluk adayı")}${s("formula_candidates", "formül adayı")}
    ${s("failed_attempts", "başarısızlık kaydı")}${s("discoveries", "keşif (kapıdan geçen)")}${s("actions_minutes_this_month", "Actions dk (bu ay)")}
  </div>
  ${bt ? `<h2>Boşluk motoru — geriye dönük test</h2>
  <div class="card small">Kesim ${esc(bt.cutoff)} · sonrası ${esc(bt.cutoff + 1)}–${esc(bt.post_end)} · ${num(bt.seeds)} tohum ${ev(bt.evidence_class)}
    ${backtestTable(bt.summary)}</div>` : ""}
  <h2>Kanıt sınıfları</h2>
  <div class="card small">${Object.entries(d.evidence_legend || {}).map(([k, v]) => `${ev(k)} ${esc(v)}`).join("<br>")}</div>`;
}

function backtestTable(sm) {
  if (!sm) return "";
  const names = { gap: "boşluk oranı", path: "yol puanı", random: "rastgele", popular: "popüler", matched: "eşleştirilmiş taban" };
  return `<div class="scroll"><table><tr><th>Grup</th><th class="n">çift</th><th class="n">kapandı</th><th class="n">ort. ln büyüme</th><th class="n">p (rastgele)</th></tr>
    ${Object.entries(sm).filter(([g]) => !g.startsWith("_")).map(([g, r]) => `<tr><td>${esc(names[g] || g)}</td><td class="n">${num(r.pairs)}</td>
      <td class="n">${num(r.closed)} (${num((r.closed_rate || 0) * 100)}%)</td><td class="n">${num(r.mean_log_growth, 3)}</td>
      <td class="n">${r.p_vs_random_growth == null ? "–" : num(r.p_vs_random_growth, 3)}${r.p_vs_matched_growth != null ? ` / eşl. ${num(r.p_vs_matched_growth, 3)}` : ""}</td></tr>`).join("")}
  </table></div>${sm._excluded && sm._excluded.length ? `<p class="small muted">Dışlanan genç tohumlar: ${esc(sm._excluded.join(", "))}</p>` : ""}`;
}

function viewArastirma(d) {
  const rows = (d.scans || []).map((s) => `<tr><td>${esc(s.date)}</td><td class="n">${num(s.requests)}</td><td class="n">${num(s.fetched)}</td>
    <td class="n">${num(s.new)}</td><td class="n">${s.errors ? `<span class="err">${num(s.errors)}</span>` : "0"}</td></tr>`).join("");
  const errs = (d.last_scan_errors || []).map((e) => `<li class="small"><strong>${esc(e.source)}</strong> (${esc(e.project)}): <span class="mono">${esc(e.error)}</span></li>`).join("");
  return `<h2>Son taramalar</h2>
    <div class="card scroll"><table><tr><th>Tarih</th><th class="n">istek</th><th class="n">kayıt</th><th class="n">yeni</th><th class="n">hata</th></tr>${rows}</table></div>
    ${errs ? `<h2>Son taramadaki hatalar</h2><div class="card"><ul style="margin:0;padding-left:18px">${errs}</ul></div>` : ""}
    <p class="muted small pad">Toplam benzersiz kayıt: ${num(d.totals.records)}. Kaynaklar: arXiv, Crossref, OpenAlex, GitHub, Zenodo, Hugging Face, resmî akışlar.</p>`;
}

function seg(name, opts) {
  const cur = state.sub[name] || opts[0][0];
  return [cur, `<div class="seg">${opts.map(([k, l]) => `<button data-seg="${name}" data-val="${k}" class="${k === cur ? "on" : ""}">${esc(l)}</button>`).join("")}</div>`];
}

function viewKesif(d) {
  const [cur, bar] = seg("kesif", [["hip", "Hipotezler"], ["bos", "Boşluklar"], ["for", "Formüller"], ["odul", "Ödüllü"]]);
  let body = "";
  if (cur === "hip") {
    body = (d.hypotheses || []).map((h) => `<div class="card"><div class="row"><h3>${esc(h.id)}</h3><span>${badge(h.status)} ${ev(h.evidence_class)}</span></div>
      <p>${esc(h.title)}</p><p class="small muted">${esc(h.project)}${h.novelty ? " · yenilik: " + esc(h.novelty) : ""}</p>
      ${h.expected_advantage ? `<p class="small">${esc(h.expected_advantage)}</p>` : ""}</div>`).join("") || `<p class="muted pad">Hipotez yok.</p>`;
  } else if (cur === "bos") {
    const g = d.gaps || {};
    body = `<p class="small muted">Son çalıştırma: ${esc(g.latest_file || "–")} ${ev(g.evidence_class)} — "metinde doğrulandı" dışındaki boşluklar etiketleme yapaylığı olabilir.</p>` +
      (g.items || []).map((x) => `<div class="card"><h3>${esc(x.a)} ↔ ${esc(x.c)}</h3>
        <p class="small">öngörülen ${num(x.predicted)} / gözlenen ${num(x.observed)} · ×${num(x.gap_ratio, 1)}</p>
        <p class="small">${x.verdict ? badge(x.verdict, /doğrulandı/.test(x.verdict) ? "ok" : /yapaylık/.test(x.verdict) ? "fail" : "") + (x.p != null ? ` p = ${num(x.p, 3)}` : "") : '<span class="muted">metin kontrolü yok</span>'}
        ${x.artifact_risk ? `<br><span class="muted">${esc(x.artifact_risk)}</span>` : ""}</p></div>`).join("") +
      (g.backtest ? `<h2>Geriye dönük test</h2><div class="card small">${esc(g.backtest.method || "")}${backtestTable(g.backtest.summary)}</div>` : "");
  } else if (cur === "odul") {
    const z = d.prizes, k = d.contests;
    const contest = (r) => `<div class="card"><div class="row"><h3>${r.url ? `<a href="${esc(r.url)}" target="_blank" rel="noopener">${esc(r.name)}</a>` : esc(r.name)}</h3>${badge(r.platform)}</div>
      <p class="small">${r.days_left == null ? "en çok " : ""}${esc(r.reward_text)} · ${r.days_left == null ? "süresiz" : num(r.days_left, 1) + " gün kaldı"} · bulgu ${num(r.findings)} · ücret ${num(r.entry_fee_usd)} $ · KYC ${r.kyc ? "gerekli" : r.kyc === false ? "yok" : "–"}${r.fit_score != null && r.days_left != null ? " · uygunluk " + num(r.fit_score, 1) : ""}</p></div>`;
    const kbody = !k ? "" : `<h2>Denetim yarışmaları (para ödüllü)</h2><p class="small muted">Son kontrol: ${ago(k.checked_at)} · ${esc(k.note)}</p>` +
      ((k.active || []).map(contest).join("") || `<p class="muted pad">Şu an açık yarışma yok.</p>`) +
      `<h2>Süresiz hata ödülü programları</h2>` + (k.bounties || []).slice(0, 8).map(contest).join("") + `<h2>Erdős problemleri</h2>`;
    body = kbody + (!z ? `<p class="muted pad">Katalog henüz yok (python -m lab prizes).</p>` :
      `<p class="small muted">${esc(z.source)} · ${esc(z.date)}<br>Açık ödüllü ${num(z.totals.open_prized)} problem, toplam ${num(z.totals.open_prize_usd)} $. ${esc(z.note)}</p>` +
      z.problems.map((p) => `<div class="card"><div class="row"><h3><a href="${esc(p.url)}" target="_blank" rel="noopener">#${esc(p.number)}</a> · ${num(p.prize_usd)} $</h3>
        <span>${badge(p.status)} ${p.assessment ? ev(p.assessment.class) : ""}</span></div>
        <p class="small muted">${esc((p.tags || []).join(", "))} · saldırılabilirlik puanı ${num(p.attack_score, 2)}</p>
        ${p.assessment ? `<p class="small">${esc(p.assessment.note)}</p>` : ""}</div>`).join(""));
  } else {
    const f = d.formulas || {};
    body = `<h2>Profiller</h2><div class="card scroll"><table><tr><th>Profil</th><th class="n">taranan</th><th class="n">formül</th><th class="n">sözlükte</th><th class="n">ispatlı</th><th class="n">aday</th></tr>
      ${(f.profiles || []).map((p) => `<tr><td>${esc(p.profile || p.id)} ${p.status !== "ok" ? badge(tr(p.status), p.status) : ""}</td><td class="n">${num(p.scanned)}</td>
      <td class="n">${num(p.formulas)}</td><td class="n">${num(p.in_dictionary)}</td><td class="n">${num(p.proved)}</td><td class="n">${num(p.unknown)}</td></tr>`).join("")}</table></div>
      <h2>Bilinmeyen adaylar</h2><p class="small muted">Sayısal eşleşme sınıf C; "sözlükte yok" yenilik kanıtı değildir (E).</p>` +
      ((f.candidates || []).map((c) => `<div class="card"><p class="mono">${esc(c.formula)}</p><p class="small">→ <span class="mono">${esc(c.value)}</span> · ${num(c.digits)} basamak ${ev("C")}</p>${c.proof ? `<p class="small muted">${esc(c.proof)}</p>` : ""}</div>`).join("") || `<p class="muted pad">Aday yok.</p>`) +
      `<h2>Sözlükte yok ama ispatlı (Euler tipi)</h2><p class="small muted">Bilgisayar cebiriyle ispatlandı (A); bilinen bir serinin kesir hali olduğu için yeni değil.</p>` +
      ((f.proved_not_in_dictionary || []).map((c) => `<div class="card"><p class="mono">${esc(c.formula)}</p><p class="small">→ <span class="mono">${esc(c.value || "")}</span> ${ev("A")}</p></div>`).join("") || `<p class="muted pad">Yok.</p>`);
  }
  return bar + body;
}

function viewDeney(d) {
  const ex = (d.experiments || []).map((e) => `<div class="card"><div class="row"><h3>${esc(e.experiment)}</h3>${badge(tr(e.last_status), e.last_status)}</div>
    <p class="small muted">${num(e.runs)} çalıştırma · ${num(e.ok)} başarılı · ${num(e.failed)} başarısız · son: ${ago(e.last_started)} (${esc(e.runner || "–")}, ${num(e.wall_seconds, 2)} sn)</p>
    <p class="mono">${Object.entries(e.metrics || {}).map(([k, v]) => `${esc(k)}=${esc(typeof v === "number" ? num(v, 4) : v)}`).join(" · ")}</p></div>`).join("");
  const st = (d.stats || []).map((g) => `<div class="card"><div class="row"><h3>${esc(g.experiment)}</h3><span class="small muted">${esc(g.runner)} · n=${num(g.runs)}</span></div>
    <div class="scroll"><table><tr><th>metrik</th><th class="n">ortalama</th><th class="n">CV</th></tr>
    ${Object.entries(g.metrics || {}).map(([k, m]) => `<tr><td class="mono">${esc(k)}</td><td class="n">${num(m.mean, 4)}</td>
      <td class="n">${m.cv == null ? "–" : num(m.cv * 100, 1) + "%"} ${m.stable === false ? '<span class="err">kararsız</span>' : ""}</td></tr>`).join("")}</table></div></div>`).join("");
  const fa = (d.failed_attempts || []).map((f) => `<li class="mono">${esc(f)}</li>`).join("");
  return `<h2>Deneyler</h2>${ex}<h2>Tekrarlı ölçüm istatistiği</h2>${st || '<p class="muted">Yok.</p>'}
    <h2>Başarısızlık kayıtları</h2><div class="card"><ul style="margin:0;padding-left:18px">${fa}</ul></div>`;
}

function viewIs(d) {
  const hist = (d.workflows || []).map((w) => `<tr><td>${w.url ? `<a href="${esc(w.url)}" target="_blank" rel="noopener">${esc(w.workflow)}</a>` : esc(w.workflow)}
    <div class="muted small">${ago(w.ts)}</div></td><td class="n">${num(w.seconds)} sn</td><td class="n">${badge(tr(w.status), w.status)}</td></tr>`).join("");
  return `<h2>Canlı (GitHub)</h2>${liveRunsCard()}
    <h2>Kayıtlı çalışmalar</h2><div class="card scroll"><table>${hist || '<tr><td class="muted">Kayıt yok</td></tr>'}</table></div>
    <p class="small muted pad">Bu ay faturalanan Actions dakikası (kayıttan): ${num(d.totals.actions_minutes_this_month)}.
    <a href="https://github.com/${esc(d.repo)}/actions" target="_blank" rel="noopener">Tüm işler →</a></p>`;
}

function viewRapor(d) {
  const w = d.weekly;
  if (!w) return `<p class="muted pad">Henüz haftalık rapor yok.</p>`;
  return `<p class="small muted">${esc(w.file)}${w.truncated ? " (kısaltıldı)" : ""} · <a href="https://github.com/${esc(d.repo)}/tree/main/reports/weekly" target="_blank" rel="noopener">tüm raporlar</a></p>
    <div class="card md">${md(w.markdown)}</div>`;
}

const VIEWS = { ozet: viewOzet, arastirma: viewArastirma, kesif: viewKesif, deney: viewDeney, is: viewIs, rapor: viewRapor };

function render() {
  const d = state.data;
  if (!d) return;
  $("#updated").textContent = `veri: ${ago(d.generated_at)}`;
  document.querySelectorAll("#tabs button").forEach((b) => b.classList.toggle("on", b.dataset.tab === state.tab));
  $("#view").innerHTML = (VIEWS[state.tab] || viewOzet)(d);
}

document.addEventListener("click", (e) => {
  const t = e.target.closest("[data-tab]");
  if (t) { state.tab = t.dataset.tab; history.replaceState(null, "", "#" + state.tab); render(); window.scrollTo(0, 0); return; }
  const s = e.target.closest("[data-seg]");
  if (s) { state.sub[s.dataset.seg] = s.dataset.val; render(); }
});
$("#refresh").addEventListener("click", refresh);
window.addEventListener("hashchange", () => { state.tab = location.hash.slice(1) || "ozet"; render(); });

// Ana ekrana ekleme (Android Chrome)
let deferred = null;
window.addEventListener("beforeinstallprompt", (e) => {
  e.preventDefault(); deferred = e;
  if (!localStorage.getItem("install-x")) $("#install").hidden = false;
});
$("#install-btn").addEventListener("click", async () => { if (deferred) { deferred.prompt(); deferred = null; } $("#install").hidden = true; });
$("#install-x").addEventListener("click", () => { localStorage.setItem("install-x", "1"); $("#install").hidden = true; });

if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => {});
document.addEventListener("visibilitychange", () => { if (!document.hidden) refresh(); });
setInterval(() => { if (!document.hidden) loadLive().then(render); }, 120000);
refresh();
