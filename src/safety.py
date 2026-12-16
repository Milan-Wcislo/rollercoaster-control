from src.models import Track, Zone, Train


class SafetyController:
    """Bartlomiej's module: block zone safety rules, weight validation, and station braking."""

    def __init__(self, track: Track) -> None:
        self.track = track

    def check_station_weight(self, train: Train, station: Zone) -> tuple[bool, str]:
        """Verify that train.weight_kg does not exceed station.max_weight_kg."""
        limit = station.max_weight_kg
        if limit is None:
            return True, "OK"

        if train.weight_kg <= 0:
            return False, f"REJECTED: invalid train weight {train.weight_kg} kg"

        if train.weight_kg > limit:
            return False, (
                f"REJECTED: weight {train.weight_kg} kg exceeds "
                f"station limit {limit} kg"
            )

        return True, "OK"

    def can_enter_zone(self, train: Train, target_zone: Zone, current_time_ms: int) -> tuple[bool, str]:
        """Check whether target_zone is free, occupancy is a half-open interval [start, end)."""
        if target_zone.occupied_by is train:
            return True, "ENTER OK"

        if self._is_free_at(target_zone, current_time_ms):
            return True, "ENTER OK"

        blocker = target_zone.occupied_by
        return False, (
            f"STOP: zone occupied by Train #{blocker.train_id} "
            f"until {target_zone.occupied_until_ms} ms"
        )

    def process_braking_before_station(self, train: Train, brakes_zone: Zone, current_time_ms: int) -> str:
        """Let the train into the station if it is clear on arrival, otherwise hold it on the brakes."""
        station = self.track.get_next_zone(brakes_zone)
        arrival_ms = current_time_ms + brakes_zone.duration_ms

        if self._is_free_at(station, arrival_ms):
            return f"BRAKING: station clear, arriving at {arrival_ms} ms"

        # keep the brake zone blocked so the next train cannot enter it
        release_ms = station.occupied_until_ms
        brakes_zone.occupied_until_ms = release_ms

        blocker = station.occupied_by
        return (
            f"HOLD: station occupied by Train #{blocker.train_id}, "
            f"train held on brakes until {release_ms} ms"
        )

    @staticmethod
    def _is_free_at(zone: Zone, time_ms: int) -> bool:
        if zone.occupied_by is None:
            return True
        if zone.occupied_until_ms is None:
            return False
        return time_ms >= zone.occupied_until_ms
