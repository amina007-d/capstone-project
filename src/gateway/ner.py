"""NER component selected by the PoC: WikiNEuRal (mBERT) with dynamic int8 quantization.

The model is loaded once, on first use. Set PII_NER=off to run without it (rules
and gazetteer only), for example in unit tests.
"""
import os
import threading

MODEL = "Babelscape/wikineural-multilingual-ner"
REVISION = "bed6ee7a45d2827b6c90a4fd7983f0241ae0a5c1"
TYPES = {"PER": "PERSON", "LOC": "LOCATION", "ORG": "ORGANIZATION"}

_lock = threading.Lock()
_pipe = None

def _select_quant_engine(torch):
    """x86 uses fbgemm; Apple Silicon and other ARM CPUs need qnnpack."""
    engines = torch.backends.quantized.supported_engines
    if "fbgemm" not in engines and "qnnpack" in engines:
        torch.backends.quantized.engine = "qnnpack"


def enabled():
    return os.getenv("PII_NER", "on").lower() != "off"


def _load():
    global _pipe
    with _lock:
        if _pipe is None:
            import torch
            from transformers import AutoModelForTokenClassification, AutoTokenizer, pipeline

            torch.set_num_threads(int(os.getenv("PII_NER_THREADS", "2")))
            tok = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
            model = AutoModelForTokenClassification.from_pretrained(MODEL, revision=REVISION).eval()
            _select_quant_engine(torch)
            model = torch.ao.quantization.quantize_dynamic(model, {torch.nn.Linear}, dtype=torch.qint8)
            _pipe = pipeline("token-classification", model=model, tokenizer=tok,
                             aggregation_strategy="first", stride=64, device=-1)
    return _pipe


def find_entities(text, min_score=0.5):
    if not enabled() or not text.strip():
        return []
    spans = []
    for r in _load()(text):
        label = TYPES.get(r["entity_group"])
        if label and r["score"] >= min_score:
            start, end = int(r["start"]), int(r["end"])
            while end > start and not text[end - 1].isalnum():  # drop trailing punctuation
                end -= 1
            spans.append({"start": start, "end": end, "type": label, "source": "ner", "score": float(r["score"])})
    return spans
