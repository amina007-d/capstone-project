"""Build results.md from the per-model JSON files and apply the fixed criteria.

Usage: py poc/ner_cpu/summarize.py [results_dir]
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
P1, P2, P3 = 0.85, 0.80, 1000.0
ORDER = ["kaznerd_large", "kaznerd_large_int8", "wikineural_mbert", "wikineural_mbert_int8", "xlmr_base_wikiann"]


def f(x):
    return "–" if x is None else f"{x:.2f}"


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "results"
    runs = [json.loads((out / f"{k}.json").read_text(encoding="utf-8")) for k in ORDER if (out / f"{k}.json").exists()]
    env = runs[0]["environment"]
    lines = ["# PoC results", "",
             f"Environment: {env['os']}, {env['cpu']}, {env['logical_cpus']} logical CPUs, {env['threads']} threads, "
             f"Python {env['python']}, torch {env['torch']}, transformers {env['transformers']}.", "",
             "## Criteria", "",
             "| Model | P1 PER strict recall kk / ru / mixed | P2 precision | P3 p95, 2,000 chars | Result |",
             "| --- | --- | --- | --- | --- |"]
    verdicts = {}
    for r in runs:
        m = r["metrics"]
        per = [m.get(f"{lang}/PER", {}).get("recall_strict") for lang in ("kk", "ru", "mixed")]
        prec = m["ALL/ALL"]["precision"]
        p95 = r["latency_2000_chars_ms"]["p95"]
        ok = [all(x is not None and x >= P1 for x in per), prec is not None and prec >= P2, p95 <= P3]
        verdicts[r["key"]] = ok
        lines.append(f"| {r['key']} | {' / '.join(f(x) for x in per)} {'✓' if ok[0] else '✗'} | "
                     f"{f(prec)} {'✓' if ok[1] else '✗'} | {p95:.0f} ms {'✓' if ok[2] else '✗'} | "
                     f"{'pass' if all(ok) else 'fail'} |")
    lines += ["", "## Recall and precision by language and type", "",
              "Strict recall (lenient recall in brackets) / precision.", "",
              "| Model | Language | PER | LOC | ORG | All |", "| --- | --- | --- | --- | --- | --- |"]
    for r in runs:
        m = r["metrics"]
        for lang in ("kk", "ru", "mixed", "ALL"):
            cells = []
            for t in ("PER", "LOC", "ORG", "ALL"):
                v = m.get(f"{lang}/{t}")
                if not v or not v["gold"]:
                    cells.append("–")
                else:
                    cells.append(f"{f(v['recall_strict'])} ({f(v['recall_lenient'])}) / {f(v['precision'])}")
            lines.append(f"| {r['key']} | {lang} | " + " | ".join(cells) + " |")
    lines += ["", "## Cost", "", "| Model | Parameters | Load, s | Memory, MB | p50 short prompt, ms | p50 / p95, 2,000 chars, ms |",
              "| --- | --- | --- | --- | --- | --- |"]
    for r in runs:
        lat = r["latency_2000_chars_ms"]
        lines.append(f"| {r['key']} | {r['parameters'] / 1e6:.0f}M | {r['load_seconds']} | {r['rss_mb_after_run']} | "
                     f"{r['latency_short_ms']['p50']} | {lat['p50']:.0f} / {lat['p95']:.0f} |")
    (out / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
