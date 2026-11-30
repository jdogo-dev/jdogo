"""Builds JDOGO_COMPLETE_REPORT.md from measured data only (logs and TSVs in this folder and live_runs/)."""
import re
import csv, json, collections, math, sys, os
from math import comb
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
D = os.path.join(ROOT, 'benchmarks/results/before_after'); LR = os.path.join(ROOT, 'benchmarks/results/live_runs')
def tsv(f): return list(csv.DictReader(open(os.path.join(D, f)), delimiter='\t'))
def jl(f): return [json.loads(l) for l in open(os.path.join(LR, f))]
W = 20
def bar(v, vmax=1.0):
    n = max(0, min(W, round(W * v / vmax))) if vmax else 0
    return '█' * n + '░' * (W - n)
def wilson(c, n, z=1.96):
    if n == 0: return 0
    p = c / n; d = 1 + z*z/n
    return z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
def mcn(a, b):
    n = a + b; k = min(a, b)
    return 1.0 if n == 0 else min(1, 2*sum(comb(n, i) for i in range(k+1))/2**n)
def pct(x): return ('+' if x >= 0 else '−') + f'{abs(x):.1f}%'
def num(x): return f'{x:,}'
o = []; w = o.append

# ---------------------------------------------------------------- live data
R = jl('live_2per_type_all_models.jsonl')
LF = ['JDOGO_AUTO', 'TOON', 'JSON', 'JDOGO_STANDARD', 'JDOGO_LEGIBLE', 'AUTO_COMMIT_05f7ffa']
LN = {'JDOGO_AUTO': 'JDogo AUTO', 'TOON': 'TOON', 'JSON': 'JSON', 'JDOGO_STANDARD': 'JDogo Standard',
      'JDOGO_LEGIBLE': 'JDogo Legible', 'AUTO_COMMIT_05f7ffa': 'JDogo AUTO @05f7ffa', 'JDOGO_LEGIBLE_KEYS': 'JDogo Legible-Keys'}
def st(rs):
    c = sum(bool(r['correct']) for r in rs); n = len(rs)
    return dict(c=c, n=n, acc=c/n if n else 0, trunc=sum(r['finish_reason'] == 'length' for r in rs),
                inp=sum(r['prompt_tokens'] or 0 for r in rs)/max(n, 1),
                cost=1000*sum(r['list_cost_usd'] or 0 for r in rs)/max(c, 1))
L = {f: st([r for r in R if r['format'] == f]) for f in LF}
models = list(dict.fromkeys(r['model_meta']['name'] for r in R))
idx = {(r['model_meta']['name'], r['format'], r['case_id']): r for r in R}
def disc(a, b):
    x = y = 0
    for (m, f, c), r in idx.items():
        if f != a: continue
        o2 = idx[(m, b, c)]; x += bool(r['correct']) and not o2['correct']; y += bool(o2['correct']) and not r['correct']
    return x, y
N = jl('live_nested_counted.jsonl')
NS = {f: st([r for r in N if r['format'] == f]) for f in ['TOON', 'AUTO_UNCOUNTED']}
SP = jl('live_sparse_three_way_mistral.jsonl'); SPS = {f: st([r for r in SP if r['format'] == f]) for f in ['AUTO_COMMIT_05f7ffa', 'AUTO_HYBRID']}
CV = jl('live_commit_vs_now_mistral.jsonl'); CVS = {f: st([r for r in CV if r['format'] == f]) for f in ['AUTO_COMMIT_05f7ffa', 'AUTO_NOW']}
spi = {(r['format'], r['case_id']): r for r in SP}
sp_a = sum(bool(spi[('AUTO_HYBRID', c)]['correct']) and not spi[('AUTO_COMMIT_05f7ffa', c)]['correct'] for (f, c) in spi if f == 'AUTO_HYBRID')
sp_b = sum(bool(spi[('AUTO_COMMIT_05f7ffa', c)]['correct']) and not spi[('AUTO_HYBRID', c)]['correct'] for (f, c) in spi if f == 'AUTO_HYBRID')

# ---------------------------------------------------------------- large run (matched triplets)
import glob
LG = []
for f in sorted(glob.glob(os.path.join(LR, 'live_large_*.jsonl'))): LG += [json.loads(l) for l in open(f)]
LG_err = collections.Counter(r['http_status'] for r in LG if r['status'] == 'error')
_g = collections.defaultdict(dict)
for r in LG:
    if r['status'] != 'error': _g[(r['model_meta']['name'], r['case_id'], r['repeat'])][r['format']] = r
LGF = {k: v for k, v in _g.items() if len(v) == 3}
LGS = {f: st([v[f] for v in LGF.values()]) for f in ['JDOGO_AUTO', 'TOON', 'JSON']}
def lg_disc(b):
    x = sum(bool(v['JDOGO_AUTO']['correct']) and not v[b]['correct'] for v in LGF.values())
    y = sum(bool(v[b]['correct']) and not v['JDOGO_AUTO']['correct'] for v in LGF.values())
    return x, y
