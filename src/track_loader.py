from .models import Track, TrackSegment, Zone
import csv

def create_track(path: str):
    with open(path, encoding="utf-8") as f:
        csv_data = csv.reader(f)
        next(csv_data, None)
        data = [line for line in csv_data]

    zones = []
    main_track_segments = []

    for segment in data:
        seg_id, seg_type, name, length, min_speed, max_weight, g_force, duration_ms = segment

        duration_ms = int(duration_ms)
        g_force = float(g_force)
        max_weight = float(max_weight) if max_weight else None

        if seg_type != "main_track" and main_track_segments:
            zones.append(Zone(name="Main Track", segments=main_track_segments))
            main_track_segments = []

        match seg_type:
            case "station":
                new_zone = Zone(
                    name=name,
                    segments=[TrackSegment(name, seg_type, duration_ms, g_force)],
                    max_weight_kg=max_weight,
                )
                zones.append(new_zone)

            case "lift":
                new_zone = Zone(
                    name=name,
                    segments=[TrackSegment(name, seg_type, duration_ms, g_force)],
                )
                zones.append(new_zone)

            case "main_track":
                main_track_segments.append(
                    TrackSegment(name, seg_type, duration_ms, g_force)
                )

            case "brakes":
                new_zone = Zone(
                    name=name,
                    segments=[TrackSegment(name, seg_type, duration_ms, g_force)],
                )
                zones.append(new_zone)

            case _:
                raise ValueError(f"Nieznany typ odcinka w CSV: {seg_type}")

    if main_track_segments:
        zones.append(Zone(name="Trasa glowna", segments=main_track_segments))

    return Track(zones)
