from dataclasses import dataclass
from models import Track
from track_loader import create_track
import csv


@dataclass
class SensorEvent:
    """Validated single sensor event parsed from CSV."""
    time_ms: int
    zone: str
    train_id: int
    event: str
    weight_kg: float


def load_sensor_events(csv_path: str, track: Track, known_train_ids: set[int],):
    """
    TODO (Jakub - 3.0):
    1. Read sensor events from csv_path.
    2. Filter out invalid rows (negative/zero weight, sensor_status != 'OK',
       unknown train_id, unknown zone name in track, malformed values).
    3. Sort valid events chronologically by time_ms.
    Returns (valid_events, rejected_log_messages).
    """
    with open(csv_path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter=";"))

    i = 1
    rejected_log_messages = []
    for r in rows:
        try:
            r["time_ms"] = int(r["time_ms"])
            if r["time_ms"] < 0:
                rejected_log_messages.append(f"Reading {i}: incorrect time_ms: {r["time_ms"]}")
                r["time_ms"] = None
        except ValueError:
            rejected_log_messages.append(f"Reading {i}: incorrect time_ms: {r["time_ms"]}")
            r["time_ms"] = None
        try:
            track.get_zone(r["zone"])
        except ValueError:
            rejected_log_messages.append(f"Reading {i}: incorrect zone: {r["zone"]}")
        try:
            r["train_id"] = int(r["train_id"])
            if r["train_id"] not in known_train_ids:
                rejected_log_messages.append(f"Reading {i}: incorrect train_id: {r["train_id"]}")
                r["train_id"] = None
        except ValueError:
            rejected_log_messages.append(f"Reading {i}: incorrect train_id: {r["train_id"]}")
        if r["event"] not in ["DEPARTURE_REQUEST", "EXIT", "ENTER", "READING"]:
            rejected_log_messages.append(f"Reading {i}: incorrect event: {r["event"]}")
            r["event"] = None
        try:
            r["weight_kg"] = float(r["weight_kg"])
            if r["weight_kg"] <= 0:
                rejected_log_messages.append(f"Reading {i}: incorrect weight_kg: {r["weight_kg"]}")
                r["weight_kg"] = None
        except ValueError:
            rejected_log_messages.append(f"Reading {i}: incorrect train_id: {r["weight_kg"]}")
            r["weight_kg"] = None
        if r["sensor_status"] != "OK":
            rejected_log_messages.append(f"Reading {i}: incorrect sensor_status: {r["sensor_status"]}")
            r["sensor_status"] = None
        i += 1

    valid_events = []
    for r in rows:
        x = True
        for name in r:
            if r[name] is None:
                x = False
        if x:
            valid_events.append(SensorEvent(r["time_ms"], r["zone"], r["train_id"], r["event"], r["weight_kg"]))

    valid_events.sort(key=lambda e: e.time_ms)

    return valid_events, rejected_log_messages
