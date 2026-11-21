# JDogo 2.1 Next Strategic Steps & Roadmap

## 1. Focused Verification Sprint: Independent Competitive Proof

Following architectural and competitive review, speculative feature additions (such as native Rust FFI or vector embeddings) are temporarily frozen. The engineering focus is strictly on **empirical proof, statistical non-inferiority, and independent reproducibility**:

### Phase 1: Benchmark Reproduction on Official TOON 2.0.9 (Completed)
- **Status**: **DONE**
- **Deliverables**:
  - Pinned official `dev.toonformat:jtoon:2.0.9` as the reference standard.
  - `ToonCompetitiveBenchmarkTest` evaluated across:
    1. **Realistic Enterprise Suite** (400 rows total, multi-word categories): JSON 12,323 | TOON 8,141 | JDogo Standard 7,529 | JDogo Optimized **4,817 (-40.8% vs TOON)**.
    2. **Short-String Baseline Suite** (400 rows total, concise keys): JSON 8,349 | TOON 4,539 | JDogo Standard 3,727 | JDogo Optimized **3,632 (-20.0% vs TOON)**.
  - Full configuration ablation tested: JDogo Standard (727 tokens) beats even TOON at `indent=0` (830 tokens) by **12.4%**.
  - All reproduction fixtures exported to `jdogo-benchmarks/target/reproduction-fixtures/`.

### Phase 2: Live LLM Pilot Comprehension & Optimizer Hardening (Completed)
- **Status**: **DONE**
- **Deliverables**:
  - Live empirical inference conducted across five model endpoints: Gemini 2.5 Flash, Claude Haiku 5.5, GPT-4o-mini, OpenCode Beam Free, and OpenCode DeepSeek.
  - **Key Finding**: Standard columnar JDogo achieved 100% accuracy parity on Gemini and 6/6 in cross-model testing, yielding 47.1% cost savings vs JSON and 22.4% vs TOON ($0.586 vs $1.107 / 1k correct answers).
  - **Optimizer Hardening**: Unconstrained dictionary compression on dense tables caused comprehension failures (FAIL-001 through FAIL-004 in the append-only failure ledger). Hardened `JDogoAI` with `OptimizationPolicy.ACCURACY_FIRST` safe default: tables $\ge 20$ rows strictly prohibited from dictionary indirection.

### Phase 3: High-Powered Non-Inferiority Verification at Scale (GA Gate)
- **Status**: **Next Priority for Production GA**
- **Objective**: Mathematically prove non-inferiority to JSON under paired Newcombe Method 10 confidence intervals.
- **Plan**:
  - Execute `PermanentNonInferiorityBenchmark.java` across 100, 500, and 1,000-row enterprise customer and ledger datasets.
  - Satisfy exact sample size gates:
    - **Standard Margin ($\Delta = 0.05$)**: Minimum $N \ge 73$ concordant evaluations.
    - **Strict Margin ($\Delta = 0.02$)**: Minimum $N \ge 189$ concordant evaluations.
  - Account for discordance risk: ensure testing volume exceeds minimal zero-regression bounds to maintain $\ge 80\%$ statistical power if rare discordant pairs occur.

### Phase 4: Formal JMH Allocation & Microbenchmark Suite (GA Gate)
- **Status**: **Next Priority for Production GA**
- **Objective**: Eliminate JVM warm-up variance and provide formal allocation metrics.
- **Plan**:
  - Implement a formal JMH benchmark suite in `jdogo-benchmarks` testing 50k, 100k, and 1,000,000 records.
  - Measure throughput (ops/sec), `gc.alloc.rate.norm` (bytes allocated per record), and p99 latency across Jackson JSON, Apache Avro, and JDogo.

---

## 2. Release & Positioning Strategy

1. **Tag JDogo 2.1.0-RC1 (Developer Preview) — GO**:
   - RC1 is fully certified: TOON 2.0.9 head-to-head win verified, 200/200 lossless roundtrip fidelity verified, `ACCURACY_FIRST` safe default enforced, streaming throughput 510k rec/s in 1.0 MB RAM verified.
   - Available to the developer community for local testing, integration feedback, and external reproduction.
2. **Hold Production GA — HOLD**:
   - Maintain GA readiness gate until Phase 3 (high-powered non-inferiority testing $N \ge 73 / 189$) and Phase 4 (JMH allocation profiling) are formally executed and certified.
3. **Transparent Public Documentation**:
   - Accurately document TOON's event-based stream decoding capabilities.
   - Present both Short-String and Realistic Enterprise benchmark results side-by-side so developers see the exact performance curve across different data profiles.
   - Publish the append-only failure ledger to provide total transparency on compression vs comprehension trade-offs.

