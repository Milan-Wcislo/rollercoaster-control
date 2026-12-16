"""Terminalowy symulator wózków. Uruchom: python simulator.py  (Ctrl+C kończy)"""
import sys
import time

from src.models import Train
from src.safety import SafetyController
from src.track_loader import create_track
import os

TEST_PATH = "tests/test_run3_errors.csv"
TRACK_LAYOUT_PATH = "data/zone_data.csv"
TICK_MS = 500
DELAY_S = 0.1
END_MS = 200000    # długość symulacji
PROGRESS_BAR = 30            # szerokość paska postępu


def draw(track, trains, now, log):
    os.system("cls")
    print(f"=== ROLLERCOASTER ===  time: {now / 1000:6.1f} s\n")
    for zone in track.zones:
        train = zone.occupied_by
        bar, info = "." * PROGRESS_BAR, "free"
        if train:
            done = min((now - train.zone_entered_at_ms) / zone.max_duration_ms, 1)
            pos = int(done * (PROGRESS_BAR - 1))
            bar = "." * pos + str(train.train_id) + "." * (PROGRESS_BAR - 1 - pos)
            info = f"{train.weight_kg:.0f} kg" + ("  Waiting" if done >= 1 else "")
        print(f"{zone.name:<16} [{bar}] {info}")
    print("\nEvents:")
    print("\n".join(log[-8:]))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    track = create_track(TRACK_LAYOUT_PATH)
    for zone in track.zones:
        if zone.max_duration_ms <= 0:
            # Zone cannot reach 5000
            zone.max_duration_ms = 5000
            time.sleep(2)
    safety = SafetyController(track)
    station = track.get_zone("station")
    trains = [Train(1, 900.0), Train(2, 1100.0)]
    waiting = list(trains)
    held = set()
    log = []

    def note(now, train, text):
        log.append(f"{now / 1000:6.1f} s  Train #{train.train_id}: {text}")

    for now in range(0, END_MS + 1, TICK_MS):
        if waiting and station.occupied_by is None:
            train = waiting.pop(0)
            station.occupy(train, now)
            note(now, train, "On station")

        for train in trains:
            zone = train.current_zone
            if zone is None or now - train.zone_entered_at_ms < zone.max_duration_ms:
                continue

            if zone is station:
                ok, msg = safety.check_station_weight(train, station)
                if not ok:
                    note(now, train, msg)
                    train.weight_kg -= 60
                    note(now, train, "-1 passenger")
                    station.occupy(train, now)
                    continue

            target = track.get_next_zone(zone)
            ok, msg = safety.can_enter_zone(train, target, now)
            if target.occupied_by is None and ok:
                zone.release()
                target.occupy(train, now)
                held.discard(train)
                note(now, train, f"enter -> {target.name}")
            else:
                zone.occupied_until_ms = now + TICK_MS
                if train not in held:
                    held.add(train)
                    note(now, train, f"STOP, {target.name} occupied")

        draw(track, trains, now, log)
        time.sleep(DELAY_S)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nEnd of simulation")