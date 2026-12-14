(() => {
  let state = {
    data: null,
    activeSplit: "test",
    sampleSplitFilter: "all",
    selectedSampleId: null,
    demoRole: "P1",
    demoStep: 4,
    demoTimer: null,
  };

  function switchTab(tabName) {
    document.querySelectorAll(".tab").forEach((b) => b.classList.toggle("active", b.dataset.tab === tabName));
    document.querySelectorAll(".tab-panel").forEach((p) => p.classList.toggle("active", p.id === `tab-${tabName}`));
  }

  function jumpToRole(role) {
    if (!state.data) return;
    const found = state.data.samples.find((s) => s.role === role);
    if (!found) return;
    state.sampleSplitFilter = "all";
    document.getElementById("sample-search").value = "";
    document.getElementById("filter-label").value = "all";
    document.querySelectorAll("#chip-split .seg").forEach((b) => b.classList.toggle("active", b.dataset.val === "all"));
    state.selectedSampleId = found.sample_id;
    switchTab("samples");
    renderSamplesTable();
    renderSampleDetail(found);
  }

  const fmt = (v) => (v === null || v === undefined ? "N/A" : Number(v).toFixed(3));
  const esc = (s) =>
    String(s ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");

  function outcomePill(pred) {
    if (!pred) return '<span class="pill pill-muted">N/A</span>';
    const o = pred.outcome || pred.verdict || "N/A";
    const cls =
      o === "TP" || o === "TN"
        ? "pill-ok"
        : o === "FP" || o === "FN"
        ? "pill-err"
        : "pill-warn";
    return `<span class="pill ${cls}">${esc(o)}</span>`;
  }

  function renderKpis(data) {
    const s = data.summary;
    const testStatic = data.metrics.test.static_only;
    const testD0 = data.metrics.test.d0;
    const cards = [
      {
        label: "Bộ mẫu chuẩn (Phương án A)",
        value: `${s.total_samples} binary`,
        sub: `Dev: ${s.dev_count} · Test: ${s.test_count} · Diagnostic: ${s.diagnostic_count}`,
      },
      {
        label: "TV1 Correctness (Bộ chung)",
        value: `${s.tv1_correctness_total} / 27 PASS`,
        sub: "9 mẫu thực thi × 3 lượt khớp SHA-256",
      },
      {
        label: "TV2 Static-Only vs D0 (Test)",
        value: `F1 ${fmt(testStatic.f1)}`,
        sub: `Static-Only FPR ${fmt(testStatic.fpr)} · D0 F1 ${fmt(testD0.f1)} (1 FP: B5)`,
      },
      {
        label: "TV3 Runtime PR #8 (Bộ chung)",
        value: `${s.tv3_collector_success} / ${s.tv3_common_runs} runs`,
        sub: `13 mẫu × 3 lượt · API-res measured: ${s.tv3_api_res_measured}/39`,
      },
    ];
    document.getElementById("kpi-grid").innerHTML = cards
      .map(
        (c) => `
      <div class="kpi-card">
        <div class="kpi-label">${esc(c.label)}</div>
        <div class="kpi-value">${esc(c.value)}</div>
        <div class="kpi-sub">${esc(c.sub)}</div>
      </div>`
      )
      .join("");
  }

  function renderMetrics(data, split) {
    const m = data.metrics[split];
    const rows = [
      { key: "d0", label: "D0 (Baseline rời)" },
      { key: "static_only", label: "STATIC-ONLY (Chuỗi 6 bước)" },
      { key: "d1", label: "D1 (Static + Dynamic)" },
      { key: "dynamic_only", label: "DYNAMIC-ONLY (TV3)" },
    ];

    const tbody = document.querySelector("#metrics-table tbody");
    tbody.innerHTML = rows
      .map((r) => {
        const d = m[r.key];
        const cm = `${d.tp} / ${d.tn} / ${d.fp} / ${d.fn}`;
        return `
        <tr>
          <td><strong>${esc(r.label)}</strong></td>
          <td>${d.scored} / ${d.total}</td>
          <td>${d.failed > 0 ? `<span class="pill pill-warn">${d.failed}</span>` : "0"}</td>
          <td><code>${cm}</code></td>
          <td>${fmt(d.precision)}</td>
          <td>${fmt(d.recall)}</td>
          <td>${d.f1 === 1 ? `<span class="pill pill-ok">${fmt(d.f1)}</span>` : fmt(d.f1)}</td>
          <td>${d.fpr > 0 ? `<span class="pill pill-err">${fmt(d.fpr)}</span>` : fmt(d.fpr)}</td>
        </tr>`;
      })
      .join("");

    // SVG bar chart (Light theme)
    const modes = ["d0", "static_only", "d1", "dynamic_only"];
    const modeNames = ["D0", "STATIC-ONLY", "D1", "DYNAMIC-ONLY"];
    const series = [
      { key: "coverage", name: "Coverage", color: "#1e40af" },
      { key: "precision", name: "Precision", color: "#15803d" },
      { key: "recall", name: "Recall", color: "#d97706" },
      { key: "f1", name: "F1", color: "#6d28d9" },
    ];
    const W = 620, H = 195, L = 40, T = 18, CW = 555, CH = 128;
    const gw = CW / modes.length;
    const bw = 20;
    let svg = `<svg viewBox="0 0 ${W} ${H}" width="100%" style="max-height:195px">`;
    for (let i = 0; i <= 5; i++) {
      const v = i * 0.2;
      const y = T + CH - v * CH;
      svg += `<line x1="${L}" y1="${y}" x2="${L + CW}" y2="${y}" stroke="#e2e8f0" />`;
      svg += `<text x="${L - 8}" y="${y + 3}" text-anchor="end" fill="#64748b" font-size="10">${v.toFixed(1)}</text>`;
    }
    modes.forEach((mk, i) => {
      const md = m[mk];
      const gx = L + i * gw + 18;
      svg += `<text x="${L + (i + 0.5) * gw}" y="${T + CH + 16}" text-anchor="middle" fill="#0f172a" font-size="11" font-weight="600">${modeNames[i]}</text>`;
      series.forEach((s, j) => {
        const val = md[s.key];
        const bx = gx + j * (bw + 5);
        if (val === null || val === undefined) {
          svg += `<text x="${bx + bw / 2}" y="${T + CH - 5}" text-anchor="middle" fill="#94a3b8" font-size="9">N/A</text>`;
        } else {
          const bh = Math.max(2, val * CH);
          const by = T + CH - bh;
          svg += `<rect x="${bx}" y="${by}" width="${bw}" height="${bh}" rx="3" fill="${s.color}" />`;
          svg += `<text x="${bx + bw / 2}" y="${by - 3}" text-anchor="middle" fill="#0f172a" font-size="9">${val.toFixed(2)}</text>`;
        }
      });
    });
    let lx = 135;
    series.forEach((s) => {
      svg += `<rect x="${lx}" y="${H - 14}" width="10" height="10" rx="2" fill="${s.color}" />`;
      svg += `<text x="${lx + 14}" y="${H - 5}" fill="#334155" font-size="11">${s.name}</text>`;
      lx += 92;
    });
    svg += "</svg>";
    document.getElementById("metrics-chart").innerHTML = svg;
  }

  function statusBadge(st) {
    const map = {
      matched: ["Khớp", "pill-ok"],
      partial: ["Một phần", "pill-warn"],
      absent: ["Không có", "pill-muted"],
      missing_telemetry: ["Thiếu telemetry", "pill-warn"],
    };
    const [label, cls] = map[st] || [st, "pill-muted"];
    return `<span class="pill ${cls}">${esc(label)}</span>`;
  }

  function renderDemo() {
    if (!state.data || !state.data.detector_demo) return;
    const demo = state.data.detector_demo;
    const sc = demo.scenarios[state.demoRole] || demo.scenarios.P1;
    if (!sc) return;

    document.getElementById("demo-replay-badge").textContent = "REPLAY · " + demo.mode_notice;
    document.getElementById("demo-subtitle").textContent = `${sc.title} — ${sc.subtitle}`;
    document.getElementById("demo-step-indicator").textContent = `Bước ${state.demoStep} / ${sc.pipeline_steps.length}`;

    document.querySelectorAll("#demo-sample-selector .seg").forEach((b) => {
      b.classList.toggle("active", b.dataset.demoRole === sc.role);
    });

    document.getElementById("demo-pipeline").innerHTML = sc.pipeline_steps
      .map((st) => {
        const cls = st.step < state.demoStep ? "reached" : st.step === state.demoStep ? "current" : "";
        return `
        <div class="pipe-step ${cls}" data-step="${st.step}">
          <div class="pipe-num">Bước ${st.step}</div>
          <div class="pipe-title">${esc(st.name)}</div>
          <div class="pipe-badge"><code>${esc(st.badge)}</code></div>
          <p class="pipe-detail">${esc(st.detail)}</p>
        </div>`;
      })
      .join("");

    document.querySelectorAll("#demo-pipeline .pipe-step").forEach((el) => {
      el.addEventListener("click", () => {
        stopDemoReplay();
        state.demoStep = Number(el.dataset.step);
        renderDemo();
      });
    });

    document.getElementById("demo-mech-chain").innerHTML = sc.mechanism_chain
      .map(
        (m) => `
      <div class="chain-step">
        <div class="chain-step-head"><span>${esc(m.step)}</span></div>
        <p>${esc(m.detail)}</p>
      </div>`
      )
      .join("");

    document.getElementById("demo-det-chain").innerHTML = sc.detector_chain
      .map(
        (d) => `
      <div class="chain-step">
        <div class="chain-step-head"><span>${esc(d.step)}</span>${statusBadge(d.status)}</div>
        <p>${esc(d.detail)}</p>
      </div>`
      )
      .join("");

    const v = sc.verdicts;
    const vCards = [
      { title: "D0 (Baseline rời)", data: v.d0, pillCls: v.d0.outcome === "FP" ? "pill-err" : "pill-ok" },
      { title: "STATIC-ONLY (Chuỗi 6 bước)", data: v.static_only, pillCls: "pill-ok" },
      { title: "D1 (Static + Dynamic)", data: v.d1, pillCls: "pill-warn" },
    ];
    document.getElementById("demo-verdicts").innerHTML = vCards
      .map(
        (c) => `
      <div class="verdict-card">
        <h3><span>${esc(c.title)}</span><span class="pill ${c.pillCls}">${esc(c.data.outcome)}</span></h3>
        <div><code>${esc(c.data.status)}</code></div>
        <p>${esc(c.data.reason)}</p>
        ${c.data.evidence ? `<p style="margin-top:5px"><code>${esc(c.data.evidence)}</code></p>` : ""}
      </div>`
      )
      .join("");

    document.getElementById("demo-why").textContent = sc.why_conclusion;

    const g = sc.ghidra_evidence;
    document.getElementById("demo-ghidra").innerHTML = `
      <div class="kv-grid">
        <div class="kv-key">Công cụ</div><div class="kv-val">${esc(g.tool)} (${esc(g.function_count ?? "N/A")} hàm)</div>
        <div class="kv-key">Imports / Indirect</div><div class="kv-val">${esc(g.imports_count)} imports · ${esc(g.indirect_calls_count)} indirect calls</div>
        <div class="kv-key">Bằng chứng D0</div><div class="kv-val"><code>${esc(g.d0_evidence || "Không kích hoạt")}</code></div>
        <div class="kv-key">Bằng chứng Static</div><div class="kv-val"><code>${esc(g.static_only_evidence || "Không kích hoạt chuỗi SR-C1..C5")}</code></div>
      </div>
    `;

    const rt = sc.runtime_evidence;
    const tv3Html = rt.tv3_runs.length
      ? `<table class="data-table"><thead><tr><th>Batch</th><th>Run ID</th><th>PID</th><th>Collector</th><th>API Res</th></tr></thead><tbody>${rt.tv3_runs
          .map(
            (r) =>
              `<tr><td><code>${esc(r.batch_id)}</code></td><td><code>${esc(r.run_id)}</code></td><td>${esc(r.pid)}</td><td><span class="pill pill-ok">${esc(r.collector_status)}</span></td><td><span class="pill pill-warn">${esc(r.api_resolution_status)}</span></td></tr>`
          )
          .join("")}</tbody></table>`
      : '<p class="muted">Không có lượt TV3.</p>';

    const imgsHtml = sc.related_images.length
      ? `<div class="gallery-grid" style="margin-top:8px;grid-template-columns:repeat(auto-fill,minmax(120px,1fr))">${sc.related_images
          .slice(0, 4)
          .map(
            (im) =>
              `<div class="gallery-card" data-url="${esc(im.url)}" data-cap="${esc(im.path)}"><img src="${esc(im.url)}" alt="${esc(im.name)}" style="height:72px" /><div class="gallery-meta"><div class="g-name">${esc(im.name)}</div></div></div>`
          )
          .join("")}</div>`
      : "";

    document.getElementById("demo-runtime").innerHTML = tv3Html + imgsHtml;
    document.querySelectorAll("#demo-runtime .gallery-card").forEach((el) => {
      el.addEventListener("click", () => openLightbox(el.dataset.url, el.dataset.cap));
    });
  }

  function stopDemoReplay() {
    if (state.demoTimer) {
      clearInterval(state.demoTimer);
      state.demoTimer = null;
      document.getElementById("demo-play-btn").textContent = "▶ Chạy Replay";
    }
  }

  function startDemoReplay() {
    stopDemoReplay();
    state.demoStep = 1;
    renderDemo();
    document.getElementById("demo-play-btn").textContent = "⏸ Đang chạy...";
    state.demoTimer = setInterval(() => {
      if (state.demoStep < 4) {
        state.demoStep += 1;
        renderDemo();
      } else {
        stopDemoReplay();
      }
    }, 1100);
  }

  function renderSamplesTable() {
    const q = document.getElementById("sample-search").value.trim().toLowerCase();
    const splitF = state.sampleSplitFilter;
    const labelF = document.getElementById("filter-label").value;

    const filtered = state.data.samples.filter((s) => {
      if (splitF !== "all" && s.split !== splitF) return false;
      if (labelF !== "all" && s.label !== labelF) return false;
      if (!q) return true;
      const inRun = s.tv3_runs.some((r) => (r.run_id || "").toLowerCase().includes(q));
      return (
        s.role.toLowerCase().includes(q) ||
        s.sample_id.toLowerCase().includes(q) ||
        s.variant.toLowerCase().includes(q) ||
        s.sha256.toLowerCase().includes(q) ||
        inRun
      );
    });

    document.getElementById("samples-count").textContent = `Đang hiển thị ${filtered.length} / ${state.data.samples.length} mẫu (bấm một dòng để xem chi tiết)`;

    const tbody = document.querySelector("#samples-table tbody");
    tbody.innerHTML = filtered
      .map(
        (s) => `
      <tr data-sid="${esc(s.sample_id)}" class="${state.selectedSampleId === s.sample_id ? "selected" : ""}">
        <td><strong>${esc(s.role)}</strong></td>
        <td><code>${esc(s.sample_id)}</code></td>
        <td>${esc(s.variant)}</td>
        <td><span class="pill pill-info">${esc(s.split)}</span></td>
        <td><span class="pill ${s.label === "positive" ? "pill-warn" : "pill-muted"}">${esc(s.label)}</span></td>
        <td>${outcomePill(s.d0)}</td>
        <td>${outcomePill(s.static_only)}</td>
        <td><span class="pill ${s.tv3_runs.length === 3 ? "pill-ok" : "pill-warn"}">${s.tv3_runs.length}/3</span></td>
      </tr>`
      )
      .join("");

    tbody.querySelectorAll("tr").forEach((tr) => {
      tr.addEventListener("click", () => {
        state.selectedSampleId = tr.dataset.sid;
        renderSamplesTable();
        renderSampleDetail(state.data.samples.find((x) => x.sample_id === state.selectedSampleId));
      });
    });
  }

  function renderSampleDetail(s) {
    const panel = document.getElementById("sample-detail");
    if (!s) {
      panel.innerHTML = '<div class="empty-state">Chọn một mẫu để xem chi tiết.</div>';
      return;
    }

    let chainHtml = '<p class="muted">Mẫu thuộc tập test/diagnostic (chưa xuất d1-input-dev).</p>';
    if (s.static_chain && s.static_chain.values) {
      const keys = [
        "export_names_enumerated",
        "export_name_to_hash",
        "hash_to_compare",
        "compare_to_name_selection",
        "selection_to_resolve",
        "resolve_to_pointer_use",
      ];
      chainHtml = `<div class="chain-grid">${keys
        .map((k) => {
          const val = s.static_chain.values[k];
          return `<div class="chain-item"><span>${esc(k)}</span><strong>${val ?? "null"}</strong></div>`;
        })
        .join("")}</div>`;
    }

    const tv3RowsHtml = s.tv3_runs.length
      ? `<table class="data-table"><thead><tr><th>Batch</th><th>Run ID</th><th>PID</th><th>Events</th><th>API Res</th></tr></thead><tbody>${s.tv3_runs
          .map(
            (r) =>
              `<tr><td>${esc(r.batch_id)}</td><td><code>${esc(r.run_id)}</code></td><td>${esc(r.pid)}</td><td>${esc(r.event_count)}</td><td><span class="pill pill-warn">${esc(r.api_resolution_status)}</span></td></tr>`
          )
          .join("")}</tbody></table>`
      : '<p class="muted">Chưa có bản ghi TV3.</p>';

    const imgHtml = s.related_images.length
      ? `<div class="gallery-grid" style="grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));">${s.related_images
          .map(
            (im) =>
              `<div class="gallery-card" data-url="${esc(im.url)}" data-cap="${esc(im.path)}"><img src="${esc(im.url)}" alt="${esc(im.name)}" style="height:80px" /><div class="gallery-meta"><div class="g-name">${esc(im.name)}</div></div></div>`
          )
          .join("")}</div>`
      : '<p class="muted">Không có ảnh riêng theo mã mẫu này.</p>';

    panel.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
        <h2 style="margin:0">${esc(s.role)} · <code>${esc(s.sample_id)}</code></h2>
        <span class="pill ${s.label === "positive" ? "pill-warn" : "pill-muted"}">${esc(s.label)}</span>
      </div>
      <div class="detail-section">
        <h3>Thông tin Manifest</h3>
        <div class="kv-grid">
          <div class="kv-key">Biến thể</div><div class="kv-val">${esc(s.variant)} (${esc(s.technique_label)})</div>
          <div class="kv-key">Tập đánh giá</div><div class="kv-val"><code>${esc(s.split)}</code> · nhóm <code>${esc(s.group)}</code></div>
          <div class="kv-key">SHA-256</div><div class="kv-val"><code>${esc(s.sha256)}</code><button class="btn-copy" id="copy-sha-btn" type="button" data-sha="${esc(s.sha256)}">Copy</button></div>
          <div class="kv-key">Compiler</div><div class="kv-val">${esc(s.compiler)} (${esc(s.architecture)})</div>
          <div class="kv-key">Handoff ZIP</div><div class="kv-val"><code>${esc(s.handoff_path)}</code></div>
        </div>
      </div>
      <div class="detail-section">
        <h3>Kết quả Detector Tĩnh (TV2)</h3>
        <div class="kv-grid">
          <div class="kv-key">D0</div><div class="kv-val">${outcomePill(s.d0)} ${esc(s.d0?.reason || "")} ${s.d0?.evidence ? `<br><code>${esc(s.d0.evidence)}</code>` : ""}</div>
          <div class="kv-key">STATIC-ONLY</div><div class="kv-val">${outcomePill(s.static_only)} ${esc(s.static_only?.reason || "")} ${s.static_only?.evidence ? `<br><code>${esc(s.static_only.evidence)}</code>` : ""}</div>
        </div>
      </div>
      <div class="detail-section">
        <h3>Chuỗi quan hệ 6 bước (Static Dev)</h3>
        ${chainHtml}
      </div>
      <div class="detail-section">
        <h3>Telemetry TV3 (PR #8 · ${s.tv3_runs.length} lượt)</h3>
        ${tv3RowsHtml}
      </div>
      <div class="detail-section">
        <h3>Ảnh minh chứng liên quan</h3>
        ${imgHtml}
      </div>
    `;

    panel.querySelectorAll(".gallery-card").forEach((el) => {
      el.addEventListener("click", () => openLightbox(el.dataset.url, el.dataset.cap));
    });
    const copyBtn = panel.querySelector("#copy-sha-btn");
    if (copyBtn) {
      copyBtn.addEventListener("click", () => {
        navigator.clipboard?.writeText(copyBtn.dataset.sha);
        copyBtn.textContent = "Đã copy!";
        setTimeout(() => (copyBtn.textContent = "Copy"), 1200);
      });
    }
  }

  function renderTv3Tab() {
    const batch = document.getElementById("tv3-filter-batch").value;
    const q = document.getElementById("tv3-search").value.trim().toLowerCase();
    const rows = state.data.tv3_common_runs.filter((r) => {
      if (batch !== "all" && r.batch_id !== batch) return false;
      if (!q) return true;
      return (
        (r.sample_id || "").toLowerCase().includes(q) ||
        (r.run_id || "").toLowerCase().includes(q) ||
        (r.pid || "").toLowerCase().includes(q)
      );
    });
    document.querySelector("#tv3-table tbody").innerHTML = rows
      .map(
        (r) => `
      <tr>
        <td><code>${esc(r.batch_id)}</code></td>
        <td><strong>${esc(r.sample_id)}</strong></td>
        <td><code>${esc(r.run_id)}</code></td>
        <td>${esc(r.pid)}</td>
        <td><span class="pill ${r.run_status === "exit_zero" ? "pill-ok" : "pill-warn"}">${esc(r.run_status)}</span></td>
        <td>${esc(r.marker_created)}</td>
        <td>${esc(r.event_count)}</td>
        <td><span class="pill pill-ok">${esc(r.collector_status)}</span></td>
        <td><span class="pill pill-warn">${esc(r.api_resolution_status)}</span></td>
      </tr>`
      )
      .join("");

    document.querySelector("#debug-table tbody").innerHTML = state.data.debug_references
      .map(
        (d) => `
      <tr>
        <td><strong>${esc(d.sample_id)}</strong></td>
        <td>${esc(d.debug_pid)}</td>
        <td><code>${esc(d.api)}</code></td>
        <td>${esc(d.module)}</td>
        <td><code>${esc(d.module_base)}</code></td>
        <td><code>${esc(d.returned_address)}</code></td>
        <td><code>${esc(d.rva)}</code></td>
        <td><span class="pill pill-warn">${esc(d.binary_sha256_vm)}</span></td>
      </tr>`
      )
      .join("");
  }

  function renderGallery() {
    const ownerF = document.getElementById("gallery-filter-owner").value;
    const imgs = state.data.gallery.filter((g) => ownerF === "all" || g.owner === ownerF);
    const grid = document.getElementById("gallery-grid");
    grid.innerHTML = imgs
      .map(
        (im) => `
      <div class="gallery-card" data-url="${esc(im.url)}" data-cap="${esc(im.path)}">
        <img src="${esc(im.url)}" alt="${esc(im.name)}" loading="lazy" />
        <div class="gallery-meta">
          <div class="g-name">${esc(im.name)}</div>
          <div class="g-sub">${esc(im.owner)} · ${esc(im.task)}</div>
        </div>
      </div>`
      )
      .join("");
    grid.querySelectorAll(".gallery-card").forEach((el) => {
      el.addEventListener("click", () => openLightbox(el.dataset.url, el.dataset.cap));
    });
  }

  function openLightbox(url, caption) {
    document.getElementById("lightbox-img").src = url;
    document.getElementById("lightbox-caption").textContent = caption;
    document.getElementById("lightbox-modal").classList.add("open");
  }

  function closeLightbox() {
    document.getElementById("lightbox-modal").classList.remove("open");
  }

  async function loadDashboard() {
    const pill = document.getElementById("status-pill");
    pill.textContent = "Đang đồng bộ...";
    try {
      const res = await fetch("/api/dashboard");
      const data = await res.json();
      state.data = data;
      pill.textContent = `Live · ${data.summary.total_samples} mẫu · ${data.summary.tv3_common_runs} runs`;
      pill.className = "pill pill-ok";

      renderKpis(data);
      renderMetrics(data, state.activeSplit);
      renderDemo();
      if (!state.selectedSampleId && data.samples.length) {
        const p1 = data.samples.find((s) => s.role === "P1") || data.samples[0];
        state.selectedSampleId = p1.sample_id;
      }
      renderSamplesTable();
      renderSampleDetail(data.samples.find((x) => x.sample_id === state.selectedSampleId));
      renderTv3Tab();

      const ownerSel = document.getElementById("gallery-filter-owner");
      const owners = [...new Set(data.gallery.map((g) => g.owner))].sort();
      ownerSel.innerHTML =
        '<option value="all">Tất cả thành viên (' + data.gallery.length + " ảnh)</option>" +
        owners.map((o) => `<option value="${esc(o)}">${esc(o)}</option>`).join("");
      renderGallery();
    } catch (err) {
      pill.textContent = "Lỗi tải dữ liệu";
      pill.className = "pill pill-err";
      console.error(err);
    }
  }

  // Wire events
  document.querySelectorAll(".tab").forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
  });

  document.querySelectorAll("#demo-sample-selector .seg").forEach((btn) => {
    btn.addEventListener("click", () => {
      stopDemoReplay();
      state.demoRole = btn.dataset.demoRole;
      state.demoStep = 4;
      renderDemo();
    });
  });

  document.getElementById("demo-prev-btn").addEventListener("click", () => {
    stopDemoReplay();
    state.demoStep = Math.max(1, state.demoStep - 1);
    renderDemo();
  });

  document.getElementById("demo-next-btn").addEventListener("click", () => {
    stopDemoReplay();
    state.demoStep = Math.min(4, state.demoStep + 1);
    renderDemo();
  });

  document.getElementById("demo-all-btn").addEventListener("click", () => {
    stopDemoReplay();
    state.demoStep = 4;
    renderDemo();
  });

  document.getElementById("demo-play-btn").addEventListener("click", () => {
    if (state.demoTimer) stopDemoReplay();
    else startDemoReplay();
  });

  document.querySelectorAll("[data-jump-role]").forEach((btn) => {
    btn.addEventListener("click", () => jumpToRole(btn.dataset.jumpRole));
  });

  document.querySelectorAll("#split-selector .seg").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("#split-selector .seg").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.activeSplit = btn.dataset.split;
      if (state.data) renderMetrics(state.data, state.activeSplit);
    });
  });

  document.querySelectorAll("#chip-split .seg").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("#chip-split .seg").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.sampleSplitFilter = btn.dataset.val;
      renderSamplesTable();
    });
  });

  document.getElementById("clear-filters-btn").addEventListener("click", () => {
    document.getElementById("sample-search").value = "";
    document.getElementById("filter-label").value = "all";
    state.sampleSplitFilter = "all";
    document.querySelectorAll("#chip-split .seg").forEach((b) => b.classList.toggle("active", b.dataset.val === "all"));
    renderSamplesTable();
  });

  ["sample-search", "filter-label"].forEach((id) => {
    document.getElementById(id).addEventListener("input", renderSamplesTable);
  });
  ["tv3-filter-batch", "tv3-search"].forEach((id) => {
    document.getElementById(id).addEventListener("input", renderTv3Tab);
  });
  document.getElementById("gallery-filter-owner").addEventListener("change", renderGallery);
  document.getElementById("refresh-btn").addEventListener("click", loadDashboard);
  document.getElementById("lightbox-close").addEventListener("click", closeLightbox);
  document.getElementById("lightbox-close-btn").addEventListener("click", closeLightbox);
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeLightbox();
  });

  loadDashboard();
})();

