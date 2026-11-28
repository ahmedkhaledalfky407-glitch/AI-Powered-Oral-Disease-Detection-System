/* OralScan Clinic — App V2 frontend logic.
   Talks only to the App V2 API. Renders the server's real model status and
   shows a screening result ONLY when the API returns one (HTTP 200). */
"use strict";

const $ = (id) => document.getElementById(id);
const els = {
  pill: $("readyPill"), pillText: $("readyPillText"),
  drop: $("dropZone"), file: $("fileInput"),
  previewWrap: $("previewWrap"), previewImg: $("previewImg"), previewName: $("previewName"),
  inspectBtn: $("inspectBtn"), predictBtn: $("predictBtn"), hint: $("actionHint"),
  inspectCard: $("inspectCard"), inspectGrid: $("inspectGrid"),
  modelList: $("modelList"), modelSelect: $("modelSelect"),
  classGrid: $("classGrid"), result: $("resultPanel"),
};

let state = { status: null, file: null };

function pct(p) { return (p * 100).toFixed(1) + "%"; }

async function loadStatus() {
  try {
    const res = await fetch("/api/status");
    state.status = await res.json();
  } catch (e) {
    els.pillText.textContent = "Server unreachable";
    return;
  }
  renderStatus();
}

function renderStatus() {
  const s = state.status;
  if (!s) return;
  els.pill.className = "pill " + (s.detection_ready ? "pill-ok" : "pill-warn");
  els.pillText.textContent = s.detection_ready
    ? "Screening ready"
    : "Screening unavailable — see reasons below";

  els.modelList.innerHTML = s.models.map((m) => `
    <li>
      <span class="dot ${m.available ? "dot-on" : "dot-off"}"></span>
      <span class="mname">${m.name}</span>
      <span class="tag ${m.available ? "tag-on" : "tag-off"}">${m.available ? "Available" : "Not available"}</span>
      <span class="mfile">${m.available ? m.file : "no trained file in models/"}</span>
    </li>`).join("");

  const avail = s.models.filter((m) => m.available);
  els.modelSelect.innerHTML = avail.length
    ? avail.map((m) => `<option value="${m.id}">${m.name} (${m.file})</option>`).join("")
    : `<option value="">No trained model available</option>`;
  els.modelSelect.disabled = !avail.length;

  els.classGrid.innerHTML = s.classes
    .map((c) => `<div class="class-chip"><span class="plus">✚</span>${c}</div>`).join("");

  updateActions();
  if (!s.detection_ready) showBlocked(s.reasons);
}

function updateActions() {
  const hasFile = !!state.file;
  els.inspectBtn.disabled = !hasFile;
  const ready = state.status && state.status.detection_ready;
  els.predictBtn.disabled = !(hasFile && ready);
  if (!hasFile) els.hint.textContent = "Select an image first.";
  else if (!ready) els.hint.textContent = "Image inspection works now. Screening is unavailable — the reasons are listed in the result panel.";
  else els.hint.textContent = "Ready: inspect the image, then run the screening.";
}

function showBlocked(reasons) {
  els.result.className = "result-blocked";
  els.result.innerHTML = `<h3>✚ Screening is not available right now</h3>
    <p style="margin:0 0 8px;font-size:13.5px;color:#6d4c08">This panel will show a result only when a trained model actually runs. Currently:</p>
    <ul>${(reasons || []).map((r) => `<li>${r}</li>`).join("")}</ul>
    <p style="margin:10px 0 0;font-size:13px;color:#6d4c08">To activate: place the trained model file in the project's <b>models/</b> folder and run this app in an environment with TensorFlow installed.</p>`;
}

function setFile(file) {
  if (!file) return;
  state.file = file;
  els.previewImg.src = URL.createObjectURL(file);
  els.previewName.textContent = file.name + " · " + Math.round(file.size / 1024) + " KB";
  els.previewWrap.hidden = false;
  els.inspectCard.hidden = true;
  updateActions();
}

els.drop.addEventListener("click", () => els.file.click());
els.drop.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); els.file.click(); } });
els.file.addEventListener("change", () => setFile(els.file.files[0]));
["dragover", "dragenter"].forEach((ev) => els.drop.addEventListener(ev, (e) => { e.preventDefault(); els.drop.classList.add("dragover"); }));
["dragleave", "drop"].forEach((ev) => els.drop.addEventListener(ev, (e) => { e.preventDefault(); els.drop.classList.remove("dragover"); }));
els.drop.addEventListener("drop", (e) => setFile(e.dataTransfer.files[0]));

els.inspectBtn.addEventListener("click", async () => {
  if (!state.file) return;
  els.inspectBtn.disabled = true;
  els.inspectBtn.textContent = "Inspecting…";
  try {
    const fd = new FormData();
    fd.append("file", state.file);
    const res = await fetch("/api/inspect", { method: "POST", body: fd });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Inspection failed.");
    const rows = [
      ["File", data.file], ["Format", data.format],
      ["Dimensions", data.width + " × " + data.height + " px"],
      ["Channels", data.channels], ["Model input", data.model_input],
      ["Pixel mean", data.pixel_mean], ["Pixel std", data.pixel_std],
      ["Check", data.passed ? "Passed ✓" : "Failed"],
    ];
    els.inspectGrid.innerHTML = rows.map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join("");
    els.inspectCard.hidden = false;
  } catch (e) {
    els.result.className = "result-error";
    els.result.textContent = e.message;
  } finally {
    els.inspectBtn.textContent = "Inspect image";
    updateActions();
  }
});

els.predictBtn.addEventListener("click", async () => {
  if (!state.file) return;
  els.predictBtn.disabled = true;
  els.predictBtn.textContent = "Screening…";
  try {
    const fd = new FormData();
    fd.append("file", state.file);
    fd.append("model_id", els.modelSelect.value);
    const res = await fetch("/api/predict", { method: "POST", body: fd });
    const data = await res.json();
    if (res.status === 503) { showBlocked(data.reasons && data.reasons.length ? data.reasons : [data.error]); return; }
    if (!res.ok) throw new Error(data.error || "Screening failed.");
    const bars = data.probabilities.map((p, i) => `
      <div class="bar-row ${i === 0 ? "top" : ""}">
        <span class="blabel">${p.label}</span>
        <span class="bar-track"><span class="bar-fill" style="width:${(p.probability * 100).toFixed(1)}%"></span></span>
        <span class="bar-val">${pct(p.probability)}</span>
      </div>`).join("");
    els.result.className = "result-ok";
    els.result.innerHTML = `
      <div class="rlabel">Model prediction</div>
      <div class="rname">${data.predicted_label}</div>
      <div class="rconf">Confidence ${pct(data.confidence)}</div>
      ${bars}
      <div class="result-meta">
        Model file: ${data.model_source}<br>
        Preprocessing: ${data.preprocessing_ms} ms · Inference: ${data.inference_ms} ms<br>
        ${data.disclaimer}
      </div>`;
  } catch (e) {
    els.result.className = "result-error";
    els.result.textContent = e.message;
  } finally {
    els.predictBtn.textContent = "Run screening";
    updateActions();
  }
});

loadStatus();
