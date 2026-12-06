"""Compare the rule-based text codes with blind hand codes on a held-out sample."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
M = ["who", "override", "case", "metrics", "audits", "recourse", "checks"]


def kappa(a, b):
    """Cohen's kappa, unweighted."""
    a, b = pd.Series(a).reset_index(drop=True), pd.Series(b).reset_index(drop=True)
    po = (a == b).mean()
    cats = sorted(set(a) | set(b))
    pe = sum((a == c).mean() * (b == c).mean() for c in cats)
    return float("nan") if pe == 1 else (po - pe) / (1 - pe)


def main():
    hand = pd.read_csv(PROC / "validation_hand_codes.csv").set_index("row_id")
    coded = pd.read_csv(PROC / "coded_uses.csv", low_memory=False).set_index("row_id")
    rows = []
    for m in M:
        h, r = hand[m], coded.loc[hand.index, f"{m}_described"]
        rows.append({"measure": m, "n": len(h), "agreement": round((h == r).mean(), 2),
                     "kappa": round(kappa(h, r), 2), "hand_mean": round(h.mean(), 2), "rule_mean": round(r.mean(), 2)})
    out = pd.DataFrame(rows)
    ht, rt = hand[M].sum(axis=1), coded.loc[hand.index, [f"{m}_described" for m in M]].sum(axis=1)
    print(out.to_string(index=False))
    print("total score: mean abs diff", round((ht - rt).abs().mean(), 2), " hand mean", round(ht.mean(), 2), " rule mean", round(rt.mean(), 2))
    out.to_csv(PROC / "validation_agreement.csv", index=False)
    dis = [(i, m, hand.loc[i, m], coded.loc[i, f"{m}_described"]) for i in hand.index for m in M
           if hand.loc[i, m] != coded.loc[i, f"{m}_described"]]
    print("disagreements:", dis)
    import sys; sys.path.insert(0, str(ROOT / "src"))
    from code_rubric import grade
    hg = [grade(t, m) for t, m in zip(ht, hand[["case", "metrics", "audits"]].sum(axis=1))]
    rg = coded.loc[hand.index, "grade_described"].tolist()
    print("grade agreement:", sum(a == b for a, b in zip(hg, rg)), "/", len(hg), set(hg), set(rg))


if __name__ == "__main__":
    main()
