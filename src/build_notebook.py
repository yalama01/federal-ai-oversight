"""Write analysis.ipynb. Execute it with:
    jupyter nbconvert --to notebook --execute --inplace analysis.ipynb
"""
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
nb = nbf.v4.new_notebook()
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell

nb.cells = [
    md("""# Human oversight in the federal AI use case inventories, 2024 and 2025

This notebook reproduces every number and figure in the write-up. It asks one question: when federal agencies report their highest-risk AI uses, can an outsider tell from the report whether real human oversight exists?

**Data.** OMB's consolidated inventories, cloned from OMB's GitHub repositories:
[2024](https://github.com/ombegov/2024-Federal-AI-Use-Case-Inventory) (`2024_consolidated_ai_inventory_raw_v2.csv`, 2,133 uses) and
[2025](https://github.com/ombegov/2025-Federal-Agency-AI-Use-Case-Inventory) (`2025_individually_reported_AI_use_cases.csv`, 3,611 uses).

**Method.** Each rights- or safety-impacting (2024) or high-impact (2025) use is coded on seven oversight measures, adapted from the "Human in the Loop, on Paper" codebook. See `codebook_inventory.md`.

Run order: `src/prepare.py` → `src/code_rubric.py` → `src/sourcing.py` → `src/analysis.py` → `src/validate.py`. The cells below call them."""),
    code("""import json, subprocess, sys
import pandas as pd
from IPython.display import Image, display
pd.set_option("display.width", 200, "display.max_colwidth", 120)
for step in ["prepare", "code_rubric", "sourcing", "analysis"]:
    subprocess.run([sys.executable, "-I", f"src/{step}.py"], check=True, capture_output=True)
c = pd.read_csv("data/processed/coded_uses.csv", low_memory=False)
n = json.load(open("data/processed/numbers.json"))
c.groupby(["year", "stage"]).size().unstack()"""),
    md("""## 1. What the forms ask

The 2024 form (M-24-10) asked agencies, among other things, whether the AI can make a decision **without direct human involvement**, and to **explain** in their own words when no appeal or opt-out was offered.

The 2025 form (M-25-21) asks about eight minimum practices, all as multiple choice (Yes / In progress / Not applicable / CAIO waived). The only free-text field about risk is "potential impacts". There is no question on who reviews outputs, whether they can overrule the system, or how often they do."""),
    code("""d24 = pd.read_csv("data/raw/inv2024/data/2024_consolidated_ai_inventory_raw.csv", nrows=0).columns
d25 = pd.read_csv("data/raw/inv2025/Data/2025_individually_reported_AI_use_cases.csv", nrows=0).columns
print("2024 practice columns:", [x for x in d24 if x[:2].isdigit() and 51 <= int(x.split('_')[0]) <= 67])
print("2025 practice columns:", [x for x in d25 if x.startswith("hi_")])"""),
    md("## 2. How many high-risk uses report anything at all"),
    code("""Image("figures/fig1_practice_status.png", width=760)"""),
    code("""iu = c[c.in_use]
pd.crosstab([iu.year, iu.agency], iu.p_appeal, margins=True)"""),
    md("""Who left the 2025 fields blank? OMB's sourcing notes list, for each agency, which columns its public inventory did not include."""),
    code("""miss = pd.read_csv("data/processed/agency_hi_columns_missing.csv")
miss[miss.hi_cols_missing > 0][["agency_name", "hi_cols_missing"]]"""),
    md("""In 2024, most of the blank rows are uses that got a one-year **extension** (VA, SSA) or DOJ rows with no practice answers in the consolidated file."""),
    code("""i24 = iu[iu.year == 2024].assign(answered=lambda d: d.p_appeal.ne("Blank") | d.p_impact_assessment.ne("Blank"))
pd.crosstab(i24.agency, [i24.p_extension, i24.answered])"""),
    code("""Image("figures/fig2_appeal_by_agency.png", width=760)"""),
    md("## 3. Copy and paste"),
    code("""i25 = iu[iu.year == 2025]
i25.txt_impacts.value_counts().head(5)"""),
    code("""c[c.text_all.fillna("").str.contains("FDA-cleared medical device to assist clinicians", regex=False)].groupby(["year", "agency"]).size()"""),
    md("## 4. Rubric scores"),
    code("""Image("figures/fig3_rubric_scores.png", width=760)"""),
    code("""M = ["who", "override", "case", "metrics", "audits", "recourse", "checks"]
pd.concat({k: iu.groupby("year")[[f"{m}_{k}" for m in M]].mean().round(2).set_axis(M, axis=1) for k in ["described", "claimed"]})"""),
    code("""pd.concat({k: pd.crosstab(iu.year, iu[f"grade_{k}"]) for k in ["described", "claimed"]}, axis=1)"""),
    md("""The uses that reach "partly measurable" on the claimed score, and the ones with the most detailed free text:"""),
    code("""cols = ["year", "agency", "use_case_name", "total_described", "total_claimed", "grade_claimed"]
iu.sort_values(["total_described", "total_claimed"], ascending=False)[cols].head(15)"""),
    md("""## 5. Validation of the automated coding

Rules were developed on one random sample of 40 and checked against blind hand coding of a different random sample of 50."""),
    code("""out = subprocess.run([sys.executable, "-I", "src/validate.py"], capture_output=True, text=True).stdout
print(out.split("disagreements")[0]); print(out.splitlines()[-1])"""),
    md("""## 6. Headline numbers used in the write-up"""),
    code("""n"""),
]
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, ROOT / "analysis.ipynb")
print("wrote analysis.ipynb")