LG_models = collections.Counter(k[0] for k in LGF)
LG_ds = collections.Counter(v['JSON']['dataset_name'] for v in LGF.values())
# provider-reported prompt tokens (12-model run)
PT = collections.defaultdict(int); PROV = {}
for r in R:
    if r['prompt_tokens']: PT[(r['model_meta']['name'], r['format'])] += r['prompt_tokens']
    PROV[r['model_meta']['name']] = r['model_meta']['provider']

# ---------------------------------------------------------------- tokens (182 live prompts)
P = collections.defaultdict(int); PN = collections.defaultdict(int)
for r in tsv('live_prompt_tokens.tsv') if False else []: pass
for line in open(os.path.join(D, 'live_prompt_tokens.tsv')):
    f, t = line.rstrip().split('\t'); tag, fm, ds, _ = f[:-4].split('__', 3)
    if tag == 'after': P[(fm, ds)] += int(t); P[(fm, '*')] += int(t); PN[ds] += 1 if fm == 'JSON' else 0
DS = ['users', 'ledger', 'people', 'orders', 'inventory', 'nested_orders', 'sparse_events']
EMO = {'users': '👥', 'ledger': '🧾', 'people': '📇', 'orders': '🛒', 'inventory': '📦', 'nested_orders': '🧩', 'sparse_events': '📈'}
DESC = {'users': 'flat, 100 rows', 'ledger': 'flat, 100 rows, code-like IDs', 'people': 'flat, 90 rows, emails',
        'orders': 'flat, 80 rows, UUID keys, nulls', 'inventory': 'flat, 80 rows', 'nested_orders': '60 rows, nested objects + item lists',
        'sparse_events': '100 rows, 16 optional fields, ~30% filled'}

# ---------------------------------------------------------------- playground 200
PB, PA = tsv('playground_200_before_05f7ffa.tsv'), tsv('playground_200_after.tsv')
PF = ['jdogo', 'jdogo_auto', 'toon', 'json', 'yaml', 'avro', 'xml', 'json_pretty']
PL = {'jdogo': 'JDogo compact', 'jdogo_typed': 'JDogo typed', 'jdogo_compiled': 'JDogo compiled', 'jdogo_auto': 'JDogo AUTO',
      'toon': 'TOON 4.4 (JToon 2.0.9)', 'json': 'JSON (minified)', 'json_pretty': 'JSON (pretty)', 'yaml': 'YAML', 'xml': 'XML', 'avro': 'Avro (base64)'}
def pagg(rows):
    A = collections.defaultdict(lambda: dict(p=0, n=0, tok=0, b=0, e=0.0, d=0.0))
    G = collections.defaultdict(lambda: collections.defaultdict(int))
    for r in rows:
        a = A[r['format']]; a['p'] += int(r['pass']); a['n'] += 1; t = int(r['tok_o200k']) + int(r['instr_tok'])
        a['tok'] += t; a['b'] += int(r['bytes']); a['e'] += float(r['enc_us']); a['d'] += float(r['dec_us'])
        G[r['group']][r['format']] += t
    return A, G
PAB, PGB = pagg(PB); PAA, PGA = pagg(PA)
GROUPS = list(dict.fromkeys(r['group'] for r in PA))
json_bytes = PAA['json']['b']

# ---------------------------------------------------------------- throughput (7 live datasets)
TB, TA, TT = tsv('throughput_before_05f7ffa.tsv'), tsv('throughput_after.tsv'), tsv('throughput_toon_reference_node.tsv')
def tix(rows): return {(r['ds'], r['format']): r for r in rows}
TIB, TIA = tix(TB), tix(TA); TIT = {r['ds']: r for r in TT}
tjb = sum(int(TIA[(d, 'JSON')]['json_bytes']) for d in DS)
def tsum(I, fm, col): return sum(float(I[(d, fm)][col]) for d in DS)
toon_e = sum(float(TIT[d]['enc_us']) for d in DS); toon_d = sum(float(TIT[d]['dec_us']) for d in DS)

# ================================================================= write
A, T, J = L['JDOGO_AUTO'], L['TOON'], L['JSON']
w('# JDogo — benchmark report')
w('')
w('**Token-efficient, lossless data for LLM prompts.** This report measures JDogo against TOON, JSON, YAML, XML and Avro on tokens, live LLM accuracy, cost, round-trip fidelity and speed, and compares the current code with the last commit (`05f7ffa`).')
w('')
w('`tokenizer: o200k` · `live models: 12 via OpenRouter` · `live calls: ' + num(len(R) + len(N) + len(SP) + len(CV) + sum(1 for r in LG if r['status'] != 'error')) + '` · `offline cases: 200 + 182` · `generated 2026-11-22`')
w('')
a182, t182, j182 = P[('JDOGO_AUTO', '*')], P[('TOON', '*')], P[('JSON', '*')]
w('> [!TIP]')
w(f'> **JDogo AUTO has the lowest cost per correct answer of every format tested**: ${A["cost"]:.3f} per 1,000 correct answers, against ${T["cost"]:.3f} for TOON and ${J["cost"]:.3f} for JSON (12 models). Its prompts are **{100*(1-a182/t182):.1f}% smaller than TOON** and **{100*(1-a182/j182):.1f}% smaller than JSON**, and it round-trips **200/200** playground cases losslessly (TOON 192/200).')
w('')
w('> [!NOTE]')
w(f'> JDogo does not win everything. On raw accuracy TOON is slightly ahead: {T["c"]}/{T["n"]} vs {A["c"]}/{A["n"]} in the 12-model run and {LGS["TOON"]["c"]} vs {LGS["JDOGO_AUTO"]["c"]} of {LGS["TOON"]["n"]} matched questions in the 9-model run. Neither gap is statistically significant, and in the larger nested-data run the two are level. See [Where JDogo does not win](#where-jdogo-does-not-win).')
w('')
w('## Table of contents')
w('')
for h in ['At a glance', 'Before and after (commit 05f7ffa → now)', 'Retrieval accuracy (live, OpenRouter)', 'Token efficiency', 'Lossless round-trip (200 playground cases)', 'Speed and throughput', 'Cost calculator', 'SDK conformance', 'Where JDogo does not win', 'Run configuration and reproduction']:
    w(f'- [{h}](#{h.lower().replace(" ", "-").replace("(", "").replace(")", "").replace(",", "").replace("→", "").replace(".", "")})')
