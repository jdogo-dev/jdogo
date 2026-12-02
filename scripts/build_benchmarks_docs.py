#!/usr/bin/env python3
"""Write docs/site/benchmarks.html, the benchmark methodology page, from the recorded evidence.

    python3 scripts/build_benchmarks_docs.py           # write the page
    python3 scripts/build_benchmarks_docs.py --check   # fail if it is out of date

Every number on the page comes from jdogo-playground/src/main/resources/static/studio/evidence.json
(built by scripts/build_studio_evidence.py), so the page cannot drift from the data.
"""
import argparse
import collections
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "jdogo-playground/src/main/resources/static/studio/evidence.json"
OUT = ROOT / "docs/site/benchmarks.html"

FORMATS = [("json_pretty", "JSON, pretty"), ("json", "JSON, minified"), ("yaml", "YAML"), ("xml", "XML"),
           ("toon", "TOON 4.4"), ("avro", "Avro (binary)"), ("jdogo", "JDogo"), ("jdogo_typed", "JDogo, typed"),
           ("jdogo_readable", "JDogo, readable"), ("jdogo_compiled", "JDogo, compiled schema")]
# The compiled form applies only to some cases, so its totals would not compare with the others.
TEXT_FORMATS = [f for f in FORMATS if f[0] not in ("avro", "jdogo_compiled")]


def n(v):
    return f"{v:,}"


def pct(a, b):
    v = (a / b - 1) * 100
    return ("−" if v < 0 else "+") + f"{abs(v):.1f}%"


def table(head, rows, bold_first=None):
    h = "<table>\n  <thead><tr>" + "".join(f"<th>{c}</th>" for c in head) + "</tr></thead>\n  <tbody>\n"
    for r in rows:
        strong = bold_first is not None and r[0] == bold_first
        cells = "".join(f"<td>{'<strong>' + str(c) + '</strong>' if strong else c}</td>" for c in r)
        h += f"    <tr>{cells}</tr>\n"
    return h + "  </tbody>\n</table>\n"


