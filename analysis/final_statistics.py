"""Final-report statistics. Run: python3 analysis/final_statistics.py.

Uses Python's standard library; no requests are pooled between runs.
Student-t probabilities use a continued fraction for the regularized beta
function, and quantiles use bisection. Numerical reference checks are in
test_final_statistics.py. All differences are first setup minus second.
"""

import csv
import math
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
METRICS = ("mean_ms", "throughput_rps", "p95_ms", "p99_ms",
           "exec_mean_ms", "overhead_ms", "cost_per_million_usd")
COMPARISONS = (
    ("RQ1", "api-512", "api-1769"),
    ("RQ1", "cpu-512", "cpu-1769"),
    ("RQ1", "data-512", "data-1769"),
    ("RQ2", "cpu-1024-low", "cpu-1024-high"),
    ("RQ3", "api-1024", "data-1024"),
    ("RQ3", "data-1024", "cpu-1024"),
)


def beta_fraction(a, b, x):
    """Modified Lentz continued fraction; fail rather than return unconverged."""
    tiny = 1e-300
    c = 1.0
    d = 1 - (a + b) * x / (a + 1)
    d = 1 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 501):
        for aa in (m * (b - m) * x / ((a + 2*m - 1) * (a + 2*m)),
                   -(a + m) * (a + b + m) * x / ((a + 2*m) * (a + 2*m + 1))):
            d = 1 + aa * d
            c = 1 + aa / c
            d = 1 / (d if abs(d) > tiny else tiny)
            c = c if abs(c) > tiny else tiny
            delta = d * c
            h *= delta
        if abs(delta - 1) < 3e-14:
            return h
    raise ArithmeticError("Incomplete beta continued fraction did not converge")


def regularized_beta(x, a, b):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
                     + a * math.log(x) + b * math.log1p(-x))
    if x < (a + 1) / (a + b + 2):
        return front * beta_fraction(a, b, x) / a
    return 1 - front * beta_fraction(b, a, 1 - x) / b


def t_two_sided_p(t, df):
    if df <= 0:
        raise ValueError("Degrees of freedom must be positive")
    return regularized_beta(df / (df + t*t), df / 2, 0.5)


def t_critical(df, confidence=0.95):
    if not 0 < confidence < 1:
        raise ValueError("Confidence must lie between zero and one")
    lo, hi = 0.0, 1.0
    while t_two_sided_p(hi, df) > 1 - confidence:
        hi *= 2
    for _ in range(100):
        mid = (lo + hi) / 2
        if t_two_sided_p(mid, df) > 1 - confidence:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def interval(values):
    n = len(values)
    if n < 2 or any(not math.isfinite(x) for x in values):
        raise ValueError("Need at least two finite run observations")
    mean = statistics.mean(values)
    sd = statistics.stdev(values)
    half = t_critical(n - 1) * sd / math.sqrt(n)
    return dict(n=n, mean=mean, sample_sd=sd, ci_low=mean-half, ci_high=mean+half)


def compare(a, b, paired=False):
    if min(len(a), len(b)) < 2:
        raise ValueError("Need at least two observations per setup")
    difference = statistics.mean(a) - statistics.mean(b)
    if paired:
        if len(a) != len(b):
            raise ValueError("Paired samples must have equal length")
        se2 = statistics.variance([x-y for x, y in zip(a, b)]) / len(a)
        df = len(a) - 1
    else:
        va, vb = statistics.variance(a) / len(a), statistics.variance(b) / len(b)
        se2 = va + vb
        df = se2**2 / (va**2/(len(a)-1) + vb**2/(len(b)-1)) if se2 else len(a)+len(b)-2
    se = math.sqrt(se2)
    t = difference / se if se else (0.0 if difference == 0 else math.copysign(math.inf, difference))
    p = t_two_sided_p(t, df)
    half = t_critical(df) * se
    return dict(difference=difference, ci_low=difference-half, ci_high=difference+half,
                t=t, df=df, p_value=p, significant=p < 0.05)


