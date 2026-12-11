# Member 4 final report contributions

These passages complete Erioluwa’s assigned final-report sections. Reference numbers match the supplied final-report draft.

## Section 2.2 Related work

Smith [3] benchmarks Rust, Scala, Python, and TypeScript Lambda implementations in an event-processing pipeline that hashes records and writes results to DynamoDB. The study reports execution and initialization timings, percentiles, and estimated compute costs, and publishes its implementation for reproducibility. Rust performs best in that particular benchmark, but implementation details and unequal memory requirements constrain generalization: Scala required 512 MB while the other implementations used 128 MB. This supports controlling runtime and documenting resource differences when comparing functions. Our study instead fixes Python 3.12 and x86_64 and compares processing demands without external services.

Lu [4] discusses runtime selection in terms of initialization delay, execution performance, memory use, and operational maintenance. The article presents Python, Node.js, and Java as choices suited to different application needs and recommends keeping runtimes supported and current. It is practitioner guidance rather than a controlled quantitative comparison, so its qualitative language comparisons do not establish a universal runtime ranking. We hold the runtime constant to avoid confounding workload comparisons with language differences; our results therefore characterize these Python handlers and do not establish how other runtimes would perform.

AWS documentation identifies x86_64 and arm64 as Lambda architecture options and explains that function code and dependencies must be compatible with the selected architecture [5]. AWS recommends testing performance when migrating between them, so an architecture change cannot be treated as equivalent to changing memory alone. Its runtime documentation describes the language-specific execution environment, runtime identifiers, and management of supported runtime versions [6]. Together, these sources motivate fixing both architecture and runtime in our experiment. They define platform configuration and compatibility, but do not provide measurements for our three workloads or replace experimental comparisons.

These sources motivate reproducible benchmarking and careful control of runtime and architecture, but they do not answer our specific comparison of memory allocation, active-client concurrency, and workload type in one deployed Python system. We address that scoped gap using 11 selected configurations across three randomized rounds, reporting run-level variability, 95% confidence intervals, and planned response-time comparisons. This is not a full factorial experiment and does not estimate every interaction. Matching client requests to AWS records also separates execution from residual overhead. The data workload uses about 132 MB at most and includes substantial computation, so it evaluates in-memory processing rather than behaviour under memory pressure.

## Section 4.5 RQ3 bottleneck analysis

Table 10 provides a bottleneck analysis. Network and service front-end overhead account for approximately 95.4% of api response time, making residual overhead its dominant measured component; its handler only validates and returns a small JSON payload. Execution inside Lambda dominates cpu and data response time, accounting for 97.1% and 94.9%, respectively. The cpu workload counts primes up to 500,000, while data sorts, filters, and aggregates 300,000 in-memory records. Overhead is calculated as response time minus AWS execution duration; it is not an isolated network-latency measurement. The data workload also performs substantial computation and peaks at approximately 132 MB, well below even the 512 MB allocation. Its performance therefore does not demonstrate memory pressure or behaviour near the memory limit.

## Section 4.5 RQ3 statistical result

Statistical result. The two planned RQ3 comparisons in Table 11 use two-sided Welch tests on three run means per setup. For api minus data, the mean response-time difference is −721.7 ms (95% CI [−850.4, −593.0] ms; p = 0.00169). For data minus cpu, the difference is −446.7 ms (95% CI [−554.0, −339.4] ms; p = 0.000894). Both difference intervals exclude zero, supporting the ordering api < data < cpu at 1024 MB and 3 VUs. Both decisions remain significant after Holm adjustment across the six planned comparisons (adjusted p = 0.00507 and 0.00358), and pairing runs by round gives the same decisions (p = 0.00159 and 0.00154). These are comparisons of mean response time, not separate tests of execution time, overhead, or throughput. At fixed concurrency with zero think time, throughput follows approximately X = N / R, explaining its reverse ordering. The three repetitions limit precision and generalization beyond the tested implementations and input sizes.

## Section 6 Individual contribution

Erioluwa: Analysed per_config.csv and generated the response-time and throughput graphs comparing the api, cpu, and data workloads at 1024 MB and three concurrent users. Created the execution-versus-overhead table and wrote the RQ3 results and discussion. For the final report, interpreted the RQ3 confidence intervals and Welch comparisons, checked the Holm-adjusted and round-paired sensitivity results, and framed Table 10 as an analysis of overhead versus execution bottlenecks. Wrote the related-work coverage of Smith [3], Lu [4], and AWS architecture and runtime documentation [5], [6], and the closing research-gap paragraph. Incorporated the limitation that the computationally intensive data-processing workload did not approach its allocated memory limit.

## References used

[3] T. Smith, “AWS Lambda benchmarking: Performance testing and insights,” Xebia Engineering, updated Jun. 24, 2026. [Source](https://xebia.com/blog/aws-lambda-benchmarking/) (verified December 11, 2026).

[4] H. Lu, “Choosing and managing runtimes in Lambda functions in AWS Lambda: Runtimes and performance,” Orchestra, Oct. 25, 2023. [Source](https://www.getorchestra.io/guides/choosing-and-managing-runtimes-in-lambda-functions-in-aws-lambda-runtimes-and-performance) (verified December 11, 2026).

[5] Amazon Web Services, “Selecting and configuring an instruction set architecture for your Lambda function,” AWS Lambda Developer Guide. [Source](https://docs.aws.amazon.com/lambda/latest/dg/foundation-arch.html) (verified December 11, 2026).

[6] Amazon Web Services, “Lambda runtimes,” AWS Lambda Developer Guide. [Source](https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtimes.html) (verified December 11, 2026).

## Statistical provenance and validation

Statistics use the existing [final comparisons](https://github.com/erioluwao/SENGG533-project/blob/5d8901218c520a9e87879694bfe1a3b6297ba036/analysis/final_comparisons.csv) and [paired sensitivity results](https://github.com/erioluwao/SENGG533-project/blob/5d8901218c520a9e87879694bfe1a3b6297ba036/analysis/final_paired_sensitivity.csv) on main. The run is the unit of analysis; requests are not treated as independent repetitions. Existing scripts and tests reproduced these results without changing source measurements.

No new references are introduced. Smith and Lu are practitioner sources; AWS documents platform behaviour. The gap is scoped to this experiment rather than a claim that no prior work studies these factors together. Other members’ report assignments remain theirs.
