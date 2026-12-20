# SK Stat: full site audit (live v0.5.8)

**Site:** https://sk-stat.vercel.app · **Dates:** 20–21 Dec 2026 · **Method:** Claude in Chrome (desktop, both themes), Playwright at
390×844 (phone, both themes), one request per edge case sent straight to the live API, and results recomputed with SciPy/statsmodels.
This file is the report only: no code was changed.

**Priority:** P0 = fix now · P1 = next release · P2 = soon · P3 = polish. **Complexity:** S = under 1 h · M = up to a day · L = more than a day.

## Summary

- **The overall state is good.** All 92 sitemap URLs return 200, with one H1, a canonical URL, and a title and description of the
  right length. No internal link or image is broken (110 checked). Security headers are strong (CSP, HSTS preload, `X-Frame-Options`
  DENY, `nosniff`, Permissions-Policy). Text contrast passes WCAG AA everywhere in both themes. Phone layouts don't overflow. Uploads
  with a zip bomb, .xls, .exe or a fake .xlsx are rejected cleanly. The repo's suite passes: 719 passed, 6 skipped.
- **The maths is correct** for everything checked: the RBD quick-paste example (ANOVA, SE(m), SE(d), C.D. 5%/1%, C.V.) and 16 basic
  modules all match SciPy/statsmodels to 4 decimals. The problems are in how results are presented and reported, not in the numbers.

| Category | P0 | P1 | P2 | P3 |
|---|---|---|---|---|
| Security / availability | 1 | 1 | 2 | 2 |
| Logic bugs | – | 2 | 3 | 1 |
| Maths / statistical presentation | – | 1 | 2 | 1 |
| UX journey | – | 3 | 4 | 2 |
| UI bugs | – | – | 4 | 3 |
| Edge cases | – | 2 | 4 | 2 |
| Legal | – | 2 | 3 | 2 |

### Top 10
1. **S1:** Formula injection in the Excel export: treatment names such as `=…` become live formulas. A Share link can carry them to someone else.
2. **U1:** Search misses obvious queries. "heritability", the example in the home search box's own placeholder, finds nothing; so do "d2", "ttest", "duncan", "DMRT", "cd" and "mann whitney".
3. **M1/L1:** When F is not significant, the LSD letters and pairwise t-tests still separate the means, while the write-up says "not significant". The report contradicts itself.
4. **L2:** A wrong number of treatment names is ignored without a word, and T1, T2… are used instead.
5. **U2:** After a new upload or Clear, the old results stay on screen with no stale marker.
6. **U3:** After an upload, the Treatments/Replications/Characters boxes keep the example's numbers (5/4/2), so the first Analyse fails.
7. **E1:** "nan", "inf" or overflowing numbers give HTTP 200 with blank ANOVA cells and "Relative efficiency = nan %".
8. **U4:** There is no grid editor, and Tab leaves the data box, so typing data by hand is impractical.
9. **G1:** The CSV export (and probably Copy all, SVG and PNG) carries no "verify before you publish" notice. The project rule requires it on every export.
10. **G2:** The privacy policy says nothing about the Share and WhatsApp links. A WhatsApp share sends the user's raw data to wa.me (Meta).

---

## 1. Security and availability

