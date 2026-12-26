# This is the first step for ETL pipelines: Extraction.

import json
import logging #built-in library for tracking events, errors and status updates
from pathlib import Path

logger = logging.getLogger(__name__)

def extract_events(path:Path):
    events = []
    rejected = []

    with path.open("r",encoding="utf-8") as f:
        for li, line in enumerate(f):
            if not line.strip():
                continue

            try:
                event = json.loads(line)

                if not isinstance(event,dict):
                    raise ValueError(f'Expected a JSON object, received {type(event)}')

                events.append(event)

            except (json.JSONDecodeError, ValueError) as error:
                rejected.append({
                    "Line Number": li,
                    "reason": str(error),
                    "original record": line.strip()
                })

                logger.warning(f"Rejected malformed record at line {li}")

    logger.info(f"Extracted {len(events)} events & rejected {len(rejected)}.")