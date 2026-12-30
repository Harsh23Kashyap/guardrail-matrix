# Guardrail Matrix UI review

Audited: 2026-12-01. Baseline: `website/UI-SPEC.md`. Revision: `58282c3395317b85f050a660ce061274fcedf95d`.

The actual built application was rendered through the private same-origin QA frame at 390, 768 and 1200 CSS pixels. Screenshots were captured and inspected in the browser tool; this pass did not save standalone screenshot files. These are responsive fixtures, not physical-device tests. The expanded 768px document had a 768px scroll width, zero axe violations, 51 passing rules and an incomplete color-contrast rule. Raw evidence remains in the private `analysis/actual-qa/` reports. Earlier 390px/200% checks and source-editor/export/failure-retry evidence are separately dated.

| Pillar | Score | Finding |
|---|---|---|
| Copywriting | 3/4 | Opening gives actual 20-versus-24 review counts, and limitations are explicit. The separate finding section repeats the opening comparison. |
| Visuals | 3/4 | Asymmetric title and authored two-checkpoint SVG establish a clear identity. The initial phone action-placement warning was fixed locally: at 390px the action spans y=506.6–565 within the 900px fixture. Enlarged-text retesting remains. |
| Color | 3/4 | Ivory, graphite and red use shared light/dark tokens. Eight declared reading-color pairs pass 4.5:1, but SVG and textarea contrast still require scoped manual resolution. |
| Typography | 3/4 | Local licensed display and reading faces distinguish heading and body. Multiple small chart/caption sizes and the monospaced display deserve a further readability pass at enlarged sizes. |
| Spacing | 3/4 | Case rows and selected text have room to wrap. The CSS includes one-off gaps and padding beyond the preferred four-pixel scale. |
| Experience | 3/4 | Actual load retry, review export, persistence, undo and editor restoration were exercised. Spoken-reader output, OS reduced-motion and exhaustive editor controls remain unverified. |

Overall: **18/24**. No task-blocking defect was observed in the exercised paths. This score is a visual review, not an accessibility or usability certification.

## Priority follow-ups

1. Tighten the phone opening so the case-opening action is visible sooner without removing the measured comparison. Inspect `website/style.css` `.masthead`, `.opening`, `h1` and `.lede` together rather than shrinking body text.
2. Resolve the incomplete contrast cases against their actual painted backgrounds. The SVG `<text>` in `website/index.html` and generated `#score-chart` labels need individual checks; a token-pair calculation alone is insufficient.
3. Complete the enlarged-text, reduced-motion and keyboard matrix before closing the final QA record. Retain missing spoken-reader testing explicitly rather than treating zero automated violations as proof.

## Source findings

- Copy and hierarchy: `website/index.html:29` begins the opening and places the real-result slot before the recorded-case action. `website/index.html:110` begins the separate finding section. Both preserve uncertainty, but repeat some counts.
- Visual grammar: `website/index.html:42` contains the custom SVG with a title, description, text verdicts and fixed-checkpoint flow. It does not substitute decorative random data for results.
- Color: `website/style.css:19` centralizes light tokens; `website/style.css:30` supplies dark equivalents. Focus uses a separate selection color at `website/style.css:96`.
- Type: `website/style.css:1` defines local licensed fonts with optional display; body scale is driven by `--font-scale` at `website/style.css:50`. Smaller captions require contextual inspection.
- Spacing: `website/style.css:119` limits content width; `.opening` uses a 70px gap and 38px lower padding at `website/style.css:151`, while controls use 9px/14px padding at `website/style.css:79`.
- Interaction: `website/app.js` owns saved-data loading, filtering, motion and editor restoration; `website/review.js` validates review state separately from saved scores. Seven Python and five JavaScript tests passed on 2026-12-01. Actual UI tests are recorded separately; unit tests do not establish visual quality.

## Files audited

`website/UI-SPEC.md`, `website/index.html`, `website/style.css`, the rendered built application and the saved actual-interaction receipts. This review does not claim exhaustive source reading of every editor operation or a fresh audit of every hidden submenu.

## Local follow-up

The phone masthead padding, opening gap and display heading were tightened without reducing reading-text size or changing the finding. Fresh actual-data inspection measured the complete action at y=506.6–565 and root scroll width 390px. This CSS follow-up is not yet published and does not inherit the prior revision’s publication proof.

The fresh 250% phone audit found and fixed a 449px root-width defect. Adding zero minimum widths to opening children and wrapping motion controls restores a 390px root in a 390px frame. The expanded document has zero axe violations and the retained color-contrast incomplete rule. Table content remains intentionally horizontally scrollable within its own region. Text scale was restored to 100%.

Native Safari print review found missing collapsed sections and an oversized split heading. The local repair opens chapter disclosures only during print and restores all three original collapsed states on Cancel. Print CSS hides the case picker and interactive controls, keeps selected evidence and uses a smaller single-column heading. Preview increased from two to six pages; first two inspected. Full saved-PDF pagination remains unverified.

## 2026-12-30 current-source follow-up

A fresh 390px render showed the draggable page-tools tray covering the comparison graphic and measured result text. It now sits in normal document flow after the study content, so it no longer obscures the page at desktop or phone widths. The first viewport is clearer while the existing theme, text-size and source/editor controls remain available.

Fresh screenshots are saved at `design-reading-release-proofs/guardrail-matrix/screenshots/` for 1200px desktop, 768px tablet, 390px phone and a 250% enlarged phone view with the disclosures open. The document stayed within 390px at 250% text scale. The study loaded 512 saved cases and the measured opening result. Nineteen scoped interactions passed, including opening sections, filtering, case selection, local note/disposition, charts, study details, theme and text-size controls, editing/source dialogs, and turning motion off. The obsolete drag affordance and handler were removed with the overlay behavior.

The earlier assertion in the local harness expected a different result-heading phrase. After aligning the assertion to the heading rendered by this project, the run passed 11/11. This was a test-script mismatch, not a website change.

Manual spoken-reader and physical-device testing remains pending. No new PageSpeed or field-performance result is claimed. The release still describes an authored diagnostic with a registered criterion that was not met.
