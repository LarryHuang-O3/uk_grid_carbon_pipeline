import logging

from dataclasses import dataclass, field
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any, Iterator

import requests

from .bronze import write_bronze
from .client import get_json
from .config import (BRONZE_DIR, 
                     CARBON_BASE_URL, 
                     CARBON_DATASETS, 
                     CARBON_MAX_DAYS_PER_REQUEST,)

log = logging.getLogger(__name__)

@dataclass 
class IngestResult:
    files: list[Path] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    def extend(self, other: "IngestResult") -> None:
        self.files.extend(other.files)
        self.errors.extend(other.errors)

# Helpers

def to_carbon_ts(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")

def date_chunk(start: datetime, 
               end: datetime, 
               max_days: int) -> Iterator[tuple[datetime, datetime]]:
    
    if start >= end:
        raise ValueError(f"start ({start}) must be before the end({end})")
    step = timedelta(days= max_days)
    current = start
    while current < end:
        chunk_end = min(current + step, end)
        yield current, chunk_end
        current = chunk_end

def validate_carbon_payload(payload: Any) -> None:
    """Raise ValueError if the response is not real carbon data."""
    if not isinstance(payload, dict):
        raise ValueError("expected a JSON object")
    if "error" in payload:
        raise ValueError(f"API returned an error: {payload['error']}")
    if "data" not in payload:
        raise ValueError("response has no 'data' key")
    
def ingest_carbon(session: requests.Session,
                  start: datetime, 
                  end: datetime, 
                  run_id: str, 
                  base_dir: Path = BRONZE_DIR,) -> IngestResult:
    
    result = IngestResult()

    for dataset, template in CARBON_DATASETS.items():
        for chunk_start, chunk_end in date_chunk(start, end, CARBON_MAX_DAYS_PER_REQUEST):
            url = CARBON_BASE_URL + template.format(start= to_carbon_ts(chunk_start), 
                                                    end= to_carbon_ts(chunk_end))
            try:
                payload, final_url = get_json(session, url)
                validate_carbon_payload(payload)
            except (requests.RequestException, ValueError) as exc:
                msg = f"carbon/{dataset} {to_carbon_ts(chunk_start)} -> {to_carbon_ts(chunk_end)}: {exc}"
                log.error(msg)
                result.errors.append(msg)
                continue

            path = write_bronze(source= "carbon", 
                                dataset= dataset, 
                                payload= payload, 
                                request_url= final_url,
                                run_id= run_id, 
                                extra_meta= {"window_start": chunk_start.isoformat(),
                                             "window_end" : chunk_end.isoformat()},
                                base_dir= base_dir,
                                             )
            log.info("carbon/%s -> %s", dataset, path.name)
            result.files.append(path)

    return result