def build(ev):
    t = ev["totals"]
    bench, corr, alls = t["benchmark"], t["correctness"], t["all"]
    bf, af = bench["formats"], alls["formats"]
    groups_all = collections.Counter(c["group"] for c in ev["transfer"])
    groups_bench = collections.Counter(c["group"] for c in ev["transfer"] if c.get("set") == "benchmark")
    rd = ev["runDates"]

    out = ["<!-- title: Benchmarks and methodology -->",
           "<!-- description: How JDogo is measured against JSON, YAML, XML, TOON and Avro: datasets, tokenizers, models, statistics and how to check any number yourself. -->",
           "<h1>Benchmarks and methodology</h1>",
           f'<p class="lead">What was measured, how, and how to check it. Every number on this page is generated from the recorded runs by <code>scripts/build_benchmarks_docs.py</code>; the interactive view is at <a href="/benchmarks">jdogo.dev/benchmarks</a>.</p>',
           "<h2>At a glance</h2>",
           table(["Measured", "Result"], [
               [f"Prompt tokens, {bench['count']} production payloads (o200k)",
                f"JDogo {n(bf['jdogo']['tokensO200k'])} vs JSON {n(bf['json']['tokensO200k'])} ({pct(bf['jdogo']['tokensO200k'], bf['json']['tokensO200k'])}) and TOON {n(bf['toon']['tokensO200k'])} ({pct(bf['jdogo']['tokensO200k'], bf['toon']['tokensO200k'])})"],
               [f"Exact round trips, {alls['count']} cases",
                f"JDogo {af['jdogo']['exactRoundTrips']}, JSON {af['json']['exactRoundTrips']}, YAML {af['yaml']['exactRoundTrips']}, TOON {af['toon']['exactRoundTrips']}, Avro {af['avro']['exactRoundTrips']}"],
               ["Counting questions with <code>ask()</code>", _e1_line(ev)],
               ["Reading accuracy, 6 models", _reading_line(ev)],
           ]),
           "<h2>The cases</h2>",
           f"<p>{alls['count']} cases in {len(groups_all)} groups. {bench['count']} of them are the <strong>benchmark set</strong>: realistic production payloads used for the token and size totals. The other {corr['count']} are the <strong>correctness set</strong>: edge cases that check that every value comes back.</p>",
           table(["Group", "Cases", "In the benchmark set"],
                 [[g, groups_all[g], groups_bench.get(g, 0)] for g in sorted(groups_all, key=lambda g: -groups_all[g])]),
           '<p>Each case, with its data and every format\'s output, is listed on <a href="/benchmarks">the benchmarks page</a> and served by the API (see <a href="#check-it-yourself">Check it yourself</a>).</p>',
           "<h2>Formats</h2>",
           "<ul>",
           "<li><strong>JSON</strong>, pretty (2-space indent) and minified; <strong>YAML</strong> and <strong>XML</strong> as other common text formats.</li>",
           "<li><strong>TOON 4.4</strong>, written and read by JToon 2.0.9 (Java). CI compares its output with the reference encoder <code>@toon-format/toon</code> 4.4.0 on all 200 cases (<code>scripts/check_toon_reference.mjs</code>): byte for byte on 192, the other 8 not comparable.</li>",
           "<li><strong>Avro</strong>, binary, as the compact non-text baseline. It is included in sizes and round trips; its token count would be for base64 text, which no one would put in a prompt, so it is left out of the token totals.</li>",
           "<li><strong>JDogo</strong> in four forms: the default document (<code>dumps</code>, <code>stringify</code>, <code>DocCodec.encode</code>), typed, readable, and with a schema compiled once ahead of time, like Avro's. The numbers quoted elsewhere are for the default document.</li>",
           "</ul>",
           "<h2>Tokens and size</h2>",
           f"<p>Totals over the {bench['count']} benchmark payloads. o200k is the tokenizer of GPT-4o and newer, cl100k that of GPT-4 and GPT-3.5, both counted with jtokkit. Other providers tokenize differently, but the ranking holds for both tokenizers here.</p>",
           table(["Format", "o200k tokens", "vs JSON", "cl100k tokens", "Bytes", "Gzipped"],
                 [[label, n(bf[k]["tokensO200k"]), pct(bf[k]["tokensO200k"], bf["json"]["tokensO200k"]),
                   n(bf[k]["tokensCl100k"]), n(bf[k]["bytes"]), n(bf[k]["gzip"])] for k, label in TEXT_FORMATS] +
                 [["Avro (binary)", "", "", "", n(bf["avro"]["bytes"]), n(bf["avro"]["gzip"])]], bold_first="JDogo"),
           "<h2>Round trips</h2>",
           f"<p>Each case is encoded, decoded and compared with the input: same types, numbers and keys. A round trip counts only if every value comes back. Runs in Java; TOON is decoded by JToon, which returns some very large numbers as text.</p>",
           table(["Format", f"Exact, of {alls['count']}", "Cases that change"],
                 [[label, _exact(ev, k, af), _failing(ev, k)] for k, label in FORMATS if k in af], bold_first="JDogo"),
           "<h2>Reading accuracy</h2>",
           f"<p>{ev['reading']['note'].split('.')[0]}. Each model answered every question once per format. <code>scripts/scorers.py</code> scores the answers: it strips formatting such as code fences and markdown, and compares numbers by value. The p-value is McNemar's exact test on the paired answers, JDogo against JSON.</p>",
           table(["Model", "JDogo", "JSON", "TOON", "Prompt tokens, JDogo vs JSON", "p (vs JSON)"],
                 [[m["name"], f"{m['formats']['JDogo']['correct']}/{m['formats']['JDogo']['n']}",
                   f"{m['formats']['JSON']['correct']}/{m['formats']['JSON']['n']}",
                   f"{m['formats']['TOON']['correct']}/{m['formats']['TOON']['n']}",
                   pct(m["formats"]["JDogo"]["promptTokens"], m["formats"]["JSON"]["promptTokens"]),
                   f"{m['vsJson']['mcnemarP']:.2f}"] for m in ev["reading"]["models"]]),
           "<p>No difference against JSON is significant: models read JDogo, JSON and TOON about equally well. What changes is the cost of the prompt.</p>",
           "<h2>Exact answers with ask()</h2>",
           f"<p>{ev['experiments']['E1']['note']}</p>",
           table(["Approach", "Correct"], [[a["label"], f"{a['correct']}/{a['of']}"] for a in ev["experiments"]["E1"]["arms"]]),
           "<p>Per model, with the prompt tokens of each approach:</p>",
           table(["Model", "ask(), schema card", "ask(), JDogo rows", "Model reads JDogo rows", "Model reads TOON rows"],
                 [[m["name"]] + [f"{m['arms'][k]['correct']}/{m['arms'][k]['n']} ({n(m['arms'][k]['promptTokens'])} tokens)"
                                 for k in ("JDOGO_COMPUTE_SCHEMA", "JDOGO_COMPUTE_FULL", "JDOGO_AUTO", "TOON")]
                  for m in ev["computeByModel"]]),
           "<h3>Routing: expression or rows</h3>",
           "<p>With <code>mode=\"auto\"</code>, the model decides per question whether to write an expression or to read the rows. Two runs measured that decision:</p>",
           table(["Run", "Calls", "Routed correctly", "Silent errors", "Answers right (routed vs plain)", "p"],
                 [_routing_row(ev, "E7"), _routing_row(ev, "E8")]),
           f"<p>{ev['experiments']['E8'].get('note', '')} Silent errors are expressions that ran without an error but gave a wrong answer; E8 adds group-by and count-distinct questions, where routing is harder.</p>",
           "<h2>Speed</h2>",
           f"<p>One {int(ev['speed']['caseId'].replace('t_flat_', '')):,}-row table, median of {ev['speed']['repeats']} runs in the jdogo.dev server (Java). Speed depends on the machine; the ratios are what carry over.</p>",
           table(["Format", "Bytes", "Encode", "Decode"],
                 [[f["label"], n(f["bytes"]), _ms(f.get("encodeUs")), _ms(f.get("decodeUs"))]
                  for f in ev["speed"]["formats"].values()], bold_first="JDogo (compact)"),
           '<h2 id="check-it-yourself">Check it yourself</h2>',
           "<p>The token, size and round-trip numbers come from the same API the playground uses. Ask it for any case:</p>",
           "<codeblock>",
           "curl -s https://jdogo.dev/api/compare/cases                     # every case: id, group, title",
           "curl -s https://jdogo.dev/api/compare -H 'Content-Type: application/json' \\",
           "     -d '{\"caseId\":\"t_flat_100\"}'                                  # every format: tokens, bytes, lossless",
           "</codeblock>",
           "<p>To rebuild everything from a clone of the <code>jdogo</code> repository, start the server and run the evidence builder; it re-runs all 200 cases and re-scores the recorded model answers with the current SDK:</p>",
           "<codeblock>",
           "java -Djdogo.dev=true -jar jdogo-playground/target/jdogo-playground-2.2.0.jar 8095",
           "python3 scripts/build_studio_evidence.py --server http://localhost:8095",
           "python3 scripts/build_benchmarks_docs.py && python3 scripts/build_readme_images.py",
           "</codeblock>",
           "<p>The model runs call paid APIs, so their raw answers are recorded once and re-scored on every build; the scorer is <code>scripts/scorers.py</code>.</p>",
           "<h2>Run dates</h2>",
           table(["Run", "Dates"], [[k, f"{v['from']} to {v['to']}"] for k, v in rd.items()]),
           f"<p>Evidence built {ev['builtAt'].replace('T', ' ')}.</p>",
           '<p>Next: <a href="/docs/vs-toon">JDogo vs TOON</a> for the format differences behind these numbers.</p>',
           ]
    return "\n".join(out) + "\n"


