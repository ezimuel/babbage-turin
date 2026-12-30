# Decoding Babbage's 1840 Punched Cards

Companion code and reproducibility data for **Decoding Babbage's 1840 Punched Cards: A Computational Archaeology of the Analytical Engine**, by [Enrico Zimuel](https://www.zimuel.it/), University of Turin.

This repository reconstructs hypothetical arithmetic execution traces for the punched cards associated with Charles Babbage's 1840 visit to Turin. It investigates whether historically motivated numerical algorithms are compatible with the observed operation-card inventory and, in one case, the recorded card-number order.

The reconstructions use the reported number-card value `3.1415926535897932384` as a reference. They are computational hypotheses, not a definitive identification of Babbage's intended program or a mechanical simulation of the Analytical Engine.

## Requirements

- Python 3 (tested with Python 3.13.5).
- No third-party libraries, package installation, network access or external data are required. The script uses the Python standard library: `fractions`, `decimal`, `collections`, `pathlib` and `csv`.

## Reproduce the results

Download or clone this repository, open a terminal in its root directory and run:

```bash
python reconstruct_traces.py
```

On Windows, if `python3` is not available, use `py -3 reconstruct_traces.py` (or `python reconstruct_traces.py` with Python 3 installed).

The script builds all five reconstructions using exact rational arithmetic (`fractions.Fraction`), checks their operation counts and mathematical results, and writes the ten CSV files alongside the script. Existing CSV files of the same names are overwritten. It also checks the H3 card order and verifies which card identifiers are used. The output lists operation counts, unused candidate operation cards, signed reference discrepancies, and the exact and decimal values of the three distinct approximations.

Run without Python's `-O` or `-OO` optimization flags so that the built-in assertions remain active. A successful run terminates without an assertion error.

## Repository contents

| File | Description |
| --- | --- |
| `reconstruct_traces.py` | Reconstruction, exact arithmetic, validation and CSV generation |
| `H1_direct.csv` | H1: direct 12-term Gregory–Leibniz implementation |
| `H1_direct_inputs.csv` | H1 initial store |
| `H2_split.csv` | H2: split arctangent implementation (six terms per expansion) |
| `H2_split_inputs.csv` | H2 initial store |
| `H3_ordered_pairs.csv` | H3: paired Gregory–Leibniz implementation preserving recorded card-number order |
| `H3_ordered_pairs_inputs.csv` | H3 initial store |
| `H4a_wallis_preloaded.csv` | H4a: six-factor Wallis product with preloaded squares |
| `H4a_wallis_preloaded_inputs.csv` | H4a initial store |
| `H4b_wallis_differences.csv` | H4b: six-factor Wallis product with squares generated using preloaded first differences |
| `H4b_wallis_differences_inputs.csv` | H4b initial store |
| `README.md` | Documentation and article reference |
| `.gitignore` | Excludes Python cache and local environment files |

## Expected results

All discrepancies below use the reported reference value on card 24 and are expressed on the pi/4 scale. The displayed decimals are rounded to 20 decimal places; the CSV files retain exact rational results as well.

| Reconstruction | Division | Addition | Subtraction* | Total steps | Signed discrepancy |
| --- | ---: | ---: | ---: | ---: | ---: |
| H1 — Direct Gregory–Leibniz | 13 | 5 | 7 | 25 | 0.02079747191561535516 |
| H2 — Split arctangents | 13 | 5 | 7 | 25 | 0.00000776642805054478 |
| H3 — Paired Gregory–Leibniz | 13 | 5 | 7 | 25 | 0.02079747191561535516 |
| H4a — Wallis, preloaded squares | 13 | 0 | 7 | 20 | 0.02960561539710810147 |
| H4b — Wallis, first differences | 13 | 5 | 7 | 25 | 0.02960561539710810147 |

\* Including the two Subtr Return cards, treated conditionally as arithmetic subtraction.

