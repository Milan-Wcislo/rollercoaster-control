from src.track_loader import create_track
from src.models import Train
from src.safety import SafetyController
from src.parser import load_sensor_events

def main(test_path, track_layout_path) -> None:
    track = create_track(track_layout_path)
    known_trains = {1: Train(1, 950.0), 2: Train(2, 950.0)}

    safety = SafetyController(track)

    events, rejected_logs = load_sensor_events(
        test_path,
        track=track,
        known_train_ids=known_trains.keys(),
    )

    blocked = set()

    for event in events:
        train = known_trains[event.train_id]
        zone = track.get_zone(event.zone)
        train.weight_kg = event.weight_kg
        prefix = f"{event.time_ms:>6} ms | Train #{train.train_id} | {zone.name:} |"

        if event.event == "DEPARTURE_REQUEST":
            ok, msg = safety.check_station_weight(train, zone)
            if ok:
                blocked.discard(train.train_id)
            else:
                blocked.add(train.train_id)
            print(f"{prefix} {msg}")

        elif train.train_id in blocked:
            continue

        elif event.event == "ENTER":
            ok, msg = safety.can_enter_zone(train, zone, event.time_ms)
            if ok:
                zone.occupy(train, event.time_ms)
                if zone.segment_type == "brakes":
                    msg = safety.process_braking_before_station(train, zone, event.time_ms)
            print(f"{prefix} {msg}")

        elif event.event == "EXIT":
            if zone.occupied_by is train:
                zone.release()
                print(f"{prefix} EXIT")

    print("\n--- REJECTED SENSOR READINGS ---")
    for error in rejected_logs:
        print(error)


if __name__ == "__main__":
    TEST_PATH = "tests/test_run3_errors.csv"
    TRACK_LAYOUT_PATH = "data/zone_data.csv"
    main(TEST_PATH, TRACK_LAYOUT_PATH)