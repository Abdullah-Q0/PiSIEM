
import logging

import pandas as pd
from pydantic import ValidationError

from src.schemas import AuthenticationEvent

logger = logging.getLogger(__name__)

EVENT_COLUMNS = list(AuthenticationEvent.model_fields)


def transform_events(raw_events):

    valid_events = []
    rejected = []
    evaluation_labels = []

    seen_events = {}

    for raw_event in raw_events:

        event = raw_event.copy()

        # Remove evaluation labels before validation.
        ground_truth = event.pop("ground_truth", None)

        # Normalize categorical fields.
        for field in [
            "status",
            "event_type",
            "authentication_method"
        ]:
            if isinstance(event.get(field), str):
                event[field] = event[field].strip().lower()

        try:
            validated = AuthenticationEvent.model_validate(
                event
            )

        except ValidationError as error:

            rejected.append({
                "reason": "schema_validation_failed",
                "details": str(error),
                "raw_record": raw_event
            })

            continue

        record = validated.model_dump(mode="json")
        event_id = record["event_id"]

        # Check for duplicate or conflicting event IDs.
        if event_id in seen_events:

            reason = (
                "duplicate_event_id"
                if seen_events[event_id] == record
                else "conflicting_event_id"
            )

            rejected.append({
                "reason": reason,
                "raw_record": raw_event
            })

            continue

        seen_events[event_id] = record

        valid_events.append(record)

        if ground_truth is not None:
            evaluation_labels.append({
                "event_id": event_id,
                "ground_truth": ground_truth
            })