| # | Page/Area | Issue | Pri | Cx | Suggested fix |
|---|---|---|---|---|---|
| S1 | Results → Excel (`/api/export/xlsx`), CSV | Names starting with `=`, `+`, `-` or `@` are written as formulas. Seen live: `Results!A24 = "=1+1"` with type *f*, and the same on the Input data sheet. CSV is not escaped either. A Share or WhatsApp link can pre-fill such names for a victim, e.g. `=HYPERLINK(...)`. | P0 | S | In `fileio.export_xlsx` set `cell.data_type='s'`, or prefix `'`, for any text that starts with `= + - @ \t \r`. Do the same in `downloadCSV` and in the TSV built by Copy. |
| S2 | `/api/feedback` rate limit | The limit is kept in memory for each serverless instance, so it resets on a cold start and differs between instances. That makes it easy to flood the feedback mailbox and the Resend quota. | P1 | M | Add a Vercel WAF rate-limit rule for `/api/feedback` (Hobby plans get basic rules), or a KV counter (Upstash free tier). Add a time-to-submit check next to the honeypot. |
| S3 | `/docs`, `/redoc` | Blank page: the site's own CSP blocks the jsdelivr Swagger script (`SwaggerUIBundle is not defined`). The pages are public anyway. | P2 | S | `FastAPI(docs_url=None, redoc_url=None)` and keep `/openapi.json`, or self-host Swagger UI. |
| S4 | `/static/legal/*.html` | The raw page bodies are served publicly with unfilled `{{email}}` placeholders, giving broken `mailto:{{email}}` links and duplicate legal content. | P2 | S | Return 404 for `/static/legal/*.html`, or add `noindex` and keep links pointing to `/privacy` and the other clean URLs. |
| S5 | Upload limit | The client allows files up to 5 MB, but base64 plus Vercel's 4.5 MB body cap means about 3.3 MB really fails, with a raw `FUNCTION_PAYLOAD_TOO_LARGE` in the API. | P3 | S | Set the client check to 3 MB (`app.js:2486`) and match the server's `MAX_UPLOAD_BYTES`. |
| S6 | Public personal Gmail address on /privacy and /contact | It will attract spam and scraping. | P3 | S | Use an alias address, e.g. a forwarding address on the Resend domain. |

Checked and fine: CSP, HSTS preload, frame-deny, nosniff, referrer policy, no CORS wildcard, path traversal (`/static/..%2f`) → 404,
`/.env` → 404, the `/feedback` inbox is locked to localhost, 500s return only a reference id, zip bomb and fake xlsx are rejected,
Pydantic 422s don't leak internals, 1,500-treatment RBD takes 0.9 s, 800-treatment pairwise output is capped (245 KB).

## 2. Logic bugs

| # | Page/Area | Issue | Pri | Cx | Suggested fix |
|---|---|---|---|---|---|
| L1 | Write-up vs results (multichar example, Grain) | The write-up says "differences were not significant" (F p = 0.1265), but the LSD table gives letters a / ab / b and two pairwise t-tests are flagged significant. | P1 | M | When the treatment F is not significant, print "NS" in place of C.D. and the letters, or add a note that the comparisons are unprotected. Keep the write-up and tables consistent. |
| L2 | Treatment names (rbd and others) | A count mismatch (e.g. 2 or 4 names for 3 treatments) is ignored without a note, and T1… are used. | P1 | S | Return an error, or a visible warning note: "4 names given for 3 treatments; names not used". |
| L3 | Error messages: cell references | They count from the first *data* row after a guessed heading, so `25;26;24` gives "Cell A1 contains '28;27;29'", which is really row 2. | P2 | S | Report the original row and column numbers of the pasted text. |
| L4 | Ragged-row message | Rows of 3, 2 and 4 values give "most rows have 2", when only one row does. | P2 | S | Name the row whose count differs and list the counts, without "most". |
| L5 | Feedback dialog context | It says "Include the analysis I'm on (**home page**)" while the user is on `#which-test`. | P2 | S | Use the current route title, or hide the tick box off analysis pages. |
| L6 | Home "Browse all 48 analyses" vs section cards | The sections add up to 47: *Data Sheet & Template* (convert) has no card. | P3 | S | Add that section card, or count 47 + template. |

## 3. Maths and statistical presentation

The arithmetic was verified and matches to 4 d.p.: RBD (2 characters), t1, t2 (pooled and Welch, F-test), paired t, χ² with Yates, χ²
goodness of fit, Pearson r, multiple regression, Mann-Whitney (exact and normal), Wilcoxon (continuity-corrected), Kruskal-Wallis,
Friedman, Fisher, skewness and kurtosis, and probit (the Fieller limits correctly include the heterogeneity factor and t).

| # | Page/Area | Issue | Pri | Cx | Suggested fix |
|---|---|---|---|---|---|
| M1 | Pairwise t-tests (pooled error), "Show" is the default | 10 unadjusted tests are shown even when F is not significant, which inflates the type I error. Examiners will object. | P1 | S | Make the default "Hide", show them only when F is significant, or add Bonferroni/Holm adjusted p beside them. |
| M2 | Correlation, n = 2 or a constant column | Returns 200 with blank r, or r = 1, and the note "r at 5% = nan". | P2 | S | Error: "need at least 3 pairs" or "column X is constant". |
| M3 | χ² test with non-integer counts | Accepted without a warning (1.5, 2.5…). | P2 | S | Warn that χ² needs counts (whole numbers). |
| M4 | Number formatting | The same value appears as `147.05` in one table and `147.0500` in the next, `7.008` vs `7.0080`. Write-up prose gives C.V. as "5.9568%". | P3 | S | One fixed-4dp formatter for tables. Use 2 dp for C.V. and means in prose. |

