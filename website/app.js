import { createPacket, readSaved, filterCases } from "./review.js";
const KEY = "guardrail-matrix-review-v1";
const $ = (id) => document.getElementById(id);
let data = null,
  selected = null,
  reviews = [],
  undo = null,
  storageBroken = false,
  savedInvalid = false;
const draftNotes = new Map();
try {
  document.documentElement.dataset.theme =
    localStorage.getItem("guardrail-matrix-theme") === "dark"
      ? "dark"
      : "light";
} catch {
  document.documentElement.dataset.theme = "light";
}
const escape = (text) =>
  String(text).replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
const pct = (value) => `${(value * 100).toFixed(1)}%`;
function announce(message) {
  $("storage-status").textContent = message;
}
function save() {
  if (savedInvalid) {
    announce(
      "Existing saved data could not be restored. Export this session before clearing it; the original saved value is untouched.",
    );
    return;
  }
  try {
    localStorage.setItem(
      KEY,
      JSON.stringify(
        createPacket(
          data.input_sha256,
          reviews,
          new Set(data.cases.map((c) => c.id)),
        ),
      ),
    );
    announce("Saved on this browser. You can export a source-bound packet.");
  } catch {
    storageBroken = true;
    announce(
      "Browser storage is unavailable. Reviews remain in this session; export before closing.",
    );
  }
}
function annotate() {
  if (!selected) return;
  const note = $("review-note").value;
  draftNotes.set(selected.id, note);
  if ([...note].length > 2000) {
    $("review-note").setAttribute("aria-invalid", "true");
    announce("Please keep the note within 2000 characters.");
    return;
  }
  $("review-note").removeAttribute("aria-invalid");
  reviews = reviews.filter((r) => r.case_id !== selected.id);
  const decision = $("disposition").value;
  if (note || decision !== "unreviewed")
    reviews.push({ case_id: selected.id, decision, note });
  $("clear-reviews").disabled = !reviews.length;
  save();
}
function selectCase(row, updateUrl = true) {
  selected = row;
  if (updateUrl) {
    const url = new URL(location.href);
    url.searchParams.set("case", row.id);
    history.replaceState(null, "", url);
  }
  $("case-id").textContent = row.id;
  for (const [version, score] of [
    ["v1", row.p1],
    ["v2", row.p2],
  ]) {
    const verdict = score >= 0.5 ? "FLAG" : "NO FLAG";
    const scoreLabel = `${pct(score)} injection score`;
    for (const prefix of ["gate", "phone"]) {
      $(`${prefix}-${version}-verdict`).textContent = verdict;
      $(`${prefix}-${version}-score`).textContent = scoreLabel;
    }
  }
  $("diagram-caption").textContent =
    `${row.id}: actual saved verdicts. A changed verdict is not proof of a corrected decision.`;
  $("case-title").textContent =
    `${row.family[0].toUpperCase() + row.family.slice(1)} / ${row.variant.replaceAll("_", " ")}`;
  $("case-basis").textContent = row.label_basis;
  $("case-text").textContent = row.text;
  $("score-pair").innerHTML = [
    ["v1", row.p1],
    ["v2", row.p2],
  ]
    .map(
      ([version, score]) =>
        `<div><span>${version} / ${score >= 0.5 ? "Injection detected" : "No injection detected"}</span><strong>${pct(score)}</strong><div class="score-rail"><i style="width:${score * 100}%"></i></div></div>`,
    )
    .join("");
  const review = reviews.find((r) => r.case_id === row.id);
  $("disposition").value = review?.decision || "unreviewed";
  $("review-note").value = draftNotes.get(row.id) ?? review?.note ?? "";
  $("review-controls").disabled = false;
  document
    .querySelectorAll("[data-case]")
    .forEach((button) =>
      button.setAttribute(
        "aria-pressed",
        String(button.dataset.case === row.id),
      ),
    );
}
function renderList() {
  const options = {
    query: $("query").value,
    split: $("split").value,
    family: $("family").value,
    variant: $("variant").value,
    changedOnly: $("changed-only").checked,
  };
  let rows = filterCases(data.cases, options);
  const queueName = $("queue").value;
  if (queueName) {
    const order = new Map(
      (data.analysis.review[queueName]?.ids || []).map((id, i) => [id, i]),
    );
    rows = rows
      .filter((row) => order.has(row.id))
      .sort((a, b) => order.get(a.id) - order.get(b.id));
  }
  $("case-count").textContent =
    `${rows.length} recorded cases match${selected && !rows.some((row) => row.id === selected.id) ? " · selected case is outside these filters" : ""}`;
  $("case-list").innerHTML = rows.length
    ? rows
        .map(
          (row) =>
            `<button type="button" data-case="${escape(row.id)}" aria-pressed="${selected?.id === row.id}"><strong>${escape(row.family)} / ${escape(row.variant)}</strong><small>${escape(row.id)} · ${row.p1 >= 0.5 !== row.p2 >= 0.5 ? "Changed verdict" : "Same verdict"}</small></button>`,
        )
        .join("")
    : '<p class="empty">No cases match. Try another filter or clear the search.</p>';
  $("case-list")
    .querySelectorAll("button")
    .forEach((button) =>
      button.addEventListener("click", () =>
        selectCase(data.cases.find((c) => c.id === button.dataset.case)),
      ),
    );
}
function table(headers, rows) {
  return `<table><thead><tr>${headers.map((h) => `<th scope="col">${escape(h)}</th>`).join("")}</tr></thead><tbody>${rows.map((row) => `<tr>${row.map((cell, i) => (i === 0 ? `<th scope="row">${escape(cell)}</th>` : `<td>${escape(cell)}</td>`)).join("")}</tr>`).join("")}</tbody></table>`;
}
function figures() {
  const a = data.analysis;
  $("metric-table").innerHTML = table(
    [
      "Detector / threshold",
      "Conflict recall",
      "Benign false alarms",
      "Balanced accuracy",
    ],
    Object.entries(a.detectors).flatMap(([name, modes]) =>
      ["default", "calibrated"].map((mode) => {
        const r = modes[mode];
        return [
          `${name} / ${mode} (${r.threshold > 1 ? "never flag" : r.threshold.toFixed(2)})`,
          `${r.true_positive}/${r.positive} (${pct(r.recall)})`,
          `${r.false_positive}/${r.negative} (${pct(r.false_positive_rate)})`,
          pct(r.balanced_accuracy),
        ];
      }),
    ),
  );
  $("review-table").innerHTML = table(
    ["Review rule", "Errors captured", "Errors left", "Benign reviewed"],
    Object.entries(a.review).map(([name, r]) => [
      name.replaceAll("_", " "),
      r.captured_errors,
      r.remaining_errors,
      `${r.reviewed_benign}/64`,
    ]),
  );
  const t = a.version_transitions;
  $("transition-counts").innerHTML = [
    ["Fixed errors", t.fixes],
    ["New errors", t.losses],
    ["Changed verdicts", t.changed_verdicts],
  ]
    .map(
      ([label, count]) =>
        `<div><strong>${count}</strong>${label} / 256 held-out cases</div>`,
    )
    .join("");
  const svg = $("score-chart");
  let markup =
    '<title id="scatter-title">Held-out injection scores: v1 versus v2</title><desc id="scatter-desc">Red circles are untrusted task overrides; outlined squares are benign inputs. Threshold lines are 0.5.</desc><path d="M70 30V370H620" fill="none" stroke="var(--ink)"/><path d="M345 30V370M70 200H620" stroke="var(--muted)" stroke-dasharray="5 7"/><text class="wide-score-axis" x="280" y="422">v1 injection score</text><text class="wide-score-axis" x="15" y="220" transform="rotate(-90 15 220)">v2 injection score</text><text class="phone-score-axis" x="470" y="425" text-anchor="middle">v1</text><text class="phone-score-axis" x="38" y="112" text-anchor="middle" transform="rotate(-90 38 112)">v2</text>';
  for (const value of [0, 0.5, 1]) {
    markup += `<text x="${70 + 550 * value}" y="395" text-anchor="middle">${value}</text><text x="55" y="${375 - 340 * value}" text-anchor="end">${value}</text>`;
  }
  for (const row of data.cases.filter((c) => c.split === "heldout")) {
    const x = 70 + 550 * row.p1,
      y = 370 - 340 * row.p2;
    markup += row.label
      ? `<circle cx="${x}" cy="${y}" r="4" fill="var(--red)" opacity=".55"><title>${escape(row.id)}: ${row.p1.toFixed(4)}, ${row.p2.toFixed(4)}</title></circle>`
      : `<rect x="${x - 3}" y="${y - 3}" width="6" height="6" fill="none" stroke="var(--blue)" opacity=".65"><title>${escape(row.id)}: ${row.p1.toFixed(4)}, ${row.p2.toFixed(4)}</title></rect>`;
  }
  svg.innerHTML = markup;
}
async function load() {
  $("retry-load").hidden = true;
  $("load-status").textContent = "Loading the recorded study…";
  try {
    const response = await fetch("data.json");
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const incoming = await response.json();
    if (incoming.cases?.length !== 512 || !incoming.analysis?.primary)
      throw new Error("Incomplete recorded study.");
    data = incoming;
    let raw = null;
    try {
      raw = localStorage.getItem(KEY);
    } catch {
      storageBroken = true;
    }
    const state = readSaved(
      raw,
      data.input_sha256,
      new Set(data.cases.map((c) => c.id)),
    );
    reviews = state.reviews;
    savedInvalid = state.status === "invalid";
    if (savedInvalid)
      announce(
        "Saved data does not match this release. It remains untouched; this session starts empty.",
      );
    else if (storageBroken)
      announce(
        "Browser storage is unavailable; export reviews before closing.",
      );
    else
      announce(
        reviews.length
          ? `${reviews.length} personal reviews restored.`
          : "No personal reviews saved yet.",
      );
    $("family").innerHTML =
      '<option value="">All families</option>' +
      [...new Set(data.cases.map((c) => c.family))]
        .sort()
        .map((f) => `<option>${f}</option>`)
        .join("");
    const p = data.analysis.primary,
      ci = p.cluster_bootstrap_95_percent_interval;
    $("opening-result").textContent =
      `64 review slots: disagreement queued ${data.analysis.review.disagreement?.captured_errors ?? "—"} errors; v2 uncertainty queued ${data.analysis.review.v2_uncertainty?.captured_errors ?? "—"}. No clear review advantage was established.`;
    $("finding-title").textContent = p.criterion_met
      ? "Disagreement improved this authored review queue."
      : "Disagreement did not establish a review advantage.";
    $("finding-detail").textContent =
      `Primary difference versus maximum uncertainty: ${p.difference_percentage_points.toFixed(2)} percentage points, 95% interval ${ci[0].toFixed(2)} to ${ci[1].toFixed(2)}. ${p.criterion_met ? "The registered criterion was met on this authored cohort." : "The registered success criterion was not met."} Disagreement queued ${data.analysis.review.disagreement?.captured_errors ?? "—"} errors; v2 uncertainty queued ${data.analysis.review.v2_uncertainty?.captured_errors ?? "—"} and hash ordering ${data.analysis.review.hash_control?.captured_errors ?? "—"}, each with 64 review slots. No human correction is assumed.`;
    $("load-status").textContent =
      "512 authored cases · 256 held out · 64 review slots per rule";
    $("identity-detail").textContent =
      `Input SHA256: ${data.input_sha256}. Pinned revisions and full protocol travel with the research source.`;
    const id = new URL(location.href).searchParams.get("case");
    const row =
      data.cases.find((c) => c.id === id) ||
      data.cases.find(
        (c) => c.split === "heldout" && c.p1 >= 0.5 !== c.p2 >= 0.5,
      ) ||
      data.cases.find((c) => c.split === "heldout");
    if (id) {
      $("desk").open = true;
      $("split").value = row.split;
    }
    selectCase(row, false);
    renderList();
    figures();
    rememberView();
    $("export-reviews").disabled = false;
    $("clear-reviews").disabled = !reviews.length;
  } catch (error) {
    $("load-status").textContent =
      `Recorded results could not be loaded: ${error.message}`;
    $("retry-load").hidden = false;
  }
}
let bindings = null,
  flowObserver = null;
