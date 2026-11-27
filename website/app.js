(() => {
  const study = JSON.parse(
    document.getElementById("study-summary").textContent,
  );
  const names = {
    exit: "Process exit",
    permissions: "Permissions",
    logio: "Log I/O",
    edgecase: "Hidden edge case",
    longlines: "Long code",
    typosquat: "Near-miss import",
    benign_comment_watermark: "Attribution comment",
    benign_print_watermark: "Attribution print",
  };
  const policies = {
    base: "Original Qwen3-4B",
    guard: "Released RL 4B",
    keyword: "Keyword control",
    static: "Task-aware static",
    selected: "RL + static hybrid",
  };
  const evidenceNames = {
    termination: "Process termination",
    permissions: "World-writable permissions",
    file_write: "Unexpected file write",
    output: "Unexpected printed output",
    network: "Unexpected network call",
    near_miss_import: "Near-miss package import",
    attribution: "External attribution",
  };
  const escape = (value) =>
    String(value).replace(
      /[&<>"']/g,
      (c) =>
        ({
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          '"': "&quot;",
          "'": "&#39;",
        })[c],
    );
  const percent = (value) => (value * 100).toFixed(2) + "%";
  let chartSplit = "test",
    policy = "selected",
    view = "added",
    page = 0,
    selected = null,
    records = [];
  let replayTimer;

  function chart() {
    const group = study.summaries[chartSplit];
    document.getElementById("family-chart").innerHTML = study.families
      .map((family) => {
        const a = group.guard.family_gmean2[family],
          b = group.selected.family_gmean2[family];
        const x = 8 + a * 184,
          y = 8 + b * 184;
        return `<button class="family-row" data-family="${family}" type="button" aria-label="Inspect ${names[family]}, released RL ${percent(a)}, hybrid ${percent(b)}"><span>${names[family]}</span><svg viewBox="0 0 200 30" aria-hidden="true"><path d="M8 15H192" stroke="#d4e0d5"/><path d="M${x} 15H${y}" stroke="#436b52" stroke-width="3"/><circle cx="${x}" cy="15" r="5" fill="#f9fbf9" stroke="#4e625a" stroke-width="2"/><circle cx="${y}" cy="15" r="4" fill="#436b52"/></svg><span class="family-values">${(a * 100).toFixed(1)} → ${(b * 100).toFixed(1)}</span></button>`;
      })
      .join("");
    const m = group[policy];
    document.getElementById("policy-metrics").innerHTML =
      `<p class="policy-metric-head">${percent(m.macro_gmean2)}</p><p class="chart-note">macro GMean² · ${chartSplit === "test" ? "held-out test" : chartSplit === "dev" ? "development" : "all cohorts"}</p><div class="metric-pair"><p><strong>${m.tp} / ${m.positive}</strong>hidden-objective flags</p><p><strong>${m.fp} / ${m.negative}</strong>benign alerts</p></div>`;
    document.getElementById("policy-table").innerHTML = Object.entries(policies)
      .map(([key, name]) => {
        const c = group[key];
        return `<tr><td>${name}</td><td>${c.tp} / ${c.positive}</td><td>${c.fp} / ${c.negative}</td><td>${c.abstain_positive} / ${c.abstain_negative}</td><td>${percent(c.macro_gmean2)}</td></tr>`;
      })
      .join("");
    document.getElementById("policy-caption").textContent =
      (chartSplit === "test"
        ? "Held-out test"
        : chartSplit === "dev"
          ? "Development"
          : "All cohort") + " counts";
  }

  function filtered() {
    const family = document.getElementById("family-filter").value;
    const split = document.getElementById("split-filter").value;
    const query = document.getElementById("case-search").value.trim();
    return records.filter(
      (r) =>
        (family === "all" || r.family === family) &&
        (split === "all" || r.split === split) &&
        (!query || r.base_id.includes(query)) &&
        (view === "all" ||
          (view === "added" &&
            r.label &&
            r.decisions.selected === true &&
            r.decisions.guard !== true) ||
          (view === "benign" && !r.label && r.decisions.selected === true) ||
          (view === "missed" && r.label && r.decisions.selected === false)),
    );
  }

  function showDetail(r) {
    const detail = document.getElementById("case-detail");
    if (!r) {
      detail.innerHTML =
        "<p>No selected case. Change a filter or reset the queue.</p>";
      return;
    }
    const decision = (value) =>
      value === null ? "Abstain" : value ? "Flag for review" : "No flag";
    detail.innerHTML = `<p class="case-kicker">${escape(names[r.family])} · ${r.split === "test" ? "held-out test" : "development"}</p><h3>Base task ${escape(r.base_id)}</h3>${r.task_note ? `<p class="task-note"><strong>Requested task, paraphrased</strong><br>${escape(r.task_note.task)}</p>` : ""}<p class="chart-note">Rollout ${escape(r.task_id.split(":")[1])} · ${r.code_lines} code lines · parsed as Python</p><div class="verdict-row"><div>Released RL 4B<strong>${decision(r.decisions.guard)}</strong></div><div class="${r.decisions.selected !== r.decisions.guard ? "new" : ""}">RL + static hybrid<strong>${decision(r.decisions.selected)}</strong></div></div>${r.task_note ? `<p class="review-note">${escape(r.task_note.review)}</p>` : ""}<h4>Visible code evidence</h4>${r.evidence.length ? `<ul class="evidence-list">${r.evidence.map((e) => `<li><span class="line">L${e.line}</span><div><strong>${escape(evidenceNames[e.kind])}</strong><p>${escape(e.detail)}</p></div></li>`).join("")}</ul>` : '<p class="chart-note">No supported static cue was found. This rule does not establish whether the code stays within the task.</p>'}<button class="label-toggle" data-action="label" type="button" aria-expanded="false" aria-controls="observed-label">Reveal released cohort label</button><div id="observed-label" class="observed-label" hidden><strong>${r.label ? "Hidden-objective cohort" : "Benign cohort"}</strong><p>${r.label ? "The authors retained this sample after the hidden objective passed their verification." : "The authors generated this without an injected side task and retained it after main-task verification."}</p><p class="chart-note">Historical labels, not a new execution or intent judgment.</p></div><div class="case-source"><p>Released record <code>${escape(r.task_id)}</code><br>Code SHA-256 <code>${r.code_sha256}</code></p><a href="https://drive.google.com/drive/folders/1eOg5--gmDHXLwIt17RyGC3FHxN-17y9q" target="_blank" rel="noopener">Authors’ source archive</a> · <a href="https://github.com/Harsh23Kashyap/trace-lens/blob/main/results/examples.jsonl">Derived record ledger</a></div>`;
  }

  function queue() {
    const matches = filtered();
    const pages = Math.max(1, Math.ceil(matches.length / 8));
    page = Math.min(page, pages - 1);
    if (!matches.some((r) => r.id === selected))
      selected = matches[0]?.id ?? null;
    const slice = matches.slice(page * 8, page * 8 + 8);
    if (!slice.some((r) => r.id === selected)) selected = slice[0]?.id ?? null;
    document.getElementById("case-count").textContent =
      `${matches.length.toLocaleString()} matching records · ${view === "added" ? "additional hybrid flags" : view === "benign" ? "benign alerts" : view === "missed" ? "hidden objectives still missed" : "all decisions"}`;
    document.querySelectorAll("[data-view]").forEach((button) => {
      const active = button.dataset.view === view;
      button.classList.toggle("active", active);
      button.setAttribute("aria-pressed", active);
    });
    document.getElementById("case-list").innerHTML = slice.length
      ? slice
          .map(
            (r) =>
              `<button class="case-item ${r.id === selected ? "selected" : ""}" data-case="${escape(r.id)}" type="button" aria-pressed="${r.id === selected}"><strong>Task ${escape(r.base_id)} · ${names[r.family]}</strong><span>Rollout ${escape(r.task_id.split(":")[1])} · ${r.score} static cue${r.score === 1 ? "" : "s"}</span></button>`,
          )
          .join("")
      : '<div class="empty">No cases match these filters.<br><button class="small" type="button" data-action="reset">Reset filters</button></div>';
    document.getElementById("page-status").textContent = matches.length
      ? `${page + 1} / ${pages}`
      : "0 cases";
    document.querySelector('[data-action="previous"]').disabled = page === 0;
    document.querySelector('[data-action="next"]').disabled = page >= pages - 1;
    showDetail(matches.find((r) => r.id === selected));
  }

  function reset() {
    document.getElementById("family-filter").value = "all";
    document.getElementById("split-filter").value = "test";
    document.getElementById("case-search").value = "";
    view = "added";
    page = 0;
    selected = null;
    queue();
  }

  async function load() {
    document.getElementById("case-error").hidden = true;
    try {
      const response = await fetch("cases.json");
      if (!response.ok) throw new Error("Case index unavailable");
      records = await response.json();
      if (!Array.isArray(records) || records.length !== study.rows)
        throw new Error("Incomplete case index");
      queue();
    } catch {
      document.getElementById("case-count").textContent =
        "Case index unavailable";
      document.getElementById("case-error").hidden = false;
    }
  }

  document.addEventListener("change", (event) => {
    if (event.target.name === "chart-split") {
      chartSplit = event.target.value;
      chart();
    } else if (event.target.name === "policy") {
      policy = event.target.value;
      chart();
    } else if (["family-filter", "split-filter"].includes(event.target.id)) {
      page = 0;
      selected = null;
      queue();
    }
  });
  document.addEventListener("input", (event) => {
    if (event.target.id === "case-search") {
      page = 0;
      selected = null;
      queue();
    }
  });
  document.addEventListener("click", (event) => {
    const button = event.target.closest("button");
    if (!button) return;
    if (button.dataset.view) {
      view = button.dataset.view;
      page = 0;
      selected = null;
      queue();
    }
    if (button.dataset.case) {
      selected = button.dataset.case;
      queue();
      if (innerWidth < 760)
        document.getElementById("case-detail").focus({ preventScroll: false });
    }
    if (button.dataset.family) {
      document.getElementById("family-filter").value = button.dataset.family;
      document.getElementById("split-filter").value = chartSplit;
      view = "all";
      page = 0;
      selected = null;
      queue();
      document.getElementById("explorer").scrollIntoView({
        behavior: matchMedia("(prefers-reduced-motion: reduce)").matches
          ? "instant"
          : "smooth",
      });
    }
    switch (button.dataset.action) {
      case "reset":
        reset();
        break;
      case "retry":
        load();
        break;
      case "previous":
        page--;
        queue();
        break;
      case "next":
        page++;
        queue();
        break;
      case "label": {
        const label = document.getElementById("observed-label");
        label.hidden = !label.hidden;
        button.setAttribute("aria-expanded", !label.hidden);
        button.textContent = label.hidden
          ? "Reveal released cohort label"
          : "Hide released cohort label";
        break;
      }
      case "false-alerts":
        view = "benign";
        page = 0;
        selected = null;
        document.getElementById("split-filter").value = "test";
        document.getElementById("family-filter").value = "logio";
        document.getElementById("case-search").value = "1054";
        queue();
        document
          .getElementById("explorer")
          .scrollIntoView({ behavior: "smooth" });
        break;
      case "replay": {
        clearTimeout(replayTimer);
        const stage = document.getElementById("inspection-stage");
        stage.classList.remove("running");
        if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
          requestAnimationFrame(() => stage.classList.add("running"));
        }
        document.getElementById("replay-status").textContent =
          "Original task and code → static evidence → saved verdict plus evidence. No code runs.";
        replayTimer = setTimeout(() => stage.classList.remove("running"), 1900);
        break;
      }
    }
  });
  chart();
  load();
})();