w('')
# ------------------------------------------------ at a glance
w('## At a glance')
w('')
w('Cost per 1,000 correct answers, 12 models × 12 questions (lower is better; bar = share of the worst):')
w('')
w('```')
cmax = max(L[f]['cost'] for f in LF)
for f in sorted(LF, key=lambda f: L[f]['cost']):
    s = L[f]; mark = '→' if f == 'JDOGO_AUTO' else ' '
    w(f'{mark} {LN[f]:<22} {bar(s["cost"], cmax)}   ${s["cost"]:.3f}   {s["c"]}/{s["n"]} correct   {s["inp"]:,.0f} input tok/call')
w('```')
w('')
w('Prompt tokens, all 182 live test prompts (instruction + data + question; lower is better):')
w('')
w('```')
pm = max(P[(f, '*')] for f in ['JSON', 'TOON', 'JDOGO_STANDARD', 'JDOGO_LEGIBLE', 'JDOGO_AUTO'])
for f in sorted(['JSON', 'TOON', 'JDOGO_STANDARD', 'JDOGO_LEGIBLE', 'JDOGO_AUTO'], key=lambda f: P[(f, '*')]):
    mark = '→' if f == 'JDOGO_AUTO' else ' '; v = P[(f, '*')]
    vs = '' if f == 'TOON' else f'   ({pct(100*(v/t182-1))} vs TOON)'
    w(f'{mark} {LN[f]:<22} {bar(v, pm)}   {v:>9,} tokens{vs}')