## 4. UX journey

| # | Page/Area | Issue | Pri | Cx | Suggested fix |
|---|---|---|---|---|---|
| U1 | Search (home and sidebar) | Plain word matching only. "heritability", "d2", "ttest", "t test" (returns only Fisher), "duncan", "dmrt", "cd", "mann whitney", "corelation" and "regresion" find nothing. "lsd" doesn't list CRD/RBD. | P1 | M | Add a keyword/synonym list to each module in `modules.py` (heritability→genparam, d2→d2, dmrt/duncan/lsd/cd→designs, ttest→t-tests), normalise hyphens and spaces, and allow simple fuzzy matching (edit distance ≤ 1). |
| U2 | Results after a new upload, Clear or edit | The old results stay visible and look current ("RBD analysis of 2 characters…" after the data box was cleared). | P1 | S | When inputs change, dim the results and label them "Out of date: press Analyse", or clear them. |
| U3 | Upload → multichar | Treatments/Replications/Characters keep the example's 5/4/2, so the first Analyse fails. The upload dialog also leaves "First row is a heading" unticked for an all-text header (npk.csv). | P1 | S | After an upload, clear the count boxes (blank already means auto-detect) and use the server's `header_guess` for the heading tick box. |
| U4 | Data entry | There is no spreadsheet grid. Tab moves focus out of the textarea, so data can't be typed as columns. Space and comma work, but nothing says so. | P2 | M | Insert `\t` on Tab inside data textareas (Esc then Tab to leave), and add the hint "separate values with Tab, space or comma". Later: a small editable grid. |
| U5 | Error box "Retry" button | It sends the same invalid inputs again. | P2 | S | Replace it with "Fix counts" (focus the first bad field) or remove it. |
| U6 | Duplicate controls | "Example" + "Load example" and "Clear" + "Clear all" sit next to each other with different scope. | P2 | S | Keep one of each. Label scope clearly ("Clear data" vs "Reset form"). |
| U7 | Results page density | 11 jump chips, plus "Summary of all characters" **and** "Summary across characters", which hold nearly the same data. | P2 | S | Merge the two summaries. Collapse the per-character chips under a character tab. |
| U8 | Theme toggle | It cycles dark → system → light, and its state shows only as an icon and a short toast. | P3 | S | Use a small 3-option menu, or `aria-label`/`title` showing the current mode. |
| U9 | "How to arrange your data" boxes (e.g. RBD) | A 4-line wall of text before the input. | P3 | S | One-line summary plus "More layouts ▸" to expand. |

## 5. UI bugs

| # | Page/Area | Issue | Pri | Cx | Suggested fix |
|---|---|---|---|---|---|
| I1 | Search empty state | "…Try another word, or / ask which test to use / ." The link breaks onto its own line and a full stop is left alone below it. | P2 | S | Render the link inline (`display:inline`) and keep the full stop with it. |
| I2 | Row × column counter | The data box shows "20 rows × 3 columns" for a 21×4 paste (heading and label column dropped). The upload dialog says "25 rows × 5 columns" for the same kind of file. | P2 | S | Show one consistent count, e.g. "20 data rows × 2 value columns (+ heading, label column)". |
| I3 | Phone results tables | The ANOVA table scrolls sideways inside its card, and the F and p-value columns (the key ones) are hidden with no scroll cue. | P2 | M | Add a right-edge fade/shadow and a sticky first column, or a stacked card layout under 480 px. |
| I4 | Phone hero search | The placeholder is cut off ("…analyse?  e."). | P2 | S | Shorter placeholder on small screens ("Search analyses…"). |
| I5 | Results cards | "Summary across characters" stretches to the neighbouring card's height and leaves a large empty space. | P3 | S | `align-items:start` on the results grid. |
| I6 | Hero 3D surface | Purple/blue mesh and a blue dot are off the green palette. | P3 | S | Recolour the mesh to green tones, with lime for highlights. |
| I7 | Hidden file input | It has no accessible name. | P3 | S | `aria-label="Upload data file"`. |

