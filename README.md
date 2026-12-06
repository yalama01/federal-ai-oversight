# Human oversight in the federal AI use case inventories

Do federal agencies' public AI inventories show real human oversight for their highest-risk AI? This repository codes every rights- or safety-impacting use (2024, under OMB M-24-10) and every high-impact use (2025, under OMB M-25-21) in OMB's consolidated federal AI use case inventories on seven oversight measures, and compares agencies and years.

Write-up: [Human Oversight on Paper](https://youssefalama.com/blog/federal-ai-inventory-human-oversight)

## Headline results

- 122 of the 250 high-impact AI uses in operation in 2025 report nothing on any required practice. 101 are at VA, whose public inventory omits those columns.
- Of the 128 that answered, 16 report an established appeal process and 8 report all eight practices in place.
- Scored only on what agencies wrote in their own words, 518 of 519 uses in operation (2024 and 2025) are "on paper": the text gives no way to check per-case review, review metrics or group testing.
- For 125 uses in operation in both years, the average described-oversight score fell from 1.38 to 0.97.

## Reproduce

```sh
pip install -r requirements.txt
sh src/download.sh            # clones OMB's two inventory repositories into data/raw/
python src/prepare.py         # harmonize 2024 and 2025 into data/processed/high_impact_uses.csv
python src/code_rubric.py     # apply the codebook -> data/processed/coded_uses.csv
python src/sourcing.py        # which agencies omitted the high-impact columns
python src/analysis.py        # figures/ and data/processed/numbers.json
python src/validate.py        # rule codes vs blind hand codes
jupyter nbconvert --to notebook --execute --inplace analysis.ipynb
```

Results were produced from OMB repository commits `4a29d13` (2024) and `06c7ebe` (2025).

## Files

| Path | What it is |
|---|---|
| `analysis.ipynb` | Walk-through of every number and figure |
| `codebook_inventory.md` | The seven measures, grades, coding rules and limits |
| `src/` | Pipeline scripts |
| `data/processed/coded_uses.csv` | One row per high-risk use, with practice statuses and rubric scores |
| `data/processed/linked_2024_2025.csv` | Uses matched across years |
| `data/processed/validation_*.csv` | Development sample, blind hand codes, agreement |
| `figures/` | Charts used in the write-up |

## Limits

The inventories are agencies' self-reports; this codes what they say, not what they do. Free text is coded with keyword rules validated against one coder's blind hand coding (see the codebook). The 2025 inventory predates the M-25-21 compliance deadline of April 3, 2026.

## License

Code: MIT. Data derived from public-domain U.S. government records.