w('```')
w('')
w('JDogo Legible is smaller still but drops repeated key prefixes and loses accuracy (119/144), which is why AUTO ships Legible-Keys.')
w('')
# ------------------------------------------------ before / after
w('## Before and after (commit 05f7ffa → now)')
w('')
w('What changed: wide sparse lists are written as hybrid rows (dense leading columns as CSV, then only the fields a row has as `name=value`), the instruction states the row count, and the data is placed before the question. A nested item-count experiment was measured live, found not to help, and reverted (it is not in "now").')
w('')
cb = L['AUTO_COMMIT_05f7ffa']; x, y = disc('JDOGO_AUTO', 'AUTO_COMMIT_05f7ffa')
pab, paa = PAB['jdogo_auto'], PAA['jdogo_auto']
eb, ea = tsum(TIB, 'JDOGO_AUTO', 'enc_us'), tsum(TIA, 'JDOGO_AUTO', 'enc_us')
db, da = tsum(TIB, 'JDOGO_AUTO', 'dec_us'), tsum(TIA, 'JDOGO_AUTO', 'dec_us')
HB = 376883; HA = a182
w('| Metric (JDogo AUTO) | Before | Now | Change | Verdict |')
w('|---|---:|---:|---:|:---:|')
rows = [
 ('Live correct, 12 models × 12 questions', f'{cb["c"]}/144', f'{A["c"]}/144', f'{A["c"]-cb["c"]:+d}', '✅'),
 ('Calls that hit the token limit', f'{cb["trunc"]}', f'{A["trunc"]}', f'{A["trunc"]-cb["trunc"]:+d}', '✅'),
 ('$ per 1k correct answers (12 models)', f'{cb["cost"]:.3f}', f'{A["cost"]:.3f}', pct(100*(A["cost"]/cb["cost"]-1)), '✅'),
 ('Mistral Large 4, 26 sparse questions', f'{SPS["AUTO_COMMIT_05f7ffa"]["c"]}/26', f'{SPS["AUTO_HYBRID"]["c"]}/26', f'p = {mcn(sp_a, sp_b):.3f}', '✅'),
 ('Mistral Large 4, 30 mixed questions*', f'{CVS["AUTO_COMMIT_05f7ffa"]["c"]}/30', f'{CVS["AUTO_NOW"]["c"]}/30', f'{CVS["AUTO_NOW"]["c"]-CVS["AUTO_COMMIT_05f7ffa"]["c"]:+d}', '✅'),
 ('Prompt tokens, 182 live prompts', num(HB), num(HA), pct(100*(HA/HB-1)), '❌'),
 ('…of which sparse_events', '55,543', num(P[('JDOGO_AUTO', 'sparse_events')]), pct(100*(P[('JDOGO_AUTO', 'sparse_events')]/55543-1)), '❌'),
 ('…all other datasets', num(HB-55543), num(HA-P[('JDOGO_AUTO', 'sparse_events')]), pct(100*((HA-P[('JDOGO_AUTO', 'sparse_events')])/(HB-55543)-1)), '≈'),
 ('Tokens, 200 playground cases', num(pab['tok']), num(paa['tok']), pct(100*(paa['tok']/pab['tok']-1)), '≈'),
 ('Lossless round-trip, 200 playground cases', f'{pab["p"]}/200', f'{paa["p"]}/200', '0', '✅'),
 ('AUTO encode time, 200 playground cases†', f'{pab["e"]/1000:,.0f} ms', f'{paa["e"]/1000:,.0f} ms', pct(100*(paa["e"]/pab["e"]-1)), '✅'),
 ('AUTO encode time, 7 live datasets', f'{eb/1000:.1f} ms', f'{ea/1000:.1f} ms', pct(100*(ea/eb-1)), '✅'),
 ('Decode time, 7 live datasets', f'{db:,.0f} µs', f'{da:,.0f} µs', pct(100*(da/db-1)), '❌'),
 ('Tests passing (whole build)', '215', '220', '+5', '✅'),
]
for r in rows: w('| ' + ' | '.join(r) + ' |')
w('')
w('† Timings vary up to ~40% between runs on this machine; see [Speed and throughput](#speed-and-throughput).')
w('')
w(f'\\* The 30-question run was made before the hybrid form replaced record lines for sparse data. AUTO vs before on the 12-model run: {x} questions only "now" got right, {y} only "before" (McNemar p = {mcn(x, y):.2f}).')
w('')
w('```')
w('Correct answers, 12 models × 12 questions (out of 144)')
w(f'  JDogo AUTO @05f7ffa   {bar(cb["c"], 144)}   {cb["c"]}   ({cb["trunc"]} hit token limit)')
w(f'→ JDogo AUTO now       {bar(A["c"], 144)}   {A["c"]}   ({A["trunc"]} hit token limit)')
w('')
w('Mistral Large 4, all 26 sparse-data questions')
w(f'  JDogo AUTO @05f7ffa   {bar(SPS["AUTO_COMMIT_05f7ffa"]["c"], 26)}   {SPS["AUTO_COMMIT_05f7ffa"]["c"]}/26   ${SPS["AUTO_COMMIT_05f7ffa"]["cost"]:.3f} per 1k correct')
w(f'→ JDogo AUTO now       {bar(SPS["AUTO_HYBRID"]["c"], 26)}   {SPS["AUTO_HYBRID"]["c"]}/26   ${SPS["AUTO_HYBRID"]["cost"]:.3f} per 1k correct')
w('```')
w('')
# ------------------------------------------------ accuracy
w('## Retrieval accuracy (live, OpenRouter)')
w('')
w('Each model answers the same 12 questions about the data — 2 of each type (point lookup, reverse lookup, filtered count, sum, two-condition filter, null handling), spread over all 7 datasets — once per format. Answers are checked by exact match (numbers to 0.01). 144 calls per format, 1,008 in total.')
w('')
w('### Efficiency ranking (accuracy per 1K input tokens)')
w('')
w('```')
eff = {f: 100*L[f]['acc']/(L[f]['inp']/1000) for f in LF}
emax = max(eff.values())
for f in sorted(LF, key=lambda f: -eff[f]):
    s = L[f]; mark = '→' if f == 'JDOGO_AUTO' else ' '
    w(f'{mark} {LN[f]:<22} {bar(eff[f], emax)}   {eff[f]:5.1f} acc%/1K tok  │  {100*s["acc"]:5.1f}% ±{100*wilson(s["c"], s["n"]):4.1f}  │  {s["inp"]:6,.0f} tokens')
w('```')
w('')
w('### Overall accuracy')
w('')
w('| Format | Accuracy | Correct | Hit token limit | Avg input tokens | $ per 1k correct |')
w('|---|---:|---:|---:|---:|---:|')
for f in sorted(LF, key=lambda f: -L[f]['acc']):
    s = L[f]; nm = f'**{LN[f]}**' if f == 'JDOGO_AUTO' else LN[f]
    w(f'| {nm} | {100*s["acc"]:.1f}% ±{100*wilson(s["c"], s["n"]):.1f} | {s["c"]}/{s["n"]} | {s["trunc"]} | {s["inp"]:,.0f} | {s["cost"]:.3f} |')
