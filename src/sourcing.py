"""Parse OMB's data_sourcing_summary.md to find, for each agency, which
2025 high-impact practice columns were missing from its public inventory."""
import re
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "raw" / "inv2025" / "Validation" / "data_sourcing_summary.md"
HI_COLS = ["hi_testing_conducted", "hi_assessment_completed", "hi_potential_impacts", "hi_independent_review",
           "hi_ongoing_monitoring", "hi_training_established", "hi_failsafe_presence", "hi_appeal_process",
           "hi_public_consultation"]


def main():
    text = SRC.read_text()
    rows = []
    for block in re.split(r"\n### ", text)[1:]:
        name = block.splitlines()[0].strip()
        m = re.search(r"\(([A-Z&]+)\)", name)
        blank = set(re.findall(r"\|\s*-?\s*\|\s*\*\*(\w+)\*\*\s*\|\s*\|\s*Yes\s*\|", block))
        rows.append({"agency_name": name, "abbr": m.group(1) if m else None,
                     "hi_cols_missing": sum(c in blank for c in HI_COLS),
                     "missing_cols": ";".join(c for c in HI_COLS if c in blank)})
    out = pd.DataFrame(rows)
    out.to_csv(ROOT / "data" / "processed" / "agency_hi_columns_missing.csv", index=False)
    return out


if __name__ == "__main__":
    o = main()
    print(o[o.hi_cols_missing > 0].to_string())
