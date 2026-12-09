# Final-report statistical results

Reproduce: `python3 analysis/final_statistics.py` (Python 3, no dependencies).
Validate: `python3 -m unittest discover -s analysis -p 'test_final_statistics.py'`.

Input: 33 runs, 11 setups; 102,119 measured requests.

The run is the unit of analysis. CIs use mean ± t(0.975, n−1) × sample SD / √n; n=3 and t=4.3026527297 for this dataset. Each p95/p99 CI describes the mean of the three per-run percentile estimates, not a pooled-request percentile.

Table 11 uses two-sided Welch tests (unequal variances), nominal α=0.05, and 95% CIs for first minus second. Six planned comparisons are also checked with Holm adjustment; paired tests aligned by round are sensitivity checks. Neither check changes any of the six significance decisions. The Welch analysis follows the draft's two-sample plan; the paired analysis accounts for possible common day/network effects within each randomized round. With only three rounds, distributional assumptions cannot be assessed reliably.

## Table 7 — response time and throughput

| Setup | Mean (ms) | 95% CI (ms) | Throughput (req/s) | 95% CI (req/s) |
|---|---:|---|---:|---|
| api-512 | 35.1 | [30.6, 39.6] | 84.71 | [74.39, 95.03] |
| api-1024 | 34.7 | [28.5, 40.9] | 85.97 | [71.20, 100.74] |
| api-1769 | 35.1 | [30.4, 39.7] | 84.82 | [74.04, 95.60] |
| cpu-512 | 2,402.9 | [2,265.3, 2,540.4] | 1.25 | [1.18, 1.32] |
| cpu-1024 | 1,203.1 | [1,135.0, 1,271.3] | 2.49 | [2.36, 2.62] |
| cpu-1769 | 749.2 | [663.0, 835.5] | 4.01 | [3.56, 4.47] |
| data-512 | 1,476.6 | [1,436.0, 1,517.2] | 2.03 | [1.96, 2.11] |
| data-1024 | 756.4 | [627.3, 885.5] | 3.98 | [3.31, 4.65] |
| data-1769 | 430.0 | [397.8, 462.3] | 6.97 | [6.49, 7.45] |
| cpu-1024-low | 1,219.9 | [1,045.5, 1,394.3] | 0.82 | [0.71, 0.94] |
| cpu-1024-high | 1,211.2 | [1,190.0, 1,232.4] | 6.61 | [6.49, 6.72] |

## Table 8 — execution time

| Setup | exec_mean_ms: mean [95% CI] (ms) |
|---|---|
| api-512 | 1.73 [1.42, 2.05] |
| api-1024 | 1.60 [1.30, 1.89] |
| api-1769 | 1.58 [1.18, 1.97] |
| cpu-512 | 2,368.78 [2,251.79, 2,485.77] |
| cpu-1024 | 1,168.49 [1,115.88, 1,221.11] |
| cpu-1769 | 709.21 [645.81, 772.60] |
| data-512 | 1,442.49 [1,400.13, 1,484.84] |
| data-1024 | 718.04 [608.81, 827.27] |
| data-1769 | 390.20 [387.25, 393.16] |

## Table 9 supplement — RQ2

| Setup | mean_ms: mean [95% CI] (ms) | p95_ms: mean [95% CI] (ms) | p99_ms: mean [95% CI] (ms) |
|---|---|---|---|
| cpu-1024-low | 1,219.88 [1,045.46, 1,394.31] | 1,257.29 [1,029.74, 1,484.84] | 1,267.08 [1,019.89, 1,514.27] |
| cpu-1024 | 1,203.13 [1,134.96, 1,271.30] | 1,268.25 [1,193.18, 1,343.33] | 1,290.54 [1,171.68, 1,409.40] |
| cpu-1024-high | 1,211.22 [1,190.00, 1,232.45] | 1,255.72 [1,212.41, 1,299.02] | 1,281.27 [1,200.55, 1,361.99] |

## Table 10 — execution and overhead

| Setup | exec_mean_ms: mean [95% CI] (ms) | overhead_ms: mean [95% CI] (ms) |
|---|---|---|
| api-1024 | 1.60 [1.30, 1.89] | 33.09 [26.83, 39.35] |
| cpu-1024 | 1,168.49 [1,115.88, 1,221.11] | 34.63 [18.87, 50.40] |
| data-1024 | 718.04 [608.81, 827.27] | 38.38 [10.21, 66.55] |

## Table 11 — planned mean-response-time comparisons

| RQ / first − second | Difference (ms) | 95% CI (ms) | p | Holm p | Significant? |
|---|---:|---|---:|---:|---|
| RQ1: api-512 − api-1769 | 0.05 | [-4.13, 4.23] | 0.975747 | 1 | No |
| RQ1: cpu-512 − cpu-1769 | 1,653.62 | [1,540.50, 1,766.74] | 9.38286e-06 | 4.69143e-05 | Yes |
| RQ1: data-512 − data-1769 | 1,046.54 | [1,012.40, 1,080.68] | 2.04131e-07 | 1.22478e-06 | Yes |
| RQ2: cpu-1024-low − cpu-1024-high | 8.66 | [-162.30, 179.62] | 0.851185 | 1 | No |
| RQ3: api-1024 − data-1024 | -721.73 | [-850.44, -593.03] | 0.00168849 | 0.00506548 | Yes |
| RQ3: data-1024 − cpu-1024 | -446.71 | [-554.02, -339.40] | 0.000893821 | 0.00357529 | Yes |

## Interpretation and collection decision

CPU and data response times decrease detectably from 512 to 1769 MB, and both RQ3 workload contrasts separate clearly. The API memory contrast and the 1-versus-8-VU response-time contrast are not significant. All supplemental RQ2 mean/p95/p99 comparisons are also nonsignificant at nominal 0.05; these are exploratory checks, not evidence of equivalence.

No extra rounds are required for the scoped report's large-effect findings and its qualified finding of no measurable difference within 1–8 VUs. More rounds would be needed to estimate small API/concurrency effects precisely or establish equivalence within a predefined practical margin. Nonsignificance alone does not establish that three rounds are sufficient for those stronger claims.

Failure rates were zero in all runs. A t-based interval is omitted because the run-level rates have zero variance; this does not establish zero population failure risk.

## Supporting files

- `final_confidence_intervals.csv`: all seven metrics for all setups, including optional cost intervals.
- `final_comparisons.csv`: six Welch tests, difference CIs, and Holm sensitivity results.
- `final_paired_sensitivity.csv`: the same six contrasts paired by round.
- `final_rq2_comparisons.csv`: supplemental mean/p95/p99 contrasts for every VU pair.
