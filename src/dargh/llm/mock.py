from __future__ import annotations
import hashlib
from .base import GenParams


class MockModel:
    """Deterministic offline backend for tests and CI.

    Produces stable pseudo-output keyed on (system, user, seed) so the whole
    pipeline is reproducible without a real model. The text encodes a marker
    the mock scorer reads, keeping runs deterministic end to end.
    """

    def __init__(self, model: str = "mock"):
        self.model = model

    def generate(self, system: str, user: str, params: GenParams) -> str:
        key = f"{system}|{user}|{params.seed}".encode()
        digest = hashlib.sha256(key).hexdigest()
        # Embed a deterministic marker the mock task scorer can parse.
        return f"<mock digest={digest[:16]}>\n# solution\npass\n"