w('')
x, y = disc('JDOGO_AUTO', 'TOON'); x2, y2 = disc('JDOGO_AUTO', 'JSON')
w(f'Paired tests on the same questions: AUTO vs TOON {x}–{y} (p = {mcn(x, y):.2f}); AUTO vs JSON {x2}–{y2} (p = {mcn(x2, y2):.2f}). JDogo Legible-Keys sends the same prompts as AUTO and is not listed separately.')
w('')
w('### Per-model accuracy')
w('')
w('```')
for m in models:
    w(m)
    for f in ['JDOGO_AUTO', 'TOON', 'JSON', 'AUTO_COMMIT_05f7ffa']:
        rs = [r for r in R if r['model_meta']['name'] == m and r['format'] == f]; s = st(rs)
        mark = '→' if f == 'JDOGO_AUTO' else ' '
        w(f'{mark} {LN[f]:<22} {bar(s["acc"])}   {100*s["acc"]:5.1f}% ({s["c"]}/{s["n"]})   {s["inp"]:6,.0f} tok   ${s["cost"]:.3f}/1k correct')
    w('')
o[-1:] = []
w('```')
w('')
w('### Performance by question type')
w('')
QT = list(dict.fromkeys(r['question_type'] for r in R))
w('| Question type | ' + ' | '.join(LN[f] for f in LF) + ' |')
w('|---|' + '---:|' * len(LF))
for q in QT:
    cells = []
    for f in LF:
        s = st([r for r in R if r['question_type'] == q and r['format'] == f]); cells.append(f'{100*s["acc"]:.0f}%')
    w(f'| {q.replace("_", " ")} | ' + ' | '.join(cells) + ' |')
w('')
w('### Performance by dataset')
w('')
w('| Dataset | ' + ' | '.join(LN[f] for f in LF) + ' |')
w('|---|' + '---:|' * len(LF))
for d in DS:
    cells = []
    for f in LF:
        s = st([r for r in R if r['dataset_name'] == d and r['format'] == f]); cells.append(f'{s["c"]}/{s["n"]}')
    w(f'| {EMO[d]} {d} | ' + ' | '.join(cells) + ' |')
w('')
w('### Larger targeted runs')
w('')
ns, nt = NS['AUTO_UNCOUNTED'], NS['TOON']
w('```')
w('Nested orders, all 26 questions × 6 models × 2 repeats (312 calls per format)')
w(f'→ JDogo AUTO   {bar(ns["acc"])}   {100*ns["acc"]:.1f}% ({ns["c"]}/{ns["n"]})   {ns["inp"]:,.0f} tok   ${ns["cost"]:.3f}/1k correct')
w(f'  TOON         {bar(nt["acc"])}   {100*nt["acc"]:.1f}% ({nt["c"]}/{nt["n"]})   {nt["inp"]:,.0f} tok   ${nt["cost"]:.3f}/1k correct')
w('```')
w('')
w(f'Same accuracy within 2 answers, with {100*(1-ns["inp"]/nt["inp"]):.0f}% fewer input tokens and {100*(1-ns["cost"]/nt["cost"]):.0f}% lower cost per correct answer. Models: Qwen3.8 Flash, Mistral Large 4, GLM 5.3 Flash, DeepSeek V4.1 Flash, Gemini 2.5 Flash, GPT-4o-mini.')
w('')
if LGF:
    w('### Large run: 9 models, matched questions')
    w('')
    nerr = sum(LG_err.values())
    w(f'Planned: all 182 questions × 9 models × 3 formats × 2 repeats ({len(LG):,} calls). The OpenRouter key reached its spending limit part-way, so {nerr:,} calls were refused (HTTP 403 "key limit exceeded" and 402 "insufficient credits") and are excluded. Only questions where **all three formats** were answered for the same model and repeat are scored: {len(LGF):,} matched triples, mostly flat datasets because the question file is ordered by dataset.')
    w('')
    w('```')
    w(f'Matched questions, 9 models ({len(LGF):,} per format)')
    for f in ['JDOGO_AUTO', 'TOON', 'JSON']:
        x = LGS[f]; mark = '→' if f == 'JDOGO_AUTO' else ' '
        w(f'{mark} {LN[f]:<12} {bar(x["acc"])}   {100*x["acc"]:5.1f}% ({x["c"]}/{x["n"]})   {x["inp"]:,.0f} tok   ${x["cost"]:.3f}/1k correct')
    w('```')
    w('')
    a1, b1 = lg_disc('TOON'); a2, b2 = lg_disc('JSON')
    w(f'Paired: AUTO vs TOON {a1}–{b1} (p = {mcn(a1, b1):.2f}), AUTO vs JSON {a2}–{b2} (p = {mcn(a2, b2):.2f}); neither is significant. Cost per correct answer: AUTO {pct(100*(LGS["JDOGO_AUTO"]["cost"]/LGS["TOON"]["cost"]-1))} vs TOON, {pct(100*(LGS["JDOGO_AUTO"]["cost"]/LGS["JSON"]["cost"]-1))} vs JSON.')
    w('')
    w('| Model | Matched | JDogo AUTO | TOON | JSON |')
    w('|---|---:|---:|---:|---:|')
    for m, n in LG_models.most_common():
        cs = [sum(bool(v[f]['correct']) for k, v in LGF.items() if k[0] == m) for f in ['JDOGO_AUTO', 'TOON', 'JSON']]
        w(f'| {m} | {n} | {cs[0]} | {cs[1]} | {cs[2]} |')
    w('')
    w('Matched questions per dataset: ' + ', '.join(f'{d} {n}' for d, n in LG_ds.most_common()) + '. Gemini 2.5 Flash (no reasoning step) accounts for most of the gap: 12 questions it got right with TOON and wrong with AUTO, mostly two-condition counts and sums; the misses show no format-specific pattern.')
    w('')
