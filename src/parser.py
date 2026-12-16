from dataclasses import dataclass
import csv

try:
    from .models import Track
except ImportError:
    from models import Track


@dataclass
class SensorEvent:
    """Validated single sensor event parsed from CSV."""
    time_ms: int
    zone: str
    train_id: int
    event: str
    weight_kg: float


def load_sensor_events(csv_path: str, track: Track, known_train_ids: set[int]):
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f, delimiter=","))

    valid_events = []
    rejected_log_messages = []

    for i, r in enumerate(rows, start=1):
        is_valid = True

        try:
            time_ms = int(r["time_ms"])
            if time_ms < 0:
                rejected_log_messages.append(f"Reading {i}: incorrect time_ms: {r['time_ms']}")
                is_valid = False
        except (ValueError, TypeError):
            rejected_log_messages.append(f"Reading {i}: incorrect time_ms: {r['time_ms']}")
            is_valid = False

        try:
            track.get_zone(r["zone"])
        except ValueError:
            rejected_log_messages.append(f"Reading {i}: incorrect zone: {r['zone']}")
            is_valid = False

        try:
            train_id = int(r["train_id"])
            if train_id not in known_train_ids:
                rejected_log_messages.append(f"Reading {i}: incorrect train_id: {r['train_id']}")
                is_valid = False
        except (ValueError, TypeError):
            rejected_log_messages.append(f"Reading {i}: incorrect train_id: {r['train_id']}")
            is_valid = False

        if r["event"] not in {"DEPARTURE_REQUEST", "EXIT", "ENTER", "READING"}:
            rejected_log_messages.append(f"Reading {i}: incorrect event: {r['event']}")
            is_valid = False

        try:
            weight_kg = float(r["weight_kg"])
            if weight_kg <= 0:
                rejected_log_messages.append(f"Reading {i}: incorrect weight_kg: {r['weight_kg']}")
                is_valid = False
        except (ValueError, TypeError):
            rejected_log_messages.append(f"Reading {i}: incorrect weight_kg: {r['weight_kg']}")
            is_valid = False

        if r["sensor_status"] != "OK":
            rejected_log_messages.append(f"Reading {i}: incorrect sensor_status: {r['sensor_status']}")
            is_valid = False

        if is_valid:
            valid_events.append(
                SensorEvent(time_ms, r["zone"], train_id, r["event"], weight_kg)
            )

    valid_events.sort(key=lambda e: e.time_ms)
    return valid_events, rejected_log_messages