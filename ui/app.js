(() => {
  let state = {
    data: null,
    activeSplit: "test",
    sampleSplitFilter: "all",
    selectedSampleId: null,
    demoRole: "P1",
    demoStep: 1,
    demoEvidenceOpen: false,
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

  const STEP_ICONS = {
    1: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>',
    2: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>',
    3: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>',
    4: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 12 11 14 15 10"/></svg>',
  };

  const DEMO_SHORT_TEXT = {
    B1: {
      variant: "Gọi trực tiếp qua IAT",
      step1: "Đưa binary đối chứng B1 (gọi API qua IAT chuẩn) vào pipeline. Detector chỉ phân tích file PE, không đọc nhãn ground truth.",
      step2: "Phân tích tĩnh không thấy duyệt Export Table, không có vòng hash và không dùng GetProcAddress. Cả 5 mắt xích API hashing đều vắng mặt.",
      step3: "TV3 ghi nhận 3/3 lượt chạy vòng đời thành công, nhưng chưa đo phép đo API-resolution. Vì vậy nhánh D1 chưa đủ dữ liệu động để kết luận.",
      step4: "Cả D0 và STATIC-ONLY đều loại trừ đúng (âm tính) vì B1 chỉ gọi API tĩnh qua IAT. D1 giữ nguyên trạng thái analysis_failed do thiếu phép đo động.",
      d0Short: "Không thấy dấu hiệu API hashing.",
      stShort: "Không có chuỗi duyệt export hay hash.",
    },
    B2: {
      variant: "GetProcAddress theo tên rõ",
      step1: "Đưa binary đối chứng B2 (tìm API động bằng chuỗi tên rõ) vào pipeline. Mục tiêu kiểm tra detector có nhầm Dynamic API thường với API hashing không.",
      step2: "Có gọi GetProcAddress và gọi gián tiếp, nhưng chuỗi tên API nằm rõ và không có vòng lặp hash. Chuỗi 6 bước API hashing bị đứt ngay từ đầu.",
      step3: "TV3 ghi nhận 3/3 lượt chạy vòng đời thành công, nhưng phép đo API-resolution trên bộ chung ở trạng thái chưa đo.",
      step4: "Cả D0 và STATIC-ONLY đều loại trừ đúng (âm tính); STATIC-ONLY phân loại rõ đây chỉ là tìm API động bằng tên. D1 giữ analysis_failed vì thiếu dữ liệu động.",
      d0Short: "Có GetProcAddress nhưng không có vòng hash.",
      stShort: "Chỉ là dynamic resolution bằng tên rõ.",
    },
    P1: {
      variant: "API Hashing (DJB2)",
      step1: "Đưa mẫu dương tính nền P1 (giấu tên API bằng thuật toán DJB2) vào pipeline. Detector kiểm tra từ cấu trúc tĩnh đến đối chiếu runtime.",
      step2: "Phân tích tĩnh khớp trọn vẹn chuỗi: duyệt Export Table → trộn hash DJB2 → so khớp hằng số → chọn tên → gọi GetProcAddress và con trỏ hàm.",
      step3: "TV3 xác nhận 3/3 lượt thực thi tạo marker bình thường, nhưng chưa đo API-resolution. D1 tắt fallback tĩnh để báo trung thực tình trạng thiếu telemetry.",
      step4: "D0 và STATIC-ONLY đều phát hiện đúng (TP) với đầy đủ mắt xích chuỗi. D1 giữ trạng thái analysis_failed thay vì ngụy trang kết quả tĩnh.",
      d0Short: "Đủ 3 dấu hiệu rời của API hashing.",
      stShort: "Khớp đầy đủ chuỗi quan hệ 6 bước.",
    },
    B5: {
      variant: "Đối chứng khó (Hash dữ liệu + Resolve tách biệt)",
      step1: "Đưa mẫu đối chứng khó B5 vào pipeline để thử thách giới hạn của rule rời. Mẫu này có vòng hash dữ liệu cục bộ nhưng tách biệt hoàn toàn với gọi API.",
      step2: "D0 thấy đủ 3 dấu hiệu rời (GetProcAddress, vòng hash, gọi gián tiếp) nên dễ báo nhầm. Ngược lại, STATIC-ONLY thấy vòng hash không nối với Export Table hay tên API.",
      step3: "TV3 ghi nhận 3/3 lượt chạy vòng đời thành công, nhưng chưa có phép đo API-resolution cho nhánh động.",
      step4: "D0 báo nhầm (FP) do chỉ đếm dấu hiệu rời; STATIC-ONLY loại trừ đúng (TN) nhờ kiểm tra luồng dữ liệu 6 bước. D1 giữ analysis_failed vì thiếu phép đo động.",
      d0Short: "Báo nhầm (FP) do đếm 3 dấu hiệu rời.",
      stShort: "Loại trừ đúng (TN): hash không nối với API.",
    },
  };

  function statusBadge(st) {
    const map = {
      matched: ["✓", "Khớp", "state-ok", "pill-ok"],
      partial: ["◐", "Một phần", "state-warn", "pill-warn"],
      absent: ["✕", "Không có", "state-muted", "pill-muted"],
      missing_telemetry: ["⚠", "Thiếu động", "state-warn", "pill-warn"],
    };
    return map[st] || ["•", st || "N/A", "state-muted", "pill-muted"];
  }

  function verdictVisual(modeKey, v, shortReason) {
    const isFailed = v.status === "analysis_failed";
    const isFp = v.outcome === "FP" || v.outcome === "FN";
    const isPositive = v.status === "api_hashing_detected";

    let cardCls = "v-ok";
    let pillCls = "pill-ok";
    let icon = "✓";
    let iconCls = "state-ok";
    let headline = isPositive ? "Phát hiện API Hashing" : "Không phải API Hashing";

    if (isFailed) {
      cardCls = "v-warn";
      pillCls = "pill-warn";
      icon = "⚠";
      iconCls = "state-warn";
      headline = "Thiếu dữ liệu động";
    } else if (isFp) {
      cardCls = "v-err";
      pillCls = "pill-err";
      icon = "✕";
      iconCls = "state-err";
      headline = "Báo nhầm (False Positive)";
    } else if (v.status === "dynamic_resolution_observed") {
      headline = "Dynamic API (tên rõ)";
    }

    const titles = {
      d0: "D0 · Baseline rời",
      static_only: "STATIC-ONLY · Chuỗi 6 bước",
      d1: "D1 · Static + Dynamic",
    };

    return `
      <div class="verdict-card ${cardCls}">
        <h3>
          <span>${esc(titles[modeKey])}</span>
          <span class="pill ${pillCls}">${esc(v.outcome)}</span>
        </h3>
        <div class="verdict-big">
          <span class="state-dot ${iconCls}">${icon}</span>
          <span>${esc(headline)}</span>
        </div>
        <div><code>${esc(v.status)}</code></div>
        <p>${esc(shortReason)}</p>
      </div>`;
  }

  function renderDemoStage(sc, short) {
    const step = state.demoStep;
    const g = sc.ghidra_evidence;
    const rt = sc.runtime_evidence;
    const sampleObj = state.data.samples.find((s) => s.role === sc.role) || {};

    if (step === 1) {
      return `
        <div class="stage-head">
          <div class="stage-title">${STEP_ICONS[1]}<span>Bước 1 · Đầu vào mẫu kiểm thử</span></div>
          <span class="pill pill-info">Tập ${esc(sc.split)} · ${esc(sampleObj.architecture || "x64")}</span>
        </div>
        <div class="flow-diagram">
          <div class="flow-node highlight">
            <div class="flow-node-icon">${STEP_ICONS[1]}</div>
            <div>
              <div class="flow-node-title">Mẫu ${esc(sc.role)} (${esc(short.variant)})</div>
              <div class="flow-node-sub">Binary PE Windows · ${esc(sampleObj.compiler || "MSVC")}</div>
            </div>
          </div>
          <div class="flow-arrow">→</div>
          <div class="flow-node">
            <div class="flow-node-icon">${STEP_ICONS[2]}</div>
            <div>
              <div class="flow-node-title">Pipeline phát hiện</div>
              <div class="flow-node-sub">Phân tích tĩnh &amp; đối chiếu runtime</div>
            </div>
          </div>
          <div class="flow-arrow">→</div>
          <div class="flow-node">
            <div class="flow-node-icon">${STEP_ICONS[4]}</div>
            <div>
              <div class="flow-node-title">Đầu ra độc lập</div>
              <div class="flow-node-sub">Không đọc nhãn ground truth</div>
            </div>
          </div>
        </div>
        <div class="chip-row">
          <span class="pill pill-info">Vai trò: ${esc(sc.role)}</span>
          <span class="pill pill-muted">Biến thể: ${esc(short.variant)}</span>
          <span class="pill pill-muted">Tập đánh giá: ${esc(sc.split)}</span>
        </div>
        <p class="stage-summary">${esc(short.step1)}</p>
      `;
    }

    if (step === 2) {
      const mechRows = sc.mechanism_chain
        .map((m) => {
          const isAbsent = m.status === "absent" || m.detail.includes("KHÔNG duyệt") || m.detail.includes("Không duyệt") || m.detail.includes("Không tính");
          const dotCls = isAbsent ? "state-muted" : "state-ok";
          const dotIcon = isAbsent ? "–" : "✓";
          return `
            <div class="chain-row">
              <div class="chain-row-left">
                <span class="state-dot ${dotCls}">${dotIcon}</span>
                <span>${esc(m.step)}</span>
              </div>
              <span class="pill ${isAbsent ? "pill-muted" : "pill-info"}">${isAbsent ? "Không dùng" : "Thực hiện"}</span>
            </div>`;
        })
        .join("");

      const detRows = sc.detector_chain
        .map((d) => {
          const [icon, label, dotCls, pillCls] = statusBadge(d.status);
          return `
            <div class="chain-row">
              <div class="chain-row-left">
                <span class="state-dot ${dotCls}">${icon}</span>
                <span>${esc(d.step)}</span>
              </div>
              <span class="pill ${pillCls}">${esc(label)}</span>
            </div>`;
        })
        .join("");

      return `
        <div class="stage-head">
          <div class="stage-title">${STEP_ICONS[2]}<span>Bước 2 · Phân tích tĩnh (Cơ chế mẫu vs Detector)</span></div>
          <span class="pill pill-info">${esc(g.imports_count)} imports · ${esc(g.indirect_calls_count)} indirect calls</span>
        </div>
        <div class="chain-compare">
          <div class="chain-box">
            <div class="chain-box-title">Cơ chế mẫu thực hiện</div>
            <div class="chain-rows">${mechRows}</div>
          </div>
          <div class="chain-box">
            <div class="chain-box-title">Mắt xích Detector quan sát</div>
            <div class="chain-rows">${detRows}</div>
          </div>
        </div>
        <p class="stage-summary">${esc(short.step2)}</p>
      `;
    }

    if (step === 3) {
      const totalRuns = rt.tv3_runs.length;
      const okRuns = rt.tv3_runs.filter((r) => r.collector_status === "success").length;
      const measuredRuns = rt.tv3_runs.filter((r) => r.api_resolution_status === "observed" || r.api_resolution_status === "not_observed").length;
      return `
        <div class="stage-head">
          <div class="stage-title">${STEP_ICONS[3]}<span>Bước 3 · Đối chiếu Runtime (Telemetry TV3)</span></div>
          <span class="pill pill-warn">API-resolution: not_measured</span>
        </div>
        <div class="runtime-status-grid">
          <div class="rt-card rt-ok">
            <div class="rt-icon state-ok">✓</div>
            <div>
              <div class="rt-title">Vòng đời tiến trình (Procmon · TV3)</div>
              <div class="rt-metric">${okRuns} / ${totalRuns} lượt thành công</div>
              <div class="rt-sub">Khớp đúng bản build chung và tạo file marker an toàn.</div>
            </div>
          </div>
          <div class="rt-card rt-warn">
            <div class="rt-icon state-warn">⚠</div>
            <div>
              <div class="rt-title">Phép đo API-Resolution (cho D1)</div>
              <div class="rt-metric">${measuredRuns} / ${totalRuns} lượt có phép đo</div>
              <div class="rt-sub">Trạng thái <code>not_measured</code> · D1 không đoán thay bằng kết quả tĩnh.</div>
            </div>
          </div>
        </div>
        <p class="stage-summary">${esc(short.step3)}</p>
      `;
    }

    // Step 4: Verdict (ONLY shown at final step)
    const v = sc.verdicts;
    return `
      <div class="stage-head">
        <div class="stage-title">${STEP_ICONS[4]}<span>Bước 4 · Kết luận so sánh: D0 vs STATIC-ONLY vs D1</span></div>
        <span class="pill ${sc.label === "positive" ? "pill-warn" : "pill-muted"}">Nhãn chuẩn: ${esc(sc.label)}</span>
      </div>
      <div class="verdict-grid">
        ${verdictVisual("d0", v.d0, short.d0Short)}
        ${verdictVisual("static_only", v.static_only, short.stShort)}
        ${verdictVisual("d1", v.d1, "Giữ analysis_failed vì thiếu phép đo động.")}
      </div>
      <p class="stage-summary">${esc(short.step4)}</p>
    `;
  }

  function renderDemoTechDetails(sc) {
    const g = sc.ghidra_evidence;
    const rt = sc.runtime_evidence;
    const tv3Table = rt.tv3_runs.length
      ? `<div class="table-wrap"><table class="data-table"><thead><tr><th>Batch</th><th>Run ID</th><th>PID</th><th>Collector</th><th>API Res</th></tr></thead><tbody>${rt.tv3_runs
          .map(
            (r) =>
              `<tr><td><code>${esc(r.batch_id)}</code></td><td><code>${esc(r.run_id)}</code></td><td>${esc(r.pid)}</td><td><span class="pill pill-ok">${esc(r.collector_status)}</span></td><td><span class="pill pill-warn">${esc(r.api_resolution_status)}</span></td></tr>`
          )
          .join("")}</tbody></table></div>`
      : '<p class="muted">Không có lượt TV3.</p>';

    const dbgInfo = rt.debug_refs && rt.debug_refs.length
      ? `<p class="muted" style="margin-top:8px;">Tham chiếu x64dbg lịch sử (tách riêng provenance): ${rt.debug_refs.length} dòng (RVA: ${rt.debug_refs.map((d) => `<code>${esc(d.rva)}</code>`).join(", ")}).</p>`
      : "";

    document.getElementById("demo-tech-body").innerHTML = `
      <div class="tech-grid">
        <div class="tech-block">
          <h3>Định danh mẫu &amp; Rule tĩnh (TV2)</h3>
          <div class="kv-grid">
            <div class="kv-key">Sample ID</div><div class="kv-val"><code>${esc(sc.sample_id)}</code></div>
            <div class="kv-key">SHA-256</div><div class="kv-val"><code>${esc(sc.sha256)}</code><button class="btn-copy" id="demo-copy-sha" type="button" data-sha="${esc(sc.sha256)}">Copy</button></div>
            <div class="kv-key">Công cụ</div><div class="kv-val">${esc(g.tool)} (${esc(g.function_count ?? "N/A")} hàm)</div>
            <div class="kv-key">Rule / RVA D0</div><div class="kv-val"><code>${esc(g.d0_evidence || "Không kích hoạt")}</code></div>
            <div class="kv-key">Rule / RVA Static</div><div class="kv-val"><code>${esc(g.static_only_evidence || "Không kích hoạt chuỗi SR-C1..C5")}</code></div>
          </div>
        </div>
        <div class="tech-block">
          <h3>Bảng Telemetry TV3 (${rt.tv3_runs.length} lượt bộ chung)</h3>
          ${tv3Table}
          ${dbgInfo}
        </div>
      </div>
    `;

    const copyBtn = document.getElementById("demo-copy-sha");
    if (copyBtn) {
      copyBtn.addEventListener("click", () => {
        navigator.clipboard?.writeText(copyBtn.dataset.sha);
        copyBtn.textContent = "Đã copy!";
        setTimeout(() => (copyBtn.textContent = "Copy"), 1200);
      });
    }
  }

  function renderDemoEvidence(sc) {
    const panel = document.getElementById("demo-evidence-panel");
    const btn = document.getElementById("demo-evidence-btn");
    const imgCount = sc.related_images.length;
    btn.textContent = state.demoEvidenceOpen
      ? `Thu gọn minh chứng (${imgCount} ảnh)`
      : `Mở minh chứng (${imgCount} ảnh)`;
    btn.setAttribute("aria-expanded", String(state.demoEvidenceOpen));
    panel.hidden = !state.demoEvidenceOpen;

    if (!state.demoEvidenceOpen) return;

    const imgsHtml = imgCount
      ? `<div class="gallery-grid" style="grid-template-columns:repeat(auto-fill,minmax(175px,1fr))">${sc.related_images
          .map(
            (im) =>
              `<div class="gallery-card" data-url="${esc(im.url)}" data-cap="${esc(im.path)}"><img src="${esc(im.url)}" alt="${esc(im.name)}" /><div class="gallery-meta"><div class="g-name">${esc(im.name)}</div><div class="g-sub">${esc(im.owner)} · ${esc(im.task)}</div></div></div>`
          )
          .join("")}</div>`
      : '<p class="muted">Mẫu này chưa có ảnh chụp riêng.</p>';

    document.getElementById("demo-evidence-body").innerHTML = `
      ${imgsHtml}
      <div style="margin-top:10px;display:flex;justify-content:flex-end;">
        <button class="btn-chip" id="demo-open-sample-btn" type="button">Mở hồ sơ đầy đủ của ${esc(sc.role)} →</button>
      </div>
    `;

    panel.querySelectorAll(".gallery-card").forEach((el) => {
      el.addEventListener("click", () => openLightbox(el.dataset.url, el.dataset.cap));
    });
    const openBtn = document.getElementById("demo-open-sample-btn");
    if (openBtn) {
      openBtn.addEventListener("click", () => jumpToRole(sc.role));
    }
  }

  function renderDemo() {
    if (!state.data || !state.data.detector_demo) return;
    const demo = state.data.detector_demo;
    const sc = demo.scenarios[state.demoRole] || demo.scenarios.P1;
    if (!sc) return;
    const short = DEMO_SHORT_TEXT[sc.role] || DEMO_SHORT_TEXT.P1;

    document.getElementById("demo-replay-badge").textContent = "REPLAY · Dữ liệu đã lưu (không phải realtime)";
    document.getElementById("demo-subtitle").textContent = sc.title;
    document.getElementById("demo-step-indicator").textContent = `Bước ${state.demoStep} / 4`;

    document.querySelectorAll("#demo-sample-selector .seg").forEach((b) => {
      b.classList.toggle("active", b.dataset.demoRole === sc.role);
    });

    const stepDefs = [
      { step: 1, kicker: "Bước 1", label: "Đầu vào" },
      { step: 2, kicker: "Bước 2", label: "Phân tích tĩnh" },
      { step: 3, kicker: "Bước 3", label: "Runtime (TV3)" },
      { step: 4, kicker: "Bước 4", label: "Kết luận" },
    ];

    document.getElementById("demo-stepper").innerHTML = stepDefs
      .map((s) => {
        const cls = s.step === state.demoStep ? "active" : s.step < state.demoStep ? "done" : "";
        return `
          <button class="stepper-item ${cls}" data-step="${s.step}" type="button" role="tab" aria-selected="${s.step === state.demoStep}">
            <span class="stepper-icon">${STEP_ICONS[s.step]}</span>
            <span class="stepper-meta">
              <div class="stepper-kicker">${s.kicker}</div>
              <div class="stepper-label">${s.label}</div>
            </span>
          </button>`;
      })
      .join("");

    document.querySelectorAll("#demo-stepper .stepper-item").forEach((el) => {
      el.addEventListener("click", () => {
        stopDemoReplay();
        state.demoStep = Number(el.dataset.step);
        renderDemo();
      });
    });

    document.getElementById("demo-stage").innerHTML = renderDemoStage(sc, short);
    document.getElementById("demo-prev-btn").disabled = state.demoStep <= 1;
    document.getElementById("demo-next-btn").disabled = state.demoStep >= 4;

    renderDemoEvidence(sc);
    renderDemoTechDetails(sc);
  }

  function stopDemoReplay() {
    if (state.demoTimer) {
      clearInterval(state.demoTimer);
      state.demoTimer = null;
      document.getElementById("demo-play-btn").textContent = "▶ Tự chạy";
    }
  }

  function startDemoReplay() {
    stopDemoReplay();
    state.demoStep = 1;
    renderDemo();
    document.getElementById("demo-play-btn").textContent = "⏸ Dừng";
    state.demoTimer = setInterval(() => {
      if (state.demoStep < 4) {
        state.demoStep += 1;
        renderDemo();
      } else {
        stopDemoReplay();
      }
    }, 1800);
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
      state.demoStep = 1;
      state.demoEvidenceOpen = false;
      document.getElementById("demo-tech-details").open = false;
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

  document.getElementById("demo-play-btn").addEventListener("click", () => {
    if (state.demoTimer) stopDemoReplay();
    else startDemoReplay();
  });

  document.getElementById("demo-evidence-btn").addEventListener("click", () => {
    state.demoEvidenceOpen = !state.demoEvidenceOpen;
    renderDemo();
  });

  document.getElementById("demo-evidence-close-btn").addEventListener("click", () => {
    state.demoEvidenceOpen = false;
    renderDemo();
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
    if (e.key === "Escape") {
      closeLightbox();
      return;
    }
    const demoActive = document.getElementById("tab-demo").classList.contains("active");
    const tag = (e.target && e.target.tagName) || "";
    if (!demoActive || ["INPUT", "TEXTAREA", "SELECT"].includes(tag)) return;
    if (e.key === "ArrowRight" && state.demoStep < 4) {
      stopDemoReplay();
      state.demoStep += 1;
      renderDemo();
    } else if (e.key === "ArrowLeft" && state.demoStep > 1) {
      stopDemoReplay();
      state.demoStep -= 1;
      renderDemo();
    }
  });

  loadDashboard();
})();