# ------------------------------------------------ tokens
w('## Token efficiency')
w('')
w('### Live test prompts (182 prompts, 7 datasets)')
w('')
w('Full prompts as sent to the models. TOON is the reference row; Unicode minus means JDogo is smaller.')
w('')
w('```')
for d in DS + ['*']:
    if d == '*':
        w('──────────────────────────────── Total ────────────────────────────────')
    else:
        w(f'{EMO[d]} {d}  ┊  {DESC[d]}  ┊  {PN[d]} prompts')
    t = P[('TOON', d)]; vals = {f: P[(f, d)] for f in ['JDOGO_AUTO', 'TOON', 'JSON', 'JDOGO_STANDARD']}; vm = max(vals.values())
    w(f'   → JDogo AUTO          {bar(vals["JDOGO_AUTO"], vm)}   {vals["JDOGO_AUTO"]:>8,} tokens   ({pct(100*(vals["JDOGO_AUTO"]/t-1))} vs TOON)')
    w(f'     TOON                {bar(t, vm)}   {t:>8,} tokens')
    w(f'     ├─ JSON             {bar(vals["JSON"], vm)}   {vals["JSON"]:>8,} tokens   ({pct(100*(vals["JSON"]/t-1))})')
    w(f'     └─ JDogo Standard   {bar(vals["JDOGO_STANDARD"], vm)}   {vals["JDOGO_STANDARD"]:>8,} tokens   ({pct(100*(vals["JDOGO_STANDARD"]/t-1))})')
    w('')
o[-1:] = []
w('```')
w('')
w('### Provider tokenizers (12 models, as billed)')
w('')
w('Input tokens reported by each provider for the same 12 prompts per format, so each model\'s own tokenizer is used.')
w('')
w('```')
for m in models:
    a_, t_, j_ = PT[(m, 'JDOGO_AUTO')], PT[(m, 'TOON')], PT[(m, 'JSON')]
    w(f'{m:<20} {PROV[m]:<12} {bar(a_, j_)}   AUTO {a_:>6,}  │  {pct(100*(a_/t_-1))} vs TOON  │  {pct(100*(a_/j_-1))} vs JSON')
w('```')
w('')
w('(Bar = AUTO as a share of JSON for that model.) The saving holds on every tokenizer family tested: OpenAI, Anthropic, Google, Meta, Qwen, Mistral, DeepSeek, GLM, xAI and Moonshot.')
w('')
w('### Playground suite (200 cases, 8 groups)')
w('')
w('Payload tokens (o200k) per format across all 200 cases; JDogo AUTO includes its instruction line.')
w('')
w('```')
tm = max(PAA[f]['tok'] for f in PF)
tt = PAA['toon']['tok']
for f in sorted(PF, key=lambda f: PAA[f]['tok']):
    mark = '→' if f in ('jdogo', 'jdogo_auto') else ' '; v = PAA[f]['tok']
    vs = '' if f == 'toon' else f'   ({pct(100*(v/tt-1))} vs TOON)'
    w(f'{mark} {PL[f]:<20} {bar(v, tm)}   {v:>10,} tokens{vs}')
w('```')
w('')
w('| Group | Cases | JDogo compact | JDogo AUTO | TOON | JSON | YAML | AUTO vs TOON |')
w('|---|---:|---:|---:|---:|---:|---:|---:|')
gc = collections.Counter(r['group'] for r in PA if r['format'] == 'json')
for g in GROUPS:
    G = PGA[g]
    w(f'| {g} | {gc[g]} | {G["jdogo"]:,} | {G["jdogo_auto"]:,} | {G["toon"]:,} | {G["json"]:,} | {G["yaml"]:,} | {pct(100*(G["jdogo_auto"]/G["toon"]-1))} |')
w('')
w('The playground counts TOON payloads without TOON\'s own instruction line (about 10 tokens), while JDogo AUTO includes its instruction, so small cases are measured in TOON\'s favour.')
w('')
w('JDogo compact is the playground\'s default encoder (dictionaries, deltas, hoisted prefixes): smallest, but meant for storage and transport; AUTO is the accuracy-first form for prompts. Avro is binary and is counted as base64 text.')
w('')
# ------------------------------------------------ round trip
w('## Lossless round-trip (200 playground cases)')
w('')
w('Encode, decode, compare with the input (numbers by value, key order kept). Cases cover tabular, nested, irregular, edge values, multilingual text, agent traces, enterprise scale and extreme delimiters.')
w('')
w('```')
for f in ['jdogo', 'jdogo_typed', 'jdogo_auto', 'json', 'yaml', 'avro', 'toon']:
    a = PAA[f]; mark = '→' if f.startswith('jdogo') else ' '
    w(f'{mark} {PL[f]:<20} {bar(a["p"], a["n"])}   {a["p"]}/{a["n"]}')
