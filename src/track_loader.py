try:
    from .models import Zone, Track
except ImportError:
    from models import Zone, Track
import csv


def create_track(path: str):
    with open(path, encoding="utf-8") as f:
        csv_data = csv.reader(f)
        next(csv_data, None)
        data = [line for line in csv_data]

    zones = []
    main_track_segments = []

    for segment in data:
        seg_id, segment_type, name, length, min_speed, max_weight, max_duration_ms = segment

        max_duration_ms = int(max_duration_ms)
        max_weight = float(max_weight) if max_weight else None

        match segment_type:
            case "station":
                new_zone = Zone(
                    name=name,
                    length=length,
                    segment_type=segment_type,
                    max_duration_ms=max_duration_ms,
                    max_weight=max_weight
                )
                zones.append(new_zone)

            case "lift":
                new_zone = Zone(
                    name=name,
                    length=length,
                    segment_type=segment_type,
                    max_duration_ms=max_duration_ms,
                )
                zones.append(new_zone)

            case "main_track":
                new_zone = Zone(
                    name=name,
                    length=length,
                    segment_type=segment_type,
                    max_duration_ms=max_duration_ms,
                    min_speed=min_speed
                )
                zones.append(new_zone)

            case "brakes":
                new_zone = Zone(
                    name=name,
                    length=length,
                    segment_type=segment_type,
                    max_duration_ms=max_duration_ms,
                )
                zones.append(new_zone)

            case _:
                raise ValueError(f"Nieznany typ odcinka w CSV: {segment_type}")

    return Track(zones)
