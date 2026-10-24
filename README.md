# SK Stat

_Created with ❤ by **Shubhankar** & **Shashank**._

Free statistical analysis for agricultural research workers — experimental designs, breeding and genetics,
advanced analyses with publication graphs, 3D response surfaces and trial planning.

## Folder layout
- `app/` — the tool (Python engine + web UI), 46 analyses

## Run it (Windows)
1. Install Python 3.10+ from python.org (tick "Add Python to PATH").
2. Double-click `app\run.bat` (first run installs packages).
3. Open http://127.0.0.1:8000

Mac/Linux: `cd app && pip install -r requirements.txt && python server.py`

## Using it
- **Quick paste:** choose *CRD / RBD — many characters*, enter the number of treatments, replications and
  characters, and paste the raw Excel sheet (headings and Treatment / Replication columns included, rows in
  any order). The layout is identified automatically; output gives mean, SD, SE, t values, ANOVA, SE(m),
  SE(d), C.D. 5% / 1% and C.V. for every character.
- **Data entry:** paste from Excel, **Upload file** (CSV, TSV, TXT, Excel .xlsx with sheet choice), or drop a
  file on a data box. Headings and label columns are detected; a live status line shows rows × columns.
- **Results:** export to Excel, CSV or PDF, copy any table into Word; graphs download as SVG or PNG.
- **Plan before sowing:** randomize the field layout (field map + field book), and find how many replications
  give 80% / 90% power for your C.V. — exact power confirmed by Monte Carlo simulation of the trial.
- **3D:** response surfaces for two factors (e.g. N × P) rotate with the mouse, a finger or the arrow keys, switch to
  a contour map, and mark the optimum dose; PCA shows the first three components in a rotatable 3D biplot.
- Light / dark / system theme; works on phones; your inputs are remembered in the browser only.

## Run tests
`cd app && pip install -r requirements-dev.txt && python -m playwright install chromium && python -m pytest`

- `tests/test_engine.py` — engine cross-checks against statsmodels / scipy.
- `tests/test_realdata.py`, `tests/test_new_modules.py`, `tests/test_advanced.py` — real published datasets in
  `tests/data/` (R `datasets`, nlme, agridat, agricolae, drc, survival) checked against statsmodels, scipy and
  published R outputs (e.g. Yates' 1935 oats split plot, PlantGrowth Tukey HSD, ToothGrowth two-way ANOVA,
  drc ryegrass 4PL, aml log-rank, Kruskal-Wallis / Friedman / Wilcoxon examples from R's documentation).
- `tests/test_planning.py` — response surface vs statsmodels on Heady's corn N × P trial, layout properties
  (each treatment once per block / row / column, reproducible seed, uniform randomization) and power vs
  statsmodels' noncentral-F power and an independent simulation.
- `tests/test_api_smoke.py` — every module with every option, Windows line endings, and bad input
  (must be a clean 400, never a 500).
- `tests/e2e/` — Playwright browser tests: every module, uploads, exports, graphs, themes, WCAG contrast,
  and no element outside the screen at phone, tablet, laptop and wide sizes. Skip them with `-m "not e2e"`.

The server logs the duration of every analysis request and flags requests over 1 s as `SLOW`.

## Modules
Basic: descriptive, one-sample / two-sample / paired t, chi-square (contingency, goodness of fit),
correlation matrix, partial correlation, simple & multiple regression, data transformation.
Non-parametric: Mann-Whitney U, Wilcoxon signed-rank, Kruskal-Wallis, Friedman.
Designs: multi-character CRD / RBD (quick paste), CRD (unequal r), RBD, Latin square, 2/3-factor factorial
(CRD/RBD), split plot, strip plot, split-split plot, pooled RBD over environments, augmented block design,
missing-plot estimation (RBD, Latin square). LSD / DMRT / Tukey with letter groupings, including interaction
means, levels of one factor within the other in split and strip plots (weighted-t C.D.), and Tukey-Kramer /
Kramer-DMRT / pairwise LSD when replication is unequal.
Genetics: GCV/PCV/heritability/genetic advance, genotypic & phenotypic correlation, path analysis,
Line × Tester (with/without parents), diallel analysis (Griffing methods 1–4), Eberhart & Russell stability,
Mahalanobis D² with Tocher clustering, generation mean analysis.
Multivariate & other: principal component analysis, probit analysis (LD50 / LC50 with fiducial limits).
Planning, simulation & 3D: response surface methodology (second-order model, lack of fit, stationary point,
best and economic optimum dose, 3D surface and contour map), field layout randomization (CRD, RBD, Latin square,
split plot, factorial) with field map and field book, replication and power planning (noncentral F and LSD
power, Monte Carlo simulation), 3D PCA biplot.
Advanced analysis & graphs: one-way ANOVA (Welch, Brown-Forsythe, Bartlett; Tukey, Dunnett, Šidák,
Bonferroni, Holm-Šidák, Fisher LSD with adjusted P and 95% CI), two-way ANOVA (Type III, interaction,
simple effects), column statistics with Shapiro-Wilk / D'Agostino-Pearson / Anderson-Darling normality tests,
Grubbs' outlier test, Fisher's exact test, dose-response 4PL curve fitting (EC50), Kaplan-Meier survival with
log-rank test. Graphs: bars with SD / SEM / CI and data points, grouped bars, box plots, XY fits, survival curves.

## Feedback
Use **Feedback** in the app (header or help dialog) to request a feature, report a bug or share feedback.

- **Email (recommended):** set `RESEND_API_KEY` — a send-only [Resend](https://resend.com/api-keys) key — and messages
  are emailed to `FEEDBACK_TO`. Locally, copy `app/.env.example` to `app/.env`; on Vercel, add the same variables
  (mark the key *Sensitive*). SMTP (`SMTP_HOST`, `SMTP_USER`, `SMTP_PASSWORD`) works as a fallback.
- **Without email:** messages are saved in `app/data/feedback.jsonl`; open http://127.0.0.1:8000/feedback on that
  computer to read them.

## Legal
SK Stat is a personal, non-commercial project and is not intended for professional use. The app serves its
[Terms of Use](/terms), [Privacy Policy](/privacy), [Disclaimer](/disclaimer) and [open-source licenses](/licenses)
(sources in `app/static/legal/`). Contact: shubhankar.kaushik2003@gmail.com

## License
All rights reserved — see [LICENSE](LICENSE). Security reports: [SECURITY.md](SECURITY.md).
Contributing: [CONTRIBUTING.md](CONTRIBUTING.md) · [Code of conduct](CODE_OF_CONDUCT.md).
