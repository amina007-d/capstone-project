"""Mapping store with automatic expiry.

The thin implementation keeps the mapping in process memory, so original values
are never written to disk. The planned Redis store with AES-GCM encryption will
implement the same two methods.
"""
import threading
import time
import uuid


class InMemoryStore:
    def __init__(self, ttl_seconds=900, clock=time.monotonic):
        self.ttl, self.clock = ttl_seconds, clock
        self._data, self._lock = {}, threading.Lock()

    def put(self, mapping):
        session_id = uuid.uuid4().hex
        with self._lock:
            self._purge()
            self._data[session_id] = (self.clock() + self.ttl, mapping)
        return session_id

    def get(self, session_id):
        with self._lock:
            self._purge()
            item = self._data.get(session_id)
        return item[1] if item else None

    def _purge(self):
        now = self.clock()
        for k in [k for k, (exp, _) in self._data.items() if exp <= now]:
            del self._data[k]
