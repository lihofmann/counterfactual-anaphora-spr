# Experiment

| Folder | Contents |
|---|---|
| `pcibex/` | PCIbex implementation (`reading_main.js` with all items, instruction and consent pages). Contact details and the Prolific completion code are redacted. |
| `materials/` | List of all stimuli with glosses and translations (`materials.pdf`) and as a table (`items.csv`). |
| `data/raw/` | PCIbex results (`results-anonymized.csv`). |
| `data/processed/` | Preprocessed data used in the analyses. |
| `analysis/` | R scripts and knitr reports, saved model outputs (`outputs/`) and figures (`figures/`). |

## Materials

`materials/items.csv` has one row per item and condition:

| Column | Values |
|---|---|
| `section` | `target1a`, `target1b`, `filler` |
| `factor1` | Exp. 1A: antecedent type (`NI`, `name`); Exp. 1B: antecedent context (`veridical`, `nonveridical`); fillers: `good`, `medium`, `bad` |
| `factor2` | Exp. 1A: pronoun context (`factual`, `hypothetical`); Exp. 1B: pronoun context (`has`, `would`); fillers: `NA` |
| `item` | item number as in `materials.pdf` |
| `pcibex_label`, `pcibex_item` | label and item number in `pcibex/reading_main.js` and in the data |
| `context`, `target` | context and target sentence |
| `question`, `answers`, `correct` | comprehension question (if any), answer options and correct answer |

`materials.pdf` and `items.csv` are generated from `pcibex/reading_main.js` and `materials/glosses.txt` by `python3 make-materials.py`; compile `materials.tex` with XeLaTeX.

## Data and analysis pipeline

Run the scripts in `analysis/` in this order (paths are relative to `analysis/`):

1. `anonymize-raw-data.R`: turns the original PCIbex results file (not published) into `data/raw/results-anonymized.csv`. IP hashes are replaced by participant numbers; Prolific IDs and browser information are removed.
2. `data-preprocessing.R`: reads the anonymized results and writes the files in `data/processed/`.
3. `e1a-analysis.Rnw`: main analysis of Exp. 1A as reported in the paper (models, tables, figures).
4. `e1a-trial-order.Rnw`: analysis of trial-order effects in Exp. 1A.

The `.Rnw` reports load the fitted models saved in `outputs/` (the fitting code is included but commented out), so they compile without refitting; the compiled reports are included as PDFs.
