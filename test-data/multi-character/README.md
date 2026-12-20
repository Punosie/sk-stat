# Test data: split-split plot, two characters (made-up cotton trial)

4 varieties (main plot) x 3 planting geometries (sub plot) x 3 nitrogen levels (sub-sub plot), 3 replications.
Characters: Plant height (cm) and Bolls per plant. Values are simulated (seed 2026), not from a real trial.

Open https://sk-stat.vercel.app/#splitsplit, then:
- Main plot levels 4, Sub plot levels 3, Sub-sub plot levels 3; factor names `Variety, Geometry, Nitrogen`.

Way 1, table layout: open `splitsplit_blocks_per_character.txt` (or the "Blocks per character" sheet of the
xlsx), copy everything, paste into the data box and click Analyse. You should get two tabs:
Plant height and Bolls per plant.

Way 2, one row per plot: copy all of `splitsplit_one_row_per_plot.tsv` (or the "One row per plot" sheet),
headings included, and paste. Levels and names are taken from the sheet; the level boxes are ignored.

Both ways should give the same numbers for each character. Each tab should also match pasting that character's
block on its own.

# More analyses (v0.5.7): real published data sets plus a transformed second character

The second character is a transform of the first (log or square root, rounded to 4 decimals), so you can
check each tab against the same analysis run on that block alone. Paste, or use Upload file on the data box.

| Analysis | Open | Settings | Data box | Other box |
|---|---|---|---|---|
| Latin square | `/#lsd` | — | `latin_square_values_2_characters.txt` | Treatment labels: `latin_square_treatment_letters.txt` |
| Line x Tester | `/#lxt` | Lines 5, Testers 3 | `line_x_tester_crosses_2_characters.txt` | Parents: `line_x_tester_parents_2_characters.txt` |
| Diallel | `/#diallel` | Parents 6, Method 2 | `diallel_method2_2_characters.txt` | — |
| Augmented | `/#augmented` | — | `augmented_2_characters.tsv` (columns Block, Entry, TSW, Log TSW) | — |

Sources: OrchardSprays (R datasets), agricolae LxT, Grover diallel (agridat), Kling augmented (agridat).
Each analysis should show two tabs. Try leaving the Line x Tester parents box empty too (that should still work),
or giving it only one block (that should give a clear error).

Also try the data template: download it from the Template page, then upload its "Table layout" sheet into
Factorial (levels 2, 3). You should get two tabs, Yield and Plant height.
