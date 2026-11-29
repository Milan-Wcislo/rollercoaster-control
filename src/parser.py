from dataclasses import dataclass
from src.models import Track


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
    raise NotImplementedError("To be implemented by Jakub")