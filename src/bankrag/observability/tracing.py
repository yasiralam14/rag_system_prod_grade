from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from typing import Any


@dataclass
class RunTrace:
    query: str
    model: str
    index_version: str
    trace_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    started_at: float = field(default_factory=time.perf_counter)
    events: list[dict[str, Any]] = field(default_factory=list)

    def add(self, name: str, **attrs: Any) -> None:
        self.events.append(
            {
                "name": name,
                "elapsed_ms": round((time.perf_counter() - self.started_at) * 1000, 2),
                **attrs,
            }
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "trace_id": self.trace_id,
            "query": self.query,
            "model": self.model,
            "index_version": self.index_version,
            "elapsed_ms": round((time.perf_counter() - self.started_at) * 1000, 2),
            "events": self.events,
        }