def holm_adjust(rows):
    previous = 0.0
    for rank, row in enumerate(sorted(rows, key=lambda r: r["p_value"])):
        previous = max(previous, min(1.0, (len(rows)-rank) * row["p_value"]))
        row["holm_p_value"] = previous
        row["holm_significant"] = previous < 0.05


def read_runs(path):
    with path.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    groups = {}
    for row in rows:
        for key in ("round", "memory_mb", "users", "requests", "successful"):
            row[key] = int(row[key])
        for key in METRICS:
            row[key] = float(row[key])
            if not math.isfinite(row[key]):
                raise ValueError(f"Nonfinite {key} in {row['setup']}")
        group = groups.setdefault(row["setup"], {})
        if row["round"] in group:
            raise ValueError("Duplicate setup/round")
        group[row["round"]] = row
    if not groups:
        raise ValueError("No runs")
    rounds = set(next(iter(groups.values())))
    if len(rounds) < 2 or any(set(group) != rounds for group in groups.values()):
        raise ValueError("Every setup must have the same complete rounds")
    return {setup: [group[r] for r in sorted(group)] for setup, group in groups.items()}


def write_csv(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def fmt_ci(row, digits=1):
    return f"[{row['ci_low']:,.{digits}f}, {row['ci_high']:,.{digits}f}]"


def main():
    groups = read_runs(HERE / "per_run.csv")
    intervals = []
    for setup, runs in groups.items():
        for metric in METRICS:
            intervals.append(dict(setup=setup, metric=metric,
                                  **interval([r[metric] for r in runs])))
    tests = []
    for rq, a, b in COMPARISONS:
        av, bv = [r["mean_ms"] for r in groups[a]], [r["mean_ms"] for r in groups[b]]
        tests.append(dict(rq=rq, first=a, second=b, metric="mean_ms", test="Welch",
                          **compare(av, bv)))
    holm_adjust(tests)
    paired = []
    for row in tests:
        a, b = groups[row["first"]], groups[row["second"]]
        paired.append(dict(rq=row["rq"], first=row["first"], second=row["second"],
                           metric="mean_ms", test="paired_by_round",
                           **compare([r["mean_ms"] for r in a], [r["mean_ms"] for r in b], True)))
    tails = []
    for metric in ("mean_ms", "p95_ms", "p99_ms"):
        for a, b in (("cpu-1024-low", "cpu-1024"), ("cpu-1024", "cpu-1024-high"),
                     ("cpu-1024-low", "cpu-1024-high")):
            tails.append(dict(first=a, second=b, metric=metric, test="Welch",
                              **compare([r[metric] for r in groups[a]], [r[metric] for r in groups[b]])))
    write_csv(HERE / "final_confidence_intervals.csv", intervals)
    write_csv(HERE / "final_comparisons.csv", tests)
    write_csv(HERE / "final_paired_sensitivity.csv", paired)
    write_csv(HERE / "final_rq2_comparisons.csv", tails)
    lookup = {(r["setup"], r["metric"]): r for r in intervals}
    lines = ["# Final-report statistical results", "",
             "Reproduce: `python3 analysis/final_statistics.py` (Python 3, no dependencies).",
             "Validate: `python3 -m unittest discover -s analysis -p 'test_final_statistics.py'`.", "",
             f"Input: {sum(map(len, groups.values()))} runs, {len(groups)} setups; "
             f"{sum(r['requests'] for g in groups.values() for r in g):,} measured requests.", "",
             "The run is the unit of analysis. CIs use mean ± t(0.975, n−1) × sample SD / √n; "
             "n=3 and t=4.3026527297 for this dataset. Each p95/p99 CI describes the mean "
             "of the three per-run percentile estimates, not a pooled-request percentile.", "",
             "Table 11 uses two-sided Welch tests (unequal variances), nominal α=0.05, "
             "and 95% CIs for first minus second. Six planned comparisons are also checked "
             "with Holm adjustment; paired tests aligned by round are sensitivity checks. "
             "Neither check changes any of the six significance decisions. The Welch "
             "analysis follows the draft's two-sample plan; the paired analysis accounts "
             "for possible common day/network effects within each randomized round. "
             "With only three rounds, distributional assumptions cannot be assessed reliably.", "",
             "## Table 7 — response time and throughput", "",
             "| Setup | Mean (ms) | 95% CI (ms) | Throughput (req/s) | 95% CI (req/s) |",
             "|---|---:|---|---:|---|"]
    for setup in groups:
        a, b = lookup[setup, "mean_ms"], lookup[setup, "throughput_rps"]
        lines.append(f"| {setup} | {a['mean']:,.1f} | {fmt_ci(a)} | {b['mean']:.2f} | {fmt_ci(b, 2)} |")
    for title, setups, metrics in (
        ("Table 8 — execution time", [s for s in groups if s not in ("cpu-1024-low", "cpu-1024-high")], ("exec_mean_ms",)),
        ("Table 9 supplement — RQ2", ["cpu-1024-low", "cpu-1024", "cpu-1024-high"], ("mean_ms", "p95_ms", "p99_ms")),
        ("Table 10 — execution and overhead", ["api-1024", "cpu-1024", "data-1024"], ("exec_mean_ms", "overhead_ms"))):
        lines += ["", f"## {title}", "", "| Setup | " + " | ".join(f"{m}: mean [95% CI] (ms)" for m in metrics) + " |",
                  "|---|" + "---|" * len(metrics)]
        for setup in setups:
            lines.append("| " + setup + " | " + " | ".join(f"{lookup[setup,m]['mean']:,.2f} {fmt_ci(lookup[setup,m],2)}" for m in metrics) + " |")
    lines += ["", "## Table 11 — planned mean-response-time comparisons", "",
              "| RQ / first − second | Difference (ms) | 95% CI (ms) | p | Holm p | Significant? |",
              "|---|---:|---|---:|---:|---|"]
    for row in tests:
        lines.append(f"| {row['rq']}: {row['first']} − {row['second']} | {row['difference']:,.2f} | "
                     f"{fmt_ci(row,2)} | {row['p_value']:.6g} | {row['holm_p_value']:.6g} | {'Yes' if row['significant'] else 'No'} |")
    unchanged = all(a["significant"] == b["significant"] == a["holm_significant"] for a,b in zip(tests,paired))
    if not unchanged:
        raise ValueError("Sensitivity decisions changed: revise the report text before publishing")
    lines += ["", "## Interpretation and collection decision", "",
              "CPU and data response times decrease detectably from 512 to 1769 MB, "
              "and both RQ3 workload contrasts separate clearly. The API memory contrast "
              "and the 1-versus-8-VU response-time contrast are not significant. "
              "All supplemental RQ2 mean/p95/p99 comparisons are also nonsignificant "
              "at nominal 0.05; these are exploratory checks, not evidence of equivalence.", "",
              "No extra rounds are required for the scoped report's large-effect findings "
              "and its qualified finding of no measurable difference within 1–8 VUs. "
              "More rounds would be needed to estimate small API/concurrency effects "
              "precisely or establish equivalence within a predefined practical margin. "
              "Nonsignificance alone does not establish that three rounds are sufficient "
              "for those stronger claims.", "",
              "Failure rates were zero in all runs. A t-based interval is omitted because "
              "the run-level rates have zero variance; this does not establish zero population failure risk.", "",
              "## Supporting files", "",
              "- `final_confidence_intervals.csv`: all seven metrics for all setups, including optional cost intervals.",
              "- `final_comparisons.csv`: six Welch tests, difference CIs, and Holm sensitivity results.",
              "- `final_paired_sensitivity.csv`: the same six contrasts paired by round.",
              "- `final_rq2_comparisons.csv`: supplemental mean/p95/p99 contrasts for every VU pair.", ""]
    (HERE / "final_statistics.md").write_text("\n".join(lines))
    print(f"Computed {len(intervals)} intervals, {len(tests)} planned comparisons, "
          f"{len(paired)} paired checks and {len(tails)} supplemental RQ2 tests.")
    for row in tests:
        print(f"{row['rq']} {row['first']} - {row['second']}: "
              f"difference={row['difference']:.3f}, CI={fmt_ci(row,3)}, p={row['p_value']:.6g}")


if __name__ == "__main__":
    main()
