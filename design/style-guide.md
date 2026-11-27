# Trace Lens design

A forensic viewer for comparing saved monitor decisions with code-level evidence. The reader's action is to inspect a disagreement and understand its source and cost.

Three directions considered: a terminal log (too close to existing security tools); a case-file editorial layout (too close to a paper); an optical inspection desk (chosen because layers, focus and grounded evidence are the actual interaction).

The signature is a cutaway inspection lens: task and code layers converge into a visible evidence plane. A short user-triggered sequence follows the scoring flow; it does not imply live model execution. The page pairs a broad Chivo display face with Public Sans body text. Chalk-green surfaces (#e8eeea,#f9fbf9), pine ink (#173b31), desaturated leaf accent (#436b52), quiet text (#4e625a), and ochre warning text (#76631e) form one temperature family. Graphs use direct labels and shapes as well as color. Borders use8px on controls,16px on the inspection stage, and no repeated raised card grid.

References inspected2026-11-28, grammar only; no copied images, text or screenshots:
- Observable Plot (https://observablehq.com/plot/): layered marks and facets; used for per-family comparison grammar.
- Primer SegmentedControl (https://primer.style/product/components/segmented-control/): labeled alternatives, selection distinct from focus.
- ZEISS microscopy (https://www.zeiss.com/microscopy/en/home.html): instrument-centered subject imagery; original SVG uses optical inspection geometry.
- Chrome DevTools overview (https://developer.chrome.com/docs/devtools/overview): linked evidence/detail panels with distinct scope.
- MTA Maps (https://www.mta.info/maps): separate geographic, schematic and large-type views; used as a reference for honest scope labels and direct-label figure alternatives.
- National Park Service maps URLs attempted but inaccessible; no design or factual claim derived from them.

Latest UI normal/site guidance, merged Unslop critique (ui/app/slop_check.md; original standalone path absent), npx ui-skills0.2.4 baseline-ui, Clean Slop and Humanizer guide the local review. The site uses native HTML controls and CSS motion to preserve a small static build. Motion is transform/opacity only, user-triggered, finite, and respects reduced motion. This adapts the existing repository's static application pattern; no React component-registry or headless-browser audit is claimed.
