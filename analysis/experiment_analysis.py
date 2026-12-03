"""
Experiment analysis toolkit, run on real session data from the dbt mart `fct_sessions`.

The public dataset contains no real A/B test, so this script does three honest things:

1. Power analysis   - how many sessions per group are needed to detect a given uplift
                      in session conversion rate.
2. A/A test         - splits real sessions into two groups with a deterministic hash
                      (exactly how an experiment platform assigns users), then checks
                      sample ratio mismatch (SRM) and confirms there is no significant
                      difference. This validates the assignment and the test pipeline.
3. Simulated uplift - adds a known +X% uplift to the treatment group to show the
                      test detects it. Clearly labelled as simulated in all output.

Usage:
    python analysis/experiment_analysis.py --project YOUR_GCP_PROJECT_ID
    python analysis/experiment_analysis.py --csv sessions.csv      # offline
"""

from __future__ import annotations

import argparse
import hashlib
from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize, proportions_ztest, confint_proportions_2indep

ALPHA = 0.05
POWER = 0.80


# ---------- Data ----------

def load_sessions_from_bigquery(project: str, dataset: str) -> pd.DataFrame:
    from google.cloud import bigquery

    client = bigquery.Client(project=project)
    sql = f"""
        select session_id, traffic_source, purchased
        from `{project}.{dataset}.fct_sessions`
    """
    return client.query(sql).to_dataframe()


def assign_group(session_id, salt: str = "aa-test-2026") -> str:
    """Deterministic 50/50 assignment, the same way experiment platforms bucket users."""
    digest = hashlib.md5(f"{salt}:{session_id}".encode()).hexdigest()
    return "treatment" if int(digest, 16) % 2 else "control"


# ---------- Statistics ----------

def required_sample_size(baseline_rate: float, relative_uplift: float,
                         alpha: float = ALPHA, power: float = POWER) -> int:
    """Sessions needed per group to detect `relative_uplift` on `baseline_rate`."""
    target = baseline_rate * (1 + relative_uplift)
    effect = proportion_effectsize(target, baseline_rate)
    n = NormalIndPower().solve_power(effect_size=effect, alpha=alpha, power=power, alternative="two-sided")
    return int(np.ceil(n))


def srm_check(n_control: int, n_treatment: int, expected_split: float = 0.5) -> float:
    """Chi-square test for sample ratio mismatch. A p-value below 0.001 means assignment is broken."""
    total = n_control + n_treatment
    expected = [total * expected_split, total * (1 - expected_split)]
    return stats.chisquare([n_control, n_treatment], f_exp=expected).pvalue


@dataclass
class TestResult:
    rate_control: float
    rate_treatment: float
    relative_lift: float
    p_value: float
    ci_low: float
    ci_high: float

    def significant(self, alpha: float = ALPHA) -> bool:
        return self.p_value < alpha


def two_proportion_test(conv_c: int, n_c: int, conv_t: int, n_t: int) -> TestResult:
    """Two-sided z-test on conversion rates plus a 95% CI for the absolute difference."""
    _, p = proportions_ztest([conv_t, conv_c], [n_t, n_c], alternative="two-sided")
    low, high = confint_proportions_2indep(conv_t, n_t, conv_c, n_c, compare="diff", method="wald")
    rc, rt = conv_c / n_c, conv_t / n_t
    return TestResult(rc, rt, (rt - rc) / rc if rc else float("nan"), p, low, high)


def summarise(df: pd.DataFrame) -> tuple[int, int, int, int]:
    g = df.groupby("group")["purchased"].agg(["sum", "count"])
    return (int(g.loc["control", "sum"]), int(g.loc["control", "count"]),
            int(g.loc["treatment", "sum"]), int(g.loc["treatment", "count"]))


def simulate_uplift(df: pd.DataFrame, relative_uplift: float, seed: int = 42) -> pd.DataFrame:
    """SIMULATION ONLY: converts extra treatment sessions to create a known uplift."""
    rng = np.random.default_rng(seed)
    out = df.copy()
    is_t = out["group"] == "treatment"
    base_rate = out.loc[is_t, "purchased"].mean()
    p_flip = base_rate * relative_uplift / (1 - base_rate)       # keeps the expected lift exact
    candidates = is_t & ~out["purchased"]
    out.loc[candidates, "purchased"] = rng.random(candidates.sum()) < p_flip
    return out


# ---------- Report ----------

def print_result(title: str, r: TestResult) -> None:
    print(f"\n{title}")
    print(f"  control conversion   : {r.rate_control:.4%}")
    print(f"  treatment conversion : {r.rate_treatment:.4%}")
    print(f"  relative lift        : {r.relative_lift:+.2%}")
    print(f"  p-value              : {r.p_value:.4f}  -> {'significant' if r.significant() else 'not significant'}")
    print(f"  95% CI (abs. diff)   : [{r.ci_low:+.4%}, {r.ci_high:+.4%}]")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", help="GCP project that holds the dbt marts")
    ap.add_argument("--dataset", default="ecommerce_analytics_marts")
    ap.add_argument("--csv", help="Offline alternative: CSV with session_id, purchased")
    ap.add_argument("--uplift", type=float, default=0.05, help="Relative uplift to simulate (0.05 = +5%%)")
    args = ap.parse_args()

    if args.csv:
        df = pd.read_csv(args.csv)
    elif args.project:
        df = load_sessions_from_bigquery(args.project, args.dataset)
    else:
        ap.error("give --project or --csv")

    df["purchased"] = df["purchased"].astype(bool)
    df["group"] = df["session_id"].map(assign_group)

    baseline = df["purchased"].mean()
    print(f"Sessions: {len(df):,}   baseline conversion: {baseline:.4%}")

    print("\n1) POWER ANALYSIS (sessions needed per group, alpha=0.05, power=0.80)")
    for lift in (0.02, 0.05, 0.10):
        print(f"  detect {lift:+.0%} relative uplift -> {required_sample_size(baseline, lift):,}")

    c_conv, c_n, t_conv, t_n = summarise(df)
    p_srm = srm_check(c_n, t_n)
    print(f"\n2) A/A TEST ON REAL DATA\n  SRM check p-value: {p_srm:.4f} -> {'OK' if p_srm >= 0.001 else 'SAMPLE RATIO MISMATCH'}")
    print_result("  Result (expected: not significant)", two_proportion_test(c_conv, c_n, t_conv, t_n))

    sim = simulate_uplift(df, args.uplift)
    print_result(f"3) SIMULATED +{args.uplift:.0%} UPLIFT (simulation, not a real experiment)",
                 two_proportion_test(*summarise(sim)))


if __name__ == "__main__":
    main()