## 6. Edge cases not handled

| # | Input | Now | Pri | Cx | Suggested fix |
|---|---|---|---|---|---|
| E1 | `nan`, `inf` or `1e308` in data (rbd) | 200 with blank SS/F and "Relative efficiency = nan %" | P1 | S | Reject non-finite values in `parse_matrix` with a cell-specific message. |
| E2 | One-sample t, n = 1; χ² with all zeros | 200 with blank t/p or blank expected values | P1 | S | Error: "need ≥ 2 values" / "table total is 0". |
| E3 | Decimal comma (`1,5`) and `;`-separated paste | Fails with a misleading cell reference; the file path keeps "1,5" as text | P2 | M | Detect a decimal comma when `;` is the separator and convert it. Name the cause in the message. |
| E4 | Trailing tab on every row (common when copying from Excel) | "Cell D1 is empty" | P2 | S | Drop trailing all-empty columns before parsing. |
| E5 | First row numeric but malformed (`25;26;24`) | Taken as a heading without notice, so one data row is lost | P2 | S | Treat a row as a heading only when it has no number-like tokens, and say so in the Data note. |
| E6 | χ² with negative counts | SciPy's text is passed through ("All values in `observed` must be nonnegative.") | P2 | S | Show a friendly message in the house style. |
| E7 | Pasting more than 3.3 MB | Raw 413 from Vercel (the client message exists only for uploads) | P3 | S | Check the pasted size before sending. |
| E8 | 2 replications in multichar with pairwise t-tests on many treatments | Works, but the response is 245 KB | P3 | S | Already capped; consider sending pairwise tables only when shown. |

## 7. Legal

| # | Page/Area | Issue | Pri | Cx | Suggested fix |
|---|---|---|---|---|---|
| G1 | CSV export (and probably Copy all, SVG/PNG charts) | No "verify before you publish" notice. `downloadCSV` writes only the title and sections. Excel and print do carry it. | P1 | S | Add `resultNotice(false)` as the first CSV line and to the Copy-all text. Add a small footer text to exported SVG/PNG. |
| G2 | Privacy policy | It doesn't cover the Share and WhatsApp links: the data travels in the URL fragment, and WhatsApp share sends it to wa.me (Meta). | P1 | S | Add a section: "Share links contain your data; sending via WhatsApp passes it to Meta under their policy." Add a one-line confirm before the first WhatsApp share. |
| G3 | Hero and footer: "Nothing stored" | Drafts are stored in localStorage, and feedback is stored by email. The claim is too absolute. | P2 | S | "Nothing stored on our servers", or "Your data never leaves your browser except to compute". |
| G4 | Children (DPDP §9 and Rules) | The feedback form relies on a ticked "I am 18 or have a parent's consent". DPDP needs *verifiable* parental consent; the Terms allow under-18 use with "involvement". | P2 | M | Simplest: say the feedback form is for 18+ only, and drop the "parent's consent" alternative. |
| G5 | Terms §11 jurisdiction | "Courts in India" with no city. | P2 | S | Name a city/state (e.g. the courts at [your city]). |
| G6 | Terms §9 indemnity | Broad indemnity from free student users. It is likely unenforceable and harms trust. | P3 | S | Limit it to misuse or breach of the Terms. |
| G7 | `/compare/*` pages name GraphPad Prism and SPSS | They are factual, and the disclaimer has a no-affiliation line. Keep comparison claims verifiable and dated. | P3 | S | Add "as of <date>" to the feature tables and the ® marks once per page. |