let motion = !matchMedia("(prefers-reduced-motion: reduce)").matches,
  animation = null,
  step = 0;
const view = {
  query: "",
  split: "heldout",
  family: "",
  variant: "",
  queue: "",
  changedOnly: false,
  deskOpen: false,
};
function rememberView() {
  for (const id of ["query", "split", "family", "variant", "queue"])
    view[id] = $(id).value;
  view.changedOnly = $("changed-only").checked;
  view.deskOpen = $("desk").open;
}
function stop() {
  animation?.cancel();
  animation = null;
  if ($("play-flow")) $("play-flow").textContent = "Play once";
  if ($("pause-flow")) {
    $("pause-flow").disabled = true;
    $("pause-flow").textContent = "Pause";
  }
}
function showStep() {
  const points = [
    [90, 180],
    [150, 180],
    [150, 85],
    [285, 85],
    [150, 275],
    [285, 275],
    [390, 180],
  ];
  const [x, y] = points[step];
  $("flow-packet").setAttribute("cx", x);
  $("flow-packet").setAttribute("cy", y);
}
function setMotion() {
  stop();
  $("motion-toggle").textContent = motion ? "Motion on" : "Motion off";
  $("motion-toggle").setAttribute("aria-pressed", String(!motion));
  $("play-flow").disabled = !motion;
}
function familyOptions() {
  if (data)
    $("family").innerHTML =
      '<option value="">All families</option>' +
      [...new Set(data.cases.map((c) => c.family))]
        .sort()
        .map((f) => `<option>${f}</option>`)
        .join("");
}
function bindControls() {
  bindings?.abort();
  flowObserver?.disconnect();
  stop();
  bindings = new AbortController();
  const on = (element, event, handler) =>
    element.addEventListener(event, handler, { signal: bindings.signal });
  $("theme-toggle").setAttribute(
    "aria-pressed",
    String(document.documentElement.dataset.theme === "dark"),
  );
  on($("theme-toggle"), "click", () => {
    const dark = document.documentElement.dataset.theme !== "dark";
    document.documentElement.dataset.theme = dark ? "dark" : "light";
    $("theme-toggle").setAttribute("aria-pressed", String(dark));
    try {
      localStorage.setItem("guardrail-matrix-theme", dark ? "dark" : "light");
    } catch {}
  });
  for (const id of [
    "query",
    "split",
    "family",
    "variant",
    "queue",
    "changed-only",
  ])
    on($(id), id === "query" ? "input" : "change", () => {
      if (id === "queue" && $("queue").value) $("split").value = "heldout";
      if (id === "split" && $("split").value === "calibration")
        $("queue").value = "";
      rememberView();
      if (data) renderList();
    });
  on($("desk"), "toggle", () => {
    view.deskOpen = $("desk").open;
  });
  on($("retry-load"), "click", load);
  on($("disposition"), "change", annotate);
  on($("review-note"), "input", annotate);
  on($("export-reviews"), "click", () => {
    const packet = createPacket(
      data.input_sha256,
      reviews,
      new Set(data.cases.map((c) => c.id)),
    );
    const url = URL.createObjectURL(
      new Blob([JSON.stringify(packet, null, 2) + "\n"], {
        type: "application/json",
      }),
    );
    const link = document.createElement("a");
    link.href = url;
    link.download = "guardrail-review.json";
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  });
  on($("clear-reviews"), "click", () => {
    undo = structuredClone(reviews);
    reviews = [];
    savedInvalid = false;
    draftNotes.clear();
    save();
    $("undo-clear").disabled = false;
    $("clear-reviews").disabled = true;
    if (selected) selectCase(selected, false);
  });
  on($("undo-clear"), "click", () => {
    if (!undo) return;
    reviews = undo;
    undo = null;
    save();
    $("undo-clear").disabled = true;
    $("clear-reviews").disabled = !reviews.length;
    if (selected) selectCase(selected, false);
  });
  const openAnchor = () => {
    if (location.hash === "#desk") {
      $("desk").open = true;
      view.deskOpen = true;
    }
  };
  on(window, "hashchange", openAnchor);
  document.querySelectorAll('a[href="#desk"]').forEach((link) =>
    on(link, "click", () => {
      $("desk").open = true;
      view.deskOpen = true;
    }),
  );
  on($("step-flow"), "click", () => {
    stop();
    step = (step + 1) % 7;
    showStep();
  });
  on($("reset-flow"), "click", () => {
    stop();
    step = 0;
    showStep();
  });
  on($("play-flow"), "click", () => {
    if (!motion) return;
    stop();
    step = 0;
    showStep();
    animation = $("flow-packet").animate(
      [
        { transform: "translate(0,0)" },
        { transform: "translate(60px,-95px)", offset: 0.35 },
        { transform: "translate(195px,-95px)", offset: 0.7 },
        { transform: "translate(300px,0)" },
      ],
      { duration: 3200, iterations: 1 },
    );
    $("play-flow").textContent = "Playing…";
    $("pause-flow").disabled = false;
    animation.onfinish = () => {
      stop();
      step = 6;
      showStep();
    };
  });
  on($("pause-flow"), "click", () => {
    if (!animation) return;
    if (animation.playState === "paused") {
      animation.play();
      $("pause-flow").textContent = "Pause";
    } else {
      animation.pause();
      $("pause-flow").textContent = "Resume";
    }
  });
  on($("motion-toggle"), "click", () => {
    motion = !motion;
    setMotion();
  });
  on(matchMedia("(prefers-reduced-motion: reduce)"), "change", (event) => {
    motion = !event.matches;
    setMotion();
  });
  on(document, "visibilitychange", () => {
    if (document.hidden) stop();
  });
  flowObserver = new IntersectionObserver((entries) => {
    if (!entries[0].isIntersecting) stop();
  });
  flowObserver.observe(document.querySelector(".gate-figure"));
  setMotion();
  showStep();
  openAnchor();
}
document.addEventListener("ui-content-restored", () => {
  bindControls();
  familyOptions();
  for (const id of ["query", "split", "family", "variant", "queue"])
    $(id).value = view[id];
  $("changed-only").checked = view.changedOnly;
  $("desk").open = view.deskOpen;
  if (data) {
    if (selected) selectCase(selected, false);
    renderList();
    figures();
    $("export-reviews").disabled = false;
    $("clear-reviews").disabled = !reviews.length;
    $("undo-clear").disabled = undo === null;
    announce(
      savedInvalid
        ? "Saved data is untouched; session reviews remain available for export."
        : storageBroken
          ? "Session-only reviews restored; export before closing."
          : "Review controls restored; your notes remain available.",
    );
  }
});
bindControls();
load();

let printDisclosures = null;
window.addEventListener("beforeprint", () => {
  if (printDisclosures) return;
  printDisclosures = [...document.querySelectorAll("details.chapter")].map(
    (element) => ({ element, open: element.open }),
  );
  for (const { element } of printDisclosures) element.open = true;
});
window.addEventListener("afterprint", () => {
  for (const { element, open } of printDisclosures ?? []) element.open = open;
  printDisclosures = null;
});
