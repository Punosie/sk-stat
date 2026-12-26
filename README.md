<div align="center">

<img src="app/static/logo.svg" width="72" height="72" alt="SK Stat logo">

# SK Stat

**Statistics for agricultural research** — ANOVA, C.D. and thesis-ready tables for every common field design.

[![Live app](https://img.shields.io/badge/live-sk--stat.vercel.app-2e6b3f?style=flat-square)](https://sk-stat.vercel.app)
[![CI](https://github.com/Punosie/sk-stat/actions/workflows/ci.yml/badge.svg)](https://github.com/Punosie/sk-stat/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-3776ab?style=flat-square)
![License](https://img.shields.io/badge/license-all%20rights%20reserved-555?style=flat-square)

[**Open the app**](https://sk-stat.vercel.app) · [Data template](https://sk-stat.vercel.app/#template) ·
[Report a bug](https://github.com/Punosie/sk-stat/issues/new/choose)

<sub>Created with ❤ by <b>Shubhankar</b> &amp; <b>Shashank</b> · a personal project, not for professional use</sub>

</div>

<br>

<p align="center">
  <img src="docs/images/home.png" alt="SK Stat home page" width="49%">
  <img src="docs/images/results.png" alt="RBD results with ANOVA, means, SE and C.D." width="49%">
</p>

## ✨ Highlights

| | |
|---|---|
| 📊 **56 analyses** | Designs, breeding & genetics, non-parametric, multivariate, Prism-style ANOVA and graphs |
| 📋 **One data sheet** | One row per plot — factors, `Replication`, characters. Converts Prism grouped tables |
| 🎓 **Thesis-ready output** | ANOVA, SE(m), SE(d), C.D. at 5% / 1%, C.V., letter groupings and p values; the **Thesis set** runs ANOVA, genetic parameters, correlations and path analysis from one paste |
| 📝 **Write-up** | A draft results paragraph, methods sentence and references built from your tables |
| 🔍 **Assumption checks** | Shapiro–Wilk, Levene, Bartlett and Tukey non-additivity, with one-click transformation or non-parametric alternatives |
| ✅ **Checked** | Every module is cross-checked against R, statsmodels, SciPy and published examples |
| 📤 **Export & share** | Excel, CSV, PDF, SVG / PNG graphs with ± SE(m) error bars and letter badges, copy any table into Word, or share a result as a link (the data travels in the link) |
| 🧭 **Find the right test** | A “Which test?” guide and an example gallery; every analysis has a worked example |
| 🌱 **Plan trials** | Randomized field layouts and the replications you need (power, Monte Carlo) |
| 🔒 **Private** | No login, no cookies, no analytics — data is processed in memory and not stored |

## 🚀 Quick start

**Windows** — install [Python 3.10+](https://www.python.org/downloads/) (tick *Add Python to PATH*), then double-click
`app\run.bat`. The first run installs everything; the app opens at http://127.0.0.1:8000.

**macOS / Linux**

```bash
cd app
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python server.py            # → http://127.0.0.1:8000
```

## 🧭 Using it

1. **Pick an analysis** from the menu or search for it.
2. **Enter your data** — paste from Excel, upload CSV / TSV / TXT / XLSX, or drop a file. Headings and label columns
   are read as names. Every field has an ⓘ explaining what it needs.
3. **Analyse** (or <kbd>Ctrl</kbd> + <kbd>Enter</kbd>) and **export** the results.

> [!TIP]
> Keep your data in the **standard data sheet** — one row per plot: factor columns, a `Replication` column, then one
> column per character. Every analysis reads it directly. Download the template from the app, or use
> **Convert data to template** for a Prism grouped table.

## 📚 Analyses

<details>
<summary><b>Experimental designs</b> — CRD, RBD, Latin square, factorial, split / strip / split-split plot …</summary>

<br>

Multi-character CRD / RBD (quick paste) · CRD with unequal replication · RBD · Latin square · 2- and 3-factor factorial
(CRD / RBD) · split plot · strip plot · split-split plot · pooled RBD over environments · augmented block design ·
alpha lattice (REML, adjusted means) · missing-plot estimation (RBD, Latin square) · Dunnett's test against a control · treatment contrasts · dose trends (linear,
quadratic, cubic) · ANCOVA · repeated measures.

Mean comparison by LSD / DMRT / Tukey with letter groupings — including interaction means, levels of one factor within
the other in split and strip plots (weighted-t C.D.), and Tukey-Kramer / Kramer-DMRT when replication is unequal.
</details>

<details>
<summary><b>Plant breeding &amp; genetics</b> — heritability, path analysis, line × tester, diallel, stability …</summary>

<br>

GCV, PCV, heritability and genetic advance · genotypic & phenotypic correlation · path analysis · line × tester (with
or without parents) · diallel (Griffing methods 1–4) · Eberhart & Russell stability · AMMI · GGE biplot · Mahalanobis D² with Tocher
clustering · generation mean analysis.
</details>

<details>
<summary><b>Basic statistics &amp; non-parametric tests</b></summary>

<br>

Descriptive statistics · one-sample, two-sample and paired t-tests · chi-square (contingency, goodness of fit) ·
correlation and partial correlation · simple & multiple regression · data transformation · Mann-Whitney U · Wilcoxon
signed-rank · Kruskal-Wallis · Friedman.
</details>

<details>
<summary><b>Advanced analysis &amp; graphs</b> — Prism-style ANOVA, normality, dose-response, survival</summary>

<br>

One-way ANOVA (Welch, Brown-Forsythe, Bartlett; Tukey, Dunnett, Šidák, Bonferroni, Holm-Šidák, Fisher LSD with adjusted
P and 95% CI) · two-way ANOVA (Type III, interaction, simple effects) · column statistics with Shapiro-Wilk /
D'Agostino-Pearson / Anderson-Darling · Grubbs' outlier test · Fisher's exact test · 4PL dose-response (EC50) ·
Kaplan-Meier survival with log-rank test.

Graphs: bars with SD / SEM / CI and data points, grouped bars, box plots, XY fits and survival curves.
</details>

<details>
<summary><b>Multivariate, planning &amp; 3D</b></summary>

<br>

Principal component analysis (with a rotatable 3D biplot) · probit analysis (LD50 / LC50 with fiducial limits) ·
response surface methodology (second-order model, lack of fit, stationary point, best and economic dose, 3D surface
and contour map) · field layout randomization (CRD, RBD, Latin square, split plot, factorial) with field map and field
book · replication and power planning (noncentral F, LSD power, Monte Carlo simulation).
</details>

## ⚙️ Configuration

Feedback from the in-app form is emailed when email is set up, otherwise saved to `app/data/feedback.jsonl`
(read it at http://127.0.0.1:8000/feedback on that computer). Copy `app/.env.example` to `app/.env` locally, or set
the same variables on Vercel.

| Variable | Purpose |
|---|---|
| `RESEND_API_KEY` | Send-only [Resend](https://resend.com/api-keys) key (recommended; mark it *Sensitive* on Vercel) |
| `FEEDBACK_TO` | Where feedback goes (required for email; no default) |
| `FEEDBACK_FROM` | Sender (default: `SK Stat <onboarding@resend.dev>`) |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD` | SMTP fallback instead of Resend |
| `SITE_URL` | Public address for canonical links, `sitemap.xml` and social previews (default: https://sk-stat.vercel.app) |
| `GOOGLE_SITE_VERIFICATION` | Google Search Console *HTML tag* verification code (optional) |

## 🧪 Tests

```bash
cd app
pip install -r requirements-dev.txt
python -m pytest -m "not e2e"                                   # engine + API (runs in CI)
python -m playwright install chromium && python -m pytest tests/e2e   # browser tests
```

<details>
<summary>What is checked</summary>

<br>

- **Engine** — cross-checked against statsmodels and SciPy.
- **Real data** — published datasets in `tests/data/` (R `datasets`, nlme, agridat, agricolae, drc, survival) against
  published R outputs: Yates' oats split plot, PlantGrowth Tukey HSD, ToothGrowth two-way ANOVA, drc ryegrass 4PL, aml
  log-rank and more.
- **Planning** — response surface on Heady's corn N × P trial, layout properties, and power against noncentral-F and
  simulation.
- **API** — every module with every option and bad input (always a clean 400, never a 500).
- **Browser** — every module, uploads, exports, graphs, themes, contrast, and layouts from phone to wide screens.
</details>

## 🗂️ Project layout

```
app/
├── server.py          FastAPI app: API, pages, feedback, security headers
├── modules.py         the analyses shown in the app and how their inputs are read
├── field_info.py      help text behind every ⓘ button and drop-down choice
├── fileio.py          file upload, Excel export and the data template
├── opstat_engine/     the statistics (designs, genetics, multivariate, prism, …)
├── static/            web interface (app.js, app.css) and legal pages
└── tests/             engine, API and browser tests
```

Deployed on [Vercel](https://vercel.com) from `main` (root directory `app`).

## 📝 Changelog

Release notes are on the site at [/changelog](https://sk-stat.vercel.app/changelog) and in [GitHub Releases](https://github.com/Punosie/sk-stat/releases).

## ⚖️ Legal

SK Stat is a **personal, non-commercial project and is not intended for professional use** — please check results
independently before relying on them.

[Terms of Use](https://sk-stat.vercel.app/terms) · [Privacy Policy](https://sk-stat.vercel.app/privacy) ·
[Disclaimer](https://sk-stat.vercel.app/disclaimer) · [Open-source licenses](https://sk-stat.vercel.app/licenses)

**License:** all rights reserved — see [LICENSE](LICENSE). · [Security](SECURITY.md) · [Contributing](CONTRIBUTING.md) ·
[Code of conduct](CODE_OF_CONDUCT.md)

**Contact:** [shubhankar.kaushik2003@gmail.com](mailto:shubhankar.kaushik2003@gmail.com)