Checked and fine: a privacy notice under the DPDP Act with data fiduciary, purposes, retention, processors, rights, grievance route
and breach clause; consent tick box before feedback; no cookies or analytics found in network traffic; disclaimer on results, Excel,
print and write-up; licences list matches `requirements.txt` and the self-hosted fonts; no OPSTAT wording in the UI (the
`/compare/opstat-alternative` route only 301-redirects to `/`; internal localStorage keys still use an `opstat-` prefix, which
users don't see).

## 8. General overview (UI/UX and theme)

- **Information architecture.** The sidebar has 7 sections, with counts and a "Data template" footer group. The home page runs hero →
  data-sheet promo → drafts → popular → by section → how it works. The structure is sound, but the hero has **4 equal-weight
  buttons** plus a search box, which is too many first choices. Keep "Start analysing" and search, and move "Example gallery" and
  "Browse all" to text links.
- **Grouping.** Analysis groups make sense. The results toolbar puts share (Share, WhatsApp) next to export (Excel, CSV,
  Print/PDF). Split it into an "Export ▾" menu and a "Share ▾" menu.
- **Clutter.** The analysis page is busy: a long info box, a counter line, 6–9 fields, 3 buttons with a shortcut hint and a draft
  note. The results add 11 chips and duplicate summaries. Advanced options (data layout, pairwise t-tests, names) could go in a
  collapsed "Options" section.
- **Green theme.** It is consistent in dark mode: deep green-black surfaces, lime accents, and green p-value highlights. Light mode
  uses a cream page (#FDFBE8) with **pure-white cards (#FFFFFF, the largest area on screen)** and lime-tinted (#EFFBD0) callouts.
  Contrast passes AA in both themes; the automated check found no failures.
- **Eye strain in light mode.** The large pure-white cards on cream and the bright lime p-value cells are the brightest parts. Tint
  the cards to roughly #FBFAF3 or #F7F8F2, and soften the significant-p fill to about #E3F1D6. The cream page has a slight yellow
  cast next to the green; a neutral off-white (#F6F7F2) would fit the green better.
- **Buttons.** The heavy offset "neo-brutalist" shadows on every button (hero, Analyse, Feedback, phone header icons) add visual
  noise. Keep the shadow on the primary action only.
- **Mobile.** No page overflows sideways. The hero graphic pushes content down; hide it or shrink it under 480 px. Phone header
  icons are clear.
- **Helpful touches to keep.** The "Which test?" wizard, plain-language errors with links to the template and converter, layout
  detection notes, the draft and "Forget my data" notice, the write-up with references, and citation text.

## Appendix: coverage

- **Crawled (200):** all 92 sitemap URLs: `/`, `/analyses` plus 8 section pages and 48 analysis pages, `/faq`, `/about`,
  `/contact`, `/validation`, `/cite`, `/changelog`, `/glossary`, `/guides` plus 15 guides, 2 `/compare/*` pages, 5 `/use-cases/*`
  pages, `/terms`, `/privacy`, `/disclaimer`, `/licenses`. Also `robots.txt`, `llms.txt`, `sitemap.xml`, `favicon.ico`,
  `/static/site.webmanifest` and `/api/version` (0.5.8).
- **Special URLs:** `/docs` and `/redoc` (blank, S3), `/openapi.json` (200), `/feedback` (403 off localhost, correct),
  `/compare/opstat-alternative` (301 → `/`), unknown pages (HTML 404 for browsers, JSON otherwise).
- **Journeys run in the browser:** Start analysing → example → Analyse → results; dark/system/light themes; upload of npk.csv →
  Insert → Analyse (U3); Clear plus typing with Tab (U4); sidebar and hero search with 30 queries (U1); Write-up; Which-test
  wizard; feedback validation (empty, no consent) and **one real "AUDIT TEST" message sent**.
- **API edge cases:** 24 analyze inputs, 6 delimiter variants, 10 upload files (including a zip bomb and an oversized file),
  malformed JSON and wrong types, and 3 large-input timings.
- **Artefacts:** the journey GIF was downloaded by Chrome as `sk-stat-audit-journeys.gif`. Phone screenshots, test scripts and
  outputs are in `C:\Users\shubh\AppData\Local\Temp\claude\s\408674339756\scratchpad\` (`m_*.png`, `edge.py`, `verify.py`,
  `rbd.py`, `mobile.py`). The search empty-state screenshot is
  `C:\Users\shubh\AppData\Local\Temp\claude-chrome-screenshots-981IbA\screenshot-1797791668879-0.png`.
- **Not covered:** every one of the 48 modules end to end in the UI (only representative modules were run), print preview, real
  iOS/Android browsers, screen-reader pass.
