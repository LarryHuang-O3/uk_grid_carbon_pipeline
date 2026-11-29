import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .config import BRONZE_DIR


def count_records(payload: Any) -> int:
    if isinstance(payload, dict):
        data = payload.get("data")
        if isinstance(data, list):
            return len(data)
        hourly = payload.get("hourly")
        if isinstance(hourly, dict) and isinstance(hourly.get("time"), list):
            return len(hourly["time"])
    if isinstance(payload, list):
        return len(payload)
    return 1


def write_bronze(
    *,
    source: str,
    dataset: str,
    payload: Any,
    request_url: str,
    run_id: str,
    name_hint: str | None = None,
    extra_meta: dict[str, Any] | None = None,
    base_dir: Path = BRONZE_DIR,
) -> Path:
    
    ingested_at = datetime.now(timezone.utc)

    envelope = {
        "_meta": {
            "source": source,
            "dataset": dataset,
            "run_id": run_id,
            "ingested_at": ingested_at.isoformat(),
            "request_url": request_url,
            "record_count": count_records(payload),
            **(extra_meta or {}),
        },
        "payload": payload,
    }

    out_dir = Path(base_dir) / source / dataset / f"ingest_date={ingested_at:%Y-%m-%d}"
    out_dir.mkdir(parents=True, exist_ok=True)

    filename = f"{ingested_at:%Y%m%dT%H%M%S_%f}Z"
    if name_hint:
        filename += f"_{name_hint}"
    path = out_dir / f"{filename}.json"

    tmp_path = path.with_suffix(".json.tmp")
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(envelope, f, ensure_ascii=False)
    os.replace(tmp_path, path)

    return path