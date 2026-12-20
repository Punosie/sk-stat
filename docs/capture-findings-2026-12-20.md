# Findings from recording the capture library (20 Dec 2026)

Found while scripting the 21 clips against the live site (v0.5.7). Each was re-checked with a separate Playwright
script before being listed. No console errors or page errors came up in any of the 21 clips.

## Functional bugs

| # | Where | What happens | Evidence / cause | Suggested fix |
| --- | --- | --- | --- | --- |
| B1 | Phone: home page, then tap an analysis card | The analysis opens scrolled down to the footer, not at the form. | scrollY goes from 1687 to 1600; the form's top ends up at −1518 px. `select()` (app/static/app.js ~932) never resets the scroll, while the other page renderers call `window.scrollTo(0, 0)`. Desktop seems fine only because the shorter page caps the scroll at the top. | Call `window.scrollTo(0, 0)` in `select()` when it opens a new form (not when it restores a result). |

## UI / UX issues

| # | Where | What happens | Suggested fix |
| --- | --- | --- | --- |
| U1 | Phone, home page | There is no menu (☰) button. `#menuBtn` is hidden while `body.home` is set, but it shows on every other page. The only ways into the app are the hero search, the cards or scrolling. | Show ☰ on home too, or add a "Browse analyses" button in the top bar. |
| U2 | "Example loaded into every field. Undo" message | It stays on screen for 8.5 s at the bottom centre. On a phone it covers the ANOVA table after Analyse. On desktop it sits over the first results table. | Hide it when Analyse is pressed, or shorten it to about 4 s. |
| U3 | Results with several traits (split-split, Latin square...) | The section chips sit above the trait tabs and don't follow the selected tab. Split-split with 2 traits gives about 30 chips in 5 rows, which pushes the tabs down. In Latin square, picking a trait tab still shows all 12 chips. | Put the tabs first and show only the chips for the selected trait. |
| U4 | Trait tabs (All / Plant height / Bolls per plant) | They are small and look much like the section chips next to them, so they are easy to miss. | Make them a clearly separate tab bar (bigger, with an underline or a filled active tab). |
| U5 | Design forms: changing the level boxes while example data is in the box | A red "Check: 18 rows pasted, but 4 × 3 × 3 = 36 expected" box appears before the user has entered any data of their own. The check is correct; only the error colour feels alarming. | Use amber for checks on example data, and add a "Clear example" link. |

## Design gaps

| # | Where | What | Suggested fix |
| --- | --- | --- | --- |
| D1 | Share / WhatsApp buttons | The full data set travels inside the link, and the tooltip says so. The link then sits in WhatsApp chats, previews and browser history, which is at odds with the "nothing stored / your data stays yours" message. | Show a one-time note before the first share ("anyone with this link can see your data"), and mention it in the Privacy page. |
| D2 | Home page, first visit | "Continue where you left off: Nothing here yet" takes prime space right under the hero for new visitors. | Show the drafts section only when there are drafts. |

Checked and not a problem: "Browse all 48 analyses" matches the 48 menu entries (47 in groups plus Convert);
on a phone, wide tables scroll sideways and show a scroll hint.