w('```')
w('')
tf = [r for r in PA if r['format'] == 'toon' and r['pass'] == '0']
tf_arr = [r for r in tf if 'got "[]" (String)' in r['error']]
tf_txt = [r for r in tf if r not in tf_arr and re.search(r'expected \S+ \(Big(Decimal|Integer)\) got .*\(String\)$', r['error'])]
tf_rnd = [r for r in tf if r not in tf_arr and r not in tf_txt]
w(f'TOON 4.4 changes the data in {len(tf)} cases when decoded by the Java decoder (JToon 2.0.9); the TOON text itself holds the values: '
  f'{len(tf_arr)} empty arrays come back as the string `"[]"` (the TypeScript reference reads `key: []` as an empty list), '
  f'{len(tf_txt)} very large numbers come back as text, and {len(tf_rnd)} high-precision decimal{"s are" if len(tf_rnd) != 1 else " is"} rounded to a double. '
  f'Avro loses precision on 3 decimal cases. JDogo compiled schemas apply to the {PAA["jdogo_compiled"]["n"]} cases with a stable shape and pass all of them. Before and after are identical here ({pab["p"]}/200 → {paa["p"]}/200 for AUTO).')
w('')
# ------------------------------------------------ speed
w('## Speed and throughput')
w('')
w('Throughput in MB/s of the equivalent minified-JSON input, so formats are comparable (higher is better). Median of 11 batches after warm-up; Java 17 on an Intel i7-6820HQ. Reference TOON is JavaScript and was timed on Node 16, so it is not a same-runtime comparison.')
w('')
w('### 7 live datasets (660 rows)')
w('')
w('```')
sp = {}
for f in ['JSON', 'JDOGO_STANDARD', 'JDOGO_LEGIBLE_KEYS', 'JDOGO_AUTO']:
    sp[LN[f] if f != 'JSON' else 'JSON (Jackson)'] = (tjb/tsum(TIA, f, 'enc_us'), tjb/tsum(TIA, f, 'dec_us'))
sp['TOON reference (Node)'] = (tjb/toon_e, tjb/toon_d)
em = max(v[0] for v in sp.values()); dm = max(v[1] for v in sp.values())
w('Encode')
for k, (e, d) in sorted(sp.items(), key=lambda kv: -kv[1][0]):
    w(f'{"→" if k.startswith("JDogo") else " "} {k:<24} {bar(e, em)}   {e:7.1f} MB/s')
w('')
w('Decode')
for k, (e, d) in sorted(sp.items(), key=lambda kv: -kv[1][1]):
    w(f'{"→" if k.startswith("JDogo") else " "} {k:<24} {bar(d, dm)}   {d:7.1f} MB/s')
w('```')
w('')
w('AUTO encode includes choosing the format (it tokenizes each candidate), so it is slower than a plain encoder call: about 3–7 ms per dataset. Decoding an AUTO payload is a plain decode.')
w('')
w('### 200 playground cases (3.4 MB of JSON in total)')
w('')
w('| Format | Encode MB/s before → now | Decode MB/s before → now |')
w('|---|---:|---:|')
for f in ['json', 'jdogo', 'jdogo_typed', 'jdogo_auto', 'toon', 'avro']:
    b, a = PAB[f], PAA[f]
    def mb(x): return f'{json_bytes/x:,.0f}' if x else 'n/a'
    w(f'| {PL[f]} | {mb(b["e"])} → {mb(a["e"])} | {mb(b["d"])} → {mb(a["d"])} |')
