# Processing anaphora in counterfactual discourse

Materials, data and analyses for

> Hoeks, Morwenna & Lisa Hofmann. Processing anaphora in counterfactual discourse. *Experiments in Linguistic Meaning* (ELM).

The study is a self-paced reading experiment in German with two sub-experiments that were run in the same session:

- **Experiment 1A** (reported in the paper): pronouns with negated indefinite vs. negated proper-name antecedents, in veridical vs. non-veridical (irrealis) pronoun contexts.
- **Experiment 1B** (not reported in the paper; see `presentations/`): pronouns with indefinite antecedents in veridical vs. non-veridical contexts, crossed with veridical vs. non-veridical pronoun contexts.

## Repository structure

| Folder | Contents |
|---|---|
| [`experiment/`](experiment/) | Everything about the experiment: PCIbex scripts, materials, data and analyses (see [`experiment/README.md`](experiment/README.md)). |
| `paper/` | The ELM paper (LaTeX source and PDF; will be added with the final version). |
| [`presentations/`](presentations/) | Abstract, poster and handout, including results of Exp. 1B. |

## Cross-references

- The design, materials and procedure of Exp. 1A are described in §3 of the paper; [`experiment/materials/materials.pdf`](experiment/materials/materials.pdf) lists all items of Exp. 1A and 1B and the fillers.
- The models reported in the paper are documented in [`experiment/analysis/e1a-analysis.pdf`](experiment/analysis/e1a-analysis.pdf).
- Exp. 1B is presented in the abstract, poster and handout in [`presentations/`](presentations/).

## License

Copyright © 2026 Morwenna Hoeks and Lisa Hofmann.

- **Data, materials, paper and presentations** are licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/) ([`LICENSE`](LICENSE)). Please cite the paper when you reuse them.
- **Code** (the R scripts and knitr reports in `experiment/analysis/`, `experiment/materials/make-materials.py` and the PCIbex scripts in `experiment/pcibex/`) is licensed under the [MIT License](LICENSE-code).
- **Third-party files** keep their own licenses: the Lato fonts in `presentations/26-ELM-poster/Lato/` (SIL Open Font License, [`OFL.txt`](presentations/26-ELM-poster/Lato/OFL.txt)) and the Gemini beamer theme in `presentations/26-ELM-poster/` (MIT License, [`LICENSE-gemini.md`](presentations/26-ELM-poster/LICENSE-gemini.md)).