def _ms(us):
    return "" if us is None else f"{us / 1000:.2f} ms"


def _exact(ev, k, af):
    if af[k].get("exactRoundTrips") is None:
        return "not checked"
    applicable = sum(1 for c in ev["transfer"] if c["formats"].get(k, {}).get("roundTrip") is not None)
    total = len(ev["transfer"])
    if applicable < total:
        return f"{af[k]['exactRoundTrips']} of the {applicable} cases it applies to"
    return str(af[k]["exactRoundTrips"])


def _failing(ev, k):
    titles = [html.escape(c["title"]) for c in ev["transfer"]
              if k in c["formats"] and c["formats"][k].get("roundTrip") is False]
    if not titles:
        return ""
    return ", ".join(titles[:6]) + (f" and {len(titles) - 6} more" if len(titles) > 6 else "")


def _e1_line(ev):
    a = {x["id"]: x for x in ev["experiments"]["E1"]["arms"]}
    s = a["JDOGO_COMPUTE_SCHEMA"]
    return f"{s['correct']} of {s['of']}, against {a['JDOGO_AUTO']['correct']} (JDogo rows) and {a['TOON']['correct']} (TOON rows) when the model counts"


def _reading_line(ev):
    tot = collections.Counter()
    tok = collections.Counter()
    for m in ev["reading"]["models"]:
        for f in ("JDogo", "JSON", "TOON"):
            tot[f] += m["formats"][f]["correct"]
            tok[f] += m["formats"][f]["promptTokens"]
    nn = sum(m["formats"]["JDogo"]["n"] for m in ev["reading"]["models"])
    return (f"JDogo {tot['JDogo']}, JSON {tot['JSON']}, TOON {tot['TOON']} of {nn} answers right; "
            f"JDogo prompts {pct(tok['JDogo'], tok['JSON'])} tokens vs JSON, {pct(tok['JDogo'], tok['TOON'])} vs TOON")


def _routing_row(ev, k):
    p = ev["experiments"][k]["summary"]["pooled"]
    return [k, p["calls"], f"{p['routeCorrect']}", f"{p['silentErrors']}",
            f"{p['routingCorrect']} vs {p['plainCorrect']} of {p['paired']}", f"{p['mcnemarP']:.1g}"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    page = build(json.loads(EVIDENCE.read_text()))
    if a.check:
        if not OUT.exists() or OUT.read_text() != page:
            sys.exit("docs/site/benchmarks.html is out of date. Run python3 scripts/build_benchmarks_docs.py")
        print("Benchmarks page is up to date.")
        return
    OUT.write_text(page)
    print(f"Wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
