# Local application QA

Checked 2026-11-28 with CUA-controlled Chrome. This report records local observations; hosted and PageSpeed checks are separate delivery steps.

- Desktop1512px: one h1, no page overflow, original inspection SVG and clear result hierarchy observed in screenshots.
- All three chart splits and five policy controls exercised. Displayed counts agreed with the validated summaries. All eight family selectors exercised; linked chart selection updated the case queue.
- All four case views, both split filters, ID search, empty state, reset, pagination and released-label disclosure exercised. Fixed pagination so changing a page selects a record present on the visible page.
- Method/configuration and numeric-comparison disclosures opened. The two held-out static false alerts are reachable by the dedicated application action and both identify task1054.
- Phone390×844 at100% and200% text: document width390px, no root overflow. Source editor Back right229.08px at200%, inside viewport390px. Applied a temporary heading edit, canceled it, verified restored heading and working filters. Restored100% text and default viewport after testing.
- Finite user-triggered transform/opacity motion; reduced-motion CSS disables animation. The replay states that no code executes. No live/looping simulation is claimed.
- axe-core4.10.3: zero site violations,47 rule passes,11 SVG-text contrast items needing manual resolution. The user's unrelated Merlin extension widget was excluded from the development audit context; its unnamed buttons/HTML language findings are outside the site. An early harness injection error was fixed before this result; no product-script error was found by JavaScript syntax checks.
- Manually resolved SVG text roles against their authored backgrounds: pine on chalk10.46:1, pine on paper11.83:1, paper on leaf5.83:1. Body muted text on chalk5.55:1. Native input/button boundary color was strengthened to#708675 (3.33:1 on chalk,3.77:1 on paper). SVG grid lines are nonessential geometry.
- Public case export checked for forbidden raw prompt/code/reasoning keys. Font and figure assets are local. Two inline editor scripts and app.js pass Node syntax checks.

No actual spoken VoiceOver/NVDA session was performed. The accessibility evidence consists of the browser accessibility tree, semantic/native controls, focus/disclosure checks, automated axe and manual contrast measurements. A full-page screenshot at200% exceeded the browser capture timeout; viewport evidence and DOM width checks succeeded, and100% full-page/phone screenshots were saved under ignored website/qa/screenshots/.

Latest UI and merged Unslop review: concept carried by the optical inspection geometry and real case workflow; flat palette, no decorative gradient/glow/card grid; direct-label metrics and visible negative outcomes. Clean Slop removed dramatic section fragments, kept explanatory comments and formatted Python/HTML/CSS/JS consistently. Humanizer formal-mode calibration retained first-person ownership, exact numbers and uncertainty; no artificial typos or irregular spacing were introduced.

## Hosted audit and final utility review

The first public revision93efbfdfbef186f812f98b7ccb4fcb581fa716ab was observed live with loaded case data, task paraphrases, the two false-alert notes and label reveal. Fresh hosted-tab console errors: zero. A deliberate data404 was exercised in an ignored development harness; after restoring only that harness's case-index link, Retry recovered to62 matching records. The final local axe rerun remained zero violations/47passes, with the same11 manually resolved SVG contrast items.

Official PageSpeed Insights report,28Nov2026 03:41:44GMT+5:30, Lighthouse13.6.0:
https://pagespeed.web.dev/analysis/https-harsh23kashyap-github-io-trace-lens/18w1xryczksoh6772hqog3?form_factor=mobile

| Strategy | Performance | Accessibility | Best practices | SEO | FCP | LCP | TBT | CLS | Speed index |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Mobile |100|100|100|100|0.9s|0.9s|0ms|0.004|0.9s|
| Desktop |100|100|100|100|0.3s|0.3s|0ms|0.012|0.4s|

No CrUX field data was available. A49KiB cache-lifetime advisory concerns the GitHub Pages host. Scores are one dated lab run, not a production-user guarantee.

After that audit, the scientific figure export embedded glyph paths to prevent browser font fallback, separated its footer from the axis label, and declared correct intrinsic image dimensions. Both PDF and SVG were regenerated from the same frozen numbers and the final SVG was visually inspected in CUA. The shared utility controls were enlarged to44×44px with zero padding and nonshrinking SVGs. At a true390px viewport and200% text, the Gang toolbar was247.49px wide with right edge374px; its three SVGs remained14×14px. Editor SVGs remained12/14px. These utility/figure fixes postdate the PageSpeed report above; it is not presented as a measurement of their final bytes.

A separate root-agent IAB review exercised390px at100%/200% and768px: no root overflow; all policy, chart split, case view, family/split,1054/empty search, reset, pagination, label and replay controls passed. Source editor Back was inside390px and worked at200%. The empty queue now says0cases instead of1/1. No actual spoken screen-reader session is claimed.

The editor now targets the named ui-page-styles stylesheet for every snapshot, Styles action, Apply, Cancel and HTML download. This prevents a browser extension's style tag from being selected. A fresh Chrome UI test loaded22,403characters of app CSS, applied a temporary heading-color rule, canceled it, verified the original pine color and recovered62cases after clearing a search. The download builder retains the stylesheet ID. Content hashes in app and chart asset query parameters prevent an older cached script/figure being paired with a newer document. All research results remain unchanged.
