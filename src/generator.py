import json
import random
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

random.seed(42)

OUTPUT = Path("../data/raw/auth_events.jsonl")
START = datetime(2026, 1, 1, tzinfo=timezone.utc)

USERS = [f"user_{i:03d}" for i in range(1, 101)]


def create_event(timestamp, username, ip, status, label="normal"):
    return {
        "event_id": str(uuid.uuid4()),
        "timestamp": timestamp.isoformat(),
        "username": username,
        "source_ip": ip,
        "destination_host": "auth-server-01",
        "event_type": "authentication",
        "status": status,
        "authentication_method": "password",
        "ground_truth": label
    }


def generate_normal_events(count=10000):
    events = []

    for _ in range(count):
        timestamp = START + timedelta(
            seconds=random.randint(0, 86400)
        )

        events.append(create_event(
            timestamp,
            random.choice(USERS),
            f"192.0.2.{random.randint(1, 200)}",
            random.choices(
                ["success", "failed"],
                weights=[95, 5]
            )[0]
        ))

    return events


def generate_brute_force():
    events = []
    start = START + timedelta(hours=10)

    for i in range(30):
        events.append(create_event(
            start + timedelta(seconds=i * 5),
            "user_042",
            "198.51.100.10",
            "failed",
            "brute_force"
        ))

    return events


def generate_password_spray():
    events = []
    start = START + timedelta(hours=14)

    for i, user in enumerate(USERS[:25]):
        events.append(create_event(
            start + timedelta(seconds=i * 10),
            user,
            "203.0.113.20",
            "failed",
            "password_spray"
        ))

    return events


def main():
    events = (
        generate_normal_events()
        + generate_brute_force()
        + generate_password_spray()
    )

    events.sort(key=lambda event: event["timestamp"])

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT.open("w", encoding="utf-8") as file:
        for event in events:
            file.write(json.dumps(event) + "\n")

    print(f"Generated {len(events):,} events ===> {OUTPUT}")

if __name__ == "__main__":
    main()
