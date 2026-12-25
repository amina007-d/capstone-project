"""Run one NER model on the fixed test set and the latency set.

Each model runs in its own process so that memory and timing are not mixed.
Usage: py poc/ner_cpu/run_poc.py --model kaznerd_large [--threads 2]
"""
import argparse
import json
import os
import platform
import time
from pathlib import Path

import psutil

HERE = Path(__file__).parent
# Revisions are pinned so that the run can be repeated with the same weights.
MODELS = {
    "kaznerd_large": ("yeshpanovrustem/xlm-roberta-large-kaznerd", "11a9cc854f82546f5f03850178b015e344f08dc1"),
    "wikineural_mbert": ("Babelscape/wikineural-multilingual-ner", "bed6ee7a45d2827b6c90a4fd7983f0241ae0a5c1"),
    "xlmr_base_wikiann": ("Davlan/xlm-roberta-base-wikiann-ner", "642b9a14e71df124c43c67e47703a91341576dfb"),
}
WARMUP = 3

def _select_quant_engine(torch):
    """x86 uses fbgemm; Apple Silicon and other ARM CPUs need qnnpack."""
    engines = torch.backends.quantized.supported_engines
    if "fbgemm" not in engines and "qnnpack" in engines:
        torch.backends.quantized.engine = "qnnpack"


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=MODELS, required=True)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--quantize", action="store_true", help="dynamic int8 quantization of linear layers")
    ap.add_argument("--out", default=str(HERE / "results"))
    args = ap.parse_args()

    import torch
    import transformers
    from transformers import AutoModelForTokenClassification, AutoTokenizer, pipeline

    from metrics import map_label, percentile, score

    torch.set_num_threads(args.threads)
    name, rev = MODELS[args.model]
    key = args.model + ("_int8" if args.quantize else "")
    proc = psutil.Process()
    rss0 = proc.memory_info().rss

    t0 = time.perf_counter()
    tok = AutoTokenizer.from_pretrained(name, revision=rev)
    model = AutoModelForTokenClassification.from_pretrained(name, revision=rev)
    model.eval()
    if args.quantize:
        _select_quant_engine(torch)
        model = torch.ao.quantization.quantize_dynamic(model, {torch.nn.Linear}, dtype=torch.qint8)
    ner = pipeline("token-classification", model=model, tokenizer=tok,
                   aggregation_strategy="first", stride=64, device=-1)
    load_s = time.perf_counter() - t0
    params = sum(p.numel() for p in model.parameters())

    def predict(text):
        spans = []
        for r in ner(text):
            label = map_label(r["entity_group"])
            if label:
                spans.append({"start": int(r["start"]), "end": int(r["end"]), "label": label,
                              "score": float(r["score"]), "text": text[r["start"]:r["end"]]})
        return spans

    prompts = load_jsonl(HERE / "data" / "test_prompts.jsonl")
    long_texts = load_jsonl(HERE / "data" / "latency_texts.jsonl")

    for p in prompts[:WARMUP]:
        predict(p["text"])

    predictions, short_ms = {}, []
    for p in prompts:
        t = time.perf_counter()
        predictions[p["id"]] = predict(p["text"])
        short_ms.append((time.perf_counter() - t) * 1000)

    long_ms = {}
    for p in long_texts:
        t = time.perf_counter()
        predict(p["text"])
        long_ms.setdefault(p["lang"], []).append((time.perf_counter() - t) * 1000)
    all_long = [x for v in long_ms.values() for x in v]

    table, errors = score(prompts, predictions)
    result = {
        "model": name, "revision": rev, "key": key, "quantized": args.quantize, "parameters": params,
        "load_seconds": round(load_s, 2),
        "rss_mb_after_run": round((proc.memory_info().rss - rss0) / 2**20),
        "latency_short_ms": {"p50": round(percentile(short_ms, 50), 1), "p95": round(percentile(short_ms, 95), 1)},
        "latency_2000_chars_ms": {
            "p50": round(percentile(all_long, 50), 1), "p95": round(percentile(all_long, 95), 1),
            "per_lang_p95": {k: round(percentile(v, 95), 1) for k, v in long_ms.items()},
            "mean_chars": round(sum(len(p["text"]) for p in long_texts) / len(long_texts)),
        },
        "metrics": table,
        "environment": {
            "python": platform.python_version(), "torch": torch.__version__,
            "transformers": transformers.__version__, "threads": args.threads,
            "cpu": platform.processor() or platform.machine(), "logical_cpus": os.cpu_count(),
            "os": platform.platform(),
        },
    }
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{key}.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(out / f"{key}_predictions.jsonl", "w", encoding="utf-8") as f:
        for p in prompts:
            f.write(json.dumps({"id": p["id"], "pred": predictions[p["id"]]}, ensure_ascii=False) + "\n")
    with open(out / f"{key}_errors.jsonl", "w", encoding="utf-8") as f:
        for e in errors:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
    m = table["ALL/ALL"]
    print(f"{key}: recall_strict={m['recall_strict']:.3f} precision={m['precision']:.3f} "
          f"p95_2000={result['latency_2000_chars_ms']['p95']} ms")


if __name__ == "__main__":
    main()
