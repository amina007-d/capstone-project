"""REST service: /anonymize and /restore.

Run: py -m uvicorn src.gateway.api:app --port 8000
Logs contain only counts and types, never the text or the values.
"""
import logging
import os

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from . import ner
from .pseudonymizer import detect, pseudonymize, restore
from .store import InMemoryStore

log = logging.getLogger("gateway")
app = FastAPI(title="PII Anonymization Gateway", version="0.1.0")
store = InMemoryStore(ttl_seconds=int(os.getenv("PII_MAPPING_TTL", "900")))
MAX_CHARS = 20000


class AnonymizeIn(BaseModel):
    text: str = Field(max_length=MAX_CHARS)


class RestoreIn(BaseModel):
    session_id: str
    text: str


@app.get("/health")
def health():
    return {"status": "ok", "ner": ner.enabled()}


@app.post("/anonymize")
def anonymize(req: AnonymizeIn):
    try:
        spans = detect(req.text, use_ner=ner.enabled())
    except Exception:
        # Fail closed: if the check could not run, the client must not send the text.
        log.exception("detection failed")
        raise HTTPException(status_code=503, detail="Detection unavailable; do not send the text.")
    masked, mapping, entities = pseudonymize(req.text, spans)
    session_id = store.put(mapping)
    log.info("anonymize: %d entities, types=%s", len(entities), sorted({e["type"] for e in entities}))
    return {"session_id": session_id, "text": masked, "entities": entities}


@app.post("/restore")
def restore_text(req: RestoreIn):
    mapping = store.get(req.session_id)
    if mapping is None:
        raise HTTPException(status_code=404, detail="Session expired or unknown.")
    text, unknown = restore(req.text, mapping)
    return {"text": text, "unknown_placeholders": unknown}