H1, H2, H3 and H4b use all 25 candidate operation cards. H4a is a partial-inventory baseline and leaves cards 6, 12, 17, 20 and 23 unused. H3 preserves the recorded order of candidate operation-card identifiers (1–23, 27, 28). The other full-inventory traces do not impose that order.

The three distinct approximation values printed at the end of the run are:

| Quantity | Exact value | Decimal value |
| --- | --- | --- |
| H1/H3 Gregory–Leibniz partial sum (pi/4 scale) | `255865444/334639305` | `0.76460069148183295444` |
| H2 split arctangent partial sum (pi/4 scale) | `21940173935/27935373312` | `0.78539039696939776482` |
| H4a/H4b Wallis product (pi scale) | `2097152/693693` | `3.02317019200136083253` |

## CSV format

Each trace CSV contains one row per hypothetical arithmetic step. Together, the five traces contain 120 steps. The associated `_inputs.csv` files contain the initial values of the hypothetical store columns used by that implementation.

| Trace column | Meaning |
| --- | --- |
| `step` | Execution step, starting at 1 |
| `card` | Physical card identifier used in the manuscript |
| `observed_class` | Reported classification: `/`, `+`, `-`, `-R` (Subtr Return), or `?` (unidentified) |
| `assumed_arithmetic` | Arithmetic operation performed in the reconstruction: `/`, `+` or `-` |
| `left_column` | Store column supplying the left operand |
| `right_column` | Store column supplying the right operand |
| `destination_column` | Store column receiving the result |
| `exact_result` | Exact integer or rational number in numerator/denominator form |
| `decimal_result` | Result rounded to 20 decimal places |
| `description` | Explanation of the computation |

Initial-store CSVs have two columns: `column` (a hypothetical store identifier such as `V0`) and `exact_initial_value` (an integer or rational number). These files are generated by the script from its input definitions; they are not read as external inputs. To change the assumptions for an experiment, modify the corresponding input definitions in `build()`.

## Historical assumptions and limitations

- Card numbers are treated as identifiers from the manuscript, not as an independently authenticated original execution sequence.
- Cards 1, 17 and 23 are unidentified; the reconstructions conditionally assign them subtraction, addition and addition, respectively. These assignments are not confirmed physical decodings.
- Cards 22 and 27 are classified as Subtr Return; only their assumed arithmetic subtraction is modelled. Any additional mechanical or state effects are not simulated.
- Card 24 supplies the reported numerical reference. Blank cards 25 and 26 are excluded from arithmetic execution.
- The original variable cards are absent. Store addresses and initial values, other than the reported value of pi, are hypothetical. The script preserves operand values and uses fresh result columns for each arithmetic step.
- Each trace uses a candidate operation card at most once. Actual Analytical Engine designs could reuse operation cards, and the original execution count is unknown.
- Exact rational arithmetic is a modern verification method, not a model of historical decimal scaling, rounding, card-reader timing or mill/store mechanics.

The CSVs are reconstructed computational data, not primary-source transcriptions of Babbage's manuscripts or photographic evidence. Compatibility with the inventory or recorded order does not establish historical intent.

## Citation

Please cite the companion article when using this code or its generated data:

> Zimuel, Enrico. *Decoding Babbage's 1840 Punched Cards: A Computational Archaeology of the Analytical Engine*. Manuscript, University of Turin. arXiv submission planned; identifier pending.

The arXiv identifier, publication year and version-specific URL will be added to this section once assigned. No arXiv identifier or DOI is currently specified.

Provisional BibTeX entry:

```bibtex
@unpublished{zimuelBabbageTurin,
  author = {Zimuel, Enrico},
  title  = {Decoding {Babbage}'s 1840 Punched Cards: A Computational Archaeology of the Analytical Engine},
  note   = {Manuscript, University of Turin; arXiv identifier pending}
}
```

## Author

[Enrico Zimuel](https://www.zimuel.it/) — University of Turin.