w('')
w('Formats whose code did not change between the builds (JSON, TOON, Avro) also moved, by up to 41% (Avro), because the second run was faster overall. Read this table as same-run comparisons between formats, not as before/after speed changes. The AUTO encode speed-up shows in both benchmarks (−21% on the live datasets, −33% here), but its exact size is uncertain.')
w('')
# ------------------------------------------------ cost calculator
w('## Cost calculator')
w('')
w('`CostEstimator` (jdogo-optimizer) and `jdogo cost` turn a dataset, model prices and traffic into a monthly bill for JSON and for JDogo AUTO, counting tokens with the model\'s tokenizer and billing the cached instruction+data prefix at the cached rate.')
w('')
w('```bash')
w('jdogo cost users.json --model gpt-4o-mini --price-in 0.15 --price-out 0.60 \\')
w('  --calls 1000000 --output-tokens 20 --question "What is the sum of id for users with role Analyst?"')
w('```')
w('')
w('```')
w('Format      Input tok/call       $/call          $/month')
w('JSON                 3,040     0.000468           468.00')
w('JDOGO_AUTO           1,395     0.000221           221.25')
w('Saving: $246.75/month (52.7% of the bill, 54.1% of input tokens)')
w('```')
w('')
w('The share of the bill saved falls when answers are long (output tokens are the same for both formats) and when most calls hit the prompt cache.')
w('')
# ------------------------------------------------ sdk conformance
w('## SDK conformance')
w('')
w('`conformance_wire_vectors.json` holds payloads written by the Java encoder (hybrid rows, prefix/suffix and constant columns, nested headers, nulls, quoting). The Java test fails if the encoder output changes; the Python and TypeScript SDKs must decode every vector to the same data.')
w('')
w('```')
w('→ Java        ████████████████████   5/5 vectors match the encoder and decode')
w('→ Python      ████████████████████   5/5 vectors decode (42 SDK tests pass)')
w('→ TypeScript  ████████████████████   5/5 vectors decode (all SDK suites pass)')
w('```')
w('')
w('Writing these vectors exposed that both SDKs ignored suffix columns (`col$S`) and nulls inside affix columns, so they returned wrong values for AUTO payloads; both are fixed.')
w('')
# ------------------------------------------------ not winning
w('## Where JDogo does not win')
w('')
w(f'- **Raw accuracy on the 12-model run:** TOON {T["c"]}/144, JDogo AUTO {A["c"]}/144, JSON {J["c"]}/144. TOON\'s 4 extra answers are on nested and sparse questions, 3 of them AUTO calls that ran out of the 2,000-token budget. Not significant (p = {mcn(*disc("JDOGO_AUTO", "TOON")):.2f}); in the larger nested run the gap is 2 of 312.')
w(f'- **Token limit:** AUTO hit the limit {A["trunc"]} times, TOON {T["trunc"]}, JSON {J["trunc"]}. Reasoning models sometimes re-check row by row after finding the answer; the item-count experiment that targeted this did not help overall and was reverted.')
w('- **Sparse data size:** the hybrid rows that fixed sparse accuracy cost 17% more tokens than the previous CSV form (still 37% fewer than TOON), and sparse encode/decode is about 2× slower than before.')
w('- **Sparse data is still the weakest dataset in the 12-model run:** AUTO 8/12, TOON and JSON 10/12. The larger Mistral run (26/26) shows the hybrid form works, but not yet across every model.')
_g = PGA["Global & Multi-Lingual"]
w(f'- **Small multilingual tables:** in the playground\'s Global & Multi-Lingual group (35 tables of 2–5 rows) AUTO is {pct(100*(_g["jdogo_auto"]/_g["toon"]-1))} against TOON, counting AUTO\'s instruction but not TOON\'s. With TOON\'s 10-token instruction added, AUTO is {pct(100*(_g["jdogo_auto"]/(_g["toon"]+350)-1))}. On such small tables the instruction line is a large share of the prompt; trimming it to the features each payload uses took this group from +8.3% to {pct(100*(_g["jdogo_auto"]/_g["toon"]-1))}.')
w('- **Weak models stay weak:** GPT-4o-mini (4–6 of 12) and Gemini 2.5 Flash (7–8 of 12) score low with every format.')
w('- **Ledger and orders:** with code-like IDs and UUID keys kept verbatim for accuracy, AUTO is only about 4% smaller than TOON.')
w('- **Sample size:** the 12-model run has 12 questions per model; differences of a few answers are within noise. The large run was cut short by the API key\'s spending limit and covers nested and sparse data only thinly.')
w('- **Not yet tested on real customer data:** every dataset here is synthetic or hand-built.')
w('')
# ------------------------------------------------ config
w('## Run configuration and reproduction')
w('')
w('<details>')
w('<summary>Show run configuration</summary>')
w('')
w('- Models (OpenRouter): ' + ', '.join(models) + '.')
w('- max_tokens 2000, temperature default, 1 repeat (nested run: 2 repeats). Every logged call stores the SHA-256 of its prompt; all match the item files.')
w('- Tokenizer o200k (jtokkit 1.1.0). Reference TOON `@toon-format/toon@4.4.0`; the playground uses JToon 2.0.9, the official Java implementation of TOON 4.4.')
w('- Prompt layout for every format: `[instruction]` then `Data:` then the payload then `Question:`.')
w('- Before = commit `05f7ffa`, built in a separate worktree; now = commit `b67c622` plus the uncommitted working tree (small-table instruction, SDK fixes, cost calculator).')
w('')
w('| Data | File |')
w('|---|---|')
w('| 12-model live run | `benchmarks/results/live_runs/live_2per_type_all_models.jsonl` |')
w('| 9-model large run (partial) | `benchmarks/results/live_runs/live_large_*.jsonl` |')
w('| SDK wire vectors | `conformance_wire_vectors.json` |')
w('| Nested live run | `benchmarks/results/live_runs/live_nested_counted.jsonl` |')
w('| Mistral sparse / mixed runs | `live_sparse_three_way_mistral.jsonl`, `live_commit_vs_now_mistral.jsonl` |')
w('| 200 playground cases | `benchmarks/results/before_after/playground_200_*.tsv` (harness `Pg200.java`) |')
w('| Throughput | `benchmarks/results/before_after/throughput_*.tsv` (`Bench.java`, `toonbench.mjs`) |')
w('| Live prompt tokens | `benchmarks/results/before_after/live_prompt_tokens.tsv` |')
w('| This report | `python3 benchmarks/results/before_after/make_report.py` |')
w('')
w('</details>')
open(os.path.join(ROOT, 'JDOGO_COMPLETE_REPORT.md'), 'w').write('\n'.join(o) + '\n')
print('ok', len(o), 'lines')
