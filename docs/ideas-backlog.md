# SK Stat: what to build next (pick the numbers you want)

SK Stat already has 48 analyses: designs, breeding, non-parametric, Prism-style, planning. These are the gaps that agri MSc/PhD theses hit most often, plus improvements to the tool itself.

## A. New analyses theses still need
1. **Alpha-lattice and BIBD / incomplete block designs**
   - Standard for large variety trials (ICAR AICRP); adjusted means, efficiency vs RBD.
2. **AMMI and GGE biplot stability**
   - Complements Eberhart-Russell; publication biplots (which-won-where, mean vs stability).
3. **ANCOVA and nested / hierarchical designs**
   - Covariate-adjusted means (initial plant count, soil test); samples within plots.
4. **Heterosis, inbreeding depression and selection index**
   - Mid/better/standard heterosis with SE and t-tests; Smith-Hazel index from GCV/PCV and correlations.
5. **Agricultural economics pack**
   - Compound growth rate (CAGR), Cuddy-Della Valle instability index, Cobb-Douglas production function, B:C ratio and cost of cultivation.
6. **Extension and social-science pack**
   - Garrett ranking, Likert scale indices, knowledge/adoption index, rank-based constraint analysis.
7. **Growth curves and non-linear regression**
   - Logistic, Gompertz, exponential fits; crop growth rate, RGR, NAR from periodic samples.
8. **Hayman's diallel and mixed-model BLUPs**
   - Wr-Vr graph; REML variance components for unbalanced breeding data.

## B. Make the results more useful
9. **Plain-language interpretation**
   - "T3 gave the highest yield, significantly better than T1 and T2 at 5%", ready to paste into the results chapter.
10. **Report builder**
    - Pick tables and graphs from several runs into one Word/PDF chapter, with numbered tables and captions in ICAR/APA style.
11. **Hindi interface and explanations**
    - Hindi first, then other regional languages; hreflang for search.
12. **Reproducibility stamp**
    - Engine/NumPy/SciPy versions and a timestamp on every result and export; seeded field-layout randomization.
13. **Batch runs**
    - The same design over many sheets, locations or years in one go, with a combined summary table.

## C. Field and workflow tools
14. **Offline PWA and mobile data entry**
    - Install on the phone; record plot data in the field with no signal and analyse later.
15. **Projects saved in the browser**
    - Group drafts and results per experiment (IndexedDB), with export/import as one file to move between computers.
16. **Field book and label generator**
    - From the randomized layout: printable field book, plot labels and QR stakes.

## D. Platform and quality (from roadmap 34–45)
17. **Pre-render content pages to the CDN; lazy-load engine modules**
    - Faster cold starts; the server handles `/api/*` only.
18. **Split app.js into modules with a minify step**
    - Removes the "unused / unminified JS" Lighthouse items; easier to maintain.
19. **CI hardening**
    - E2E tests against the Vercel preview, fix the 15 known e2e failures, pip-audit, Hypothesis fuzzing for numeric edge cases.
20. **Cookie-free analytics and error tracking**
    - See which analyses are used; Privacy Policy updated first.
21. **Stricter security headers**
    - Hash-based CSP without `unsafe-inline`, COOP.

## E. Outside the code (reach and trust)
22. **Custom domain** (e.g. skstat.in) so theses can cite a permanent address.
23. **Zenodo DOI per release plus a public validation report** generated from the reference tests.
24. **Seeding content**: short YouTube walkthroughs, ResearchGate answers, agri-student groups.

## F. Companion tools beyond the analysis app (under the SK Stat name, linking back to it)

### Top picks: cheap to build, searched for, needed in every thesis
25. **Crop-season weather tool**
    - Enter the trial location and dates; daily weather comes from NASA POWER (free, no key).
    - Draws the standard "weather during the crop season" chart and table; works out growing degree days, heat units and rainfall totals.
26. **Agri calculators**
    - Fertilizer dose from a soil test, seed rate, plant population, pesticide dilution.
    - Land and yield unit converters (q/ha, kg/acre, bigha by state); each calculator is its own search page.
27. **Journal finder by NAAS score**
    - A searchable list of journals with NAAS rating, scope and links.
    - The ratings data has to be sourced and kept up to date.

### Thesis and writing
28. **Thesis formatter**
    - ICAR-style Word template with automatic table and figure numbering.
    - Citation formatter for the common Indian agri journal styles.
29. **Literature review helper**
    - Searches papers through OpenAlex or Semantic Scholar, collects abstracts, exports a review-of-literature outline.
30. **Defense slides from results**
    - Turns SK Stat results into a draft presentation.

### Lab and field
31. **Lab calculators**
    - Molarity and dilution, standard-curve fitting from spectrophotometer readings.
    - Chlorophyll, protein and soil analysis (organic carbon, available N/P/K).
32. **Offline field data app**
    - Forms per experiment with photos and GPS; syncs to the SK Stat data sheet.
33. **Breeding record keeper**
    - Pedigrees, crossing-block plans and seed inventory.

### Careers and learning
34. **Exam practice for ICAR JRF/SRF, ASRB NET and PhD entrance**
    - Question bank with timed tests; a large audience that can be pointed to the other tools.
35. **"Statistics for your agri thesis" course**
    - Short interactive lessons, each linking to the matching analysis in SK Stat.
36. **Fellowship and job tracker**
    - Deadlines for ICAR and state-university openings, fellowships and scholarships.

Accuracy rule for every new statistic: tested against R/statsmodels/SciPy or a published worked example to 5e-5.
