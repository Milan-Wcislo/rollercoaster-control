from src.track_loader import create_track
from src.models import Train
from src.safety import SafetyController
from src.parser import load_sensor_events


def main(test_path, track_layout_path) -> None:
    # 1. Milan
    track = create_track(track_layout_path)
    known_trains = {1: Train(1, 950.0), 2: Train(2, 1100.0)}

    # 2. Bartlomiej
    safety = SafetyController(track)

    # 3. Jakub
    events, rejected_logs = load_sensor_events(
        test_path,
        track=track,
        known_train_ids=set(known_trains.keys()),
    )

    for event in events:
        train = known_trains[event.train_id] 
        zone = track.get_zone(event.zone)

        if event.event == "DEPARTURE_REQUEST":
            ok, msg = safety.check_station_weight(train, zone)
            print(f"{event.time_ms:>6} ms | Train #{train.train_id} | {msg}")

        elif event.event == "ENTER":
            ok, msg = safety.can_enter_zone(train, zone, event.time_ms)
            if ok:
                zone.occupy(train, event.time_ms)
                if zone.name == "Station Brakes":
                    msg = safety.process_braking_before_station(train, zone, event.time_ms)
            print(f"{event.time_ms:>6} ms | Train #{train.train_id} | {zone.name:<15} | {msg}")

        elif event.event == "EXIT":
            if zone.occupied_by == train:
                zone.release()
                print(f"{event.time_ms:>6} ms | Train #{train.train_id} | {zone.name:<15} | EXIT")

    print("\n--- REJECTED SENSOR READINGS ---")
    for err in rejected_logs:
        print(err)


if __name__ == "__main__":
    TEST_PATH = "tests/test_run.csv"
    TRACK_LAYOUT_PATH = "data/zone_data.csv"
    main(TEST_PATH, TRACK_LAYOUT_PATH)