# JDogo 2.1 Next Strategic Steps & Roadmap

## 1. Focused Verification Sprint: Independent Competitive Proof

Following architectural and competitive review, speculative feature additions (such as native Rust FFI or vector embeddings) are temporarily frozen. The immediate engineering priority is **empirical proof and independent reproducibility**:

### Phase 1: Benchmark Reproduction on Identical Fixtures (Completed)
- **Status**: **DONE**
- **Deliverables**:
  - `ToonCompetitiveBenchmarkTest` now evaluates both:
    1. **Realistic Enterprise Suite** (100 rows each, multi-word categories): JSON 12,323 | TOON 8,221 | JDogo Standard 7,529 | JDogo Optimized **4,817 (-41.4% vs TOON)**.
    2. **Short-String Baseline Suite** (100 rows each, concise keys): JSON 8,349 | TOON 4,965 | JDogo Standard 3,727 | JDogo Optimized **3,632 (-26.8% vs TOON)**.
  - Isolated the contribution of pure syntax (8.4% to 24.9% savings from zero indentation and clean headers) from dictionary value transforms (up to 36.0% additional savings on repetitive data).

### Phase 2: Live LLM Comprehension & Retrieval Verification
- **Status**: **Gated on User Authorization / Budget**
- **Objective**: Verify whether commercial LLMs interpret dictionary references (`$0, $1` or `@dict`) and hoisted headers with equal or superior retrieval accuracy compared to JSON and TOON.
- **Plan**:
  - Run the 10 reasoning tasks via `LLMEvaluationHarness` against `gpt-4o-mini` and `gemini-1.5-flash` with a strict $1.00 budget cap.
  - Measure: Question-answering accuracy (target $\ge 98\%$), format compliance rate, and cost per correct answer.

### Phase 3: JMH Microbenchmark & Allocation Profiling
- **Status**: **Next Priority**
- **Objective**: Eliminate JVM warm-up variance and provide formal allocation metrics.
- **Plan**:
  - Implement a formal JMH benchmark suite in `jdogo-benchmarks` testing 50k, 100k, and 1,000,000 records.
  - Measure throughput (ops/sec), gc.alloc.rate.norm (bytes allocated per record), and p99 latency across Jackson JSON, Apache Avro, and JDogo.

---

## 2. Release & Positioning Strategy

1. **Tag JDogo 2.1.0-RC1 (Developer Preview)**:
   - Make RC1 available to the developer community for local testing, integration feedback, and external reproduction.
2. **Hold Production GA**:
   - Maintain GA readiness gate until Phase 2 (live LLM evaluation) and Phase 3 (JMH allocation profiling) are completed.
3. **Transparent Public Documentation**:
   - Accurately document TOON's event-based stream decoding capabilities.
   - Present both Short-String and Realistic Enterprise benchmark results side-by-side so developers see the exact performance curve across different data profiles.
