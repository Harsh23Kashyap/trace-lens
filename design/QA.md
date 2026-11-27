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
