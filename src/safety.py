from src.models import Track, Zone, Train


class SafetyController:
    """Bartlomiej's module: block zone safety rules, weight validation, and station braking."""

    def __init__(self, track: Track) -> None:
        self.track = track

    def check_station_weight(self, train: Train, station: Zone) -> tuple[bool, str]:
        """
        TODO (Bartlomiej - 3.0):
        Verify that train.weight_kg does not exceed station.max_weight_kg.
        Returns (True, "OK") or (False, "rejection reason").
        """
        raise NotImplementedError("To be implemented by Bartlomiej")

    def can_enter_zone(self, train: Train, target_zone: Zone, current_time_ms: int) -> tuple[bool, str]:
        """
        TODO (Bartlomiej - 3.0):
        Check whether target_zone is free using half-open interval [start, end)
        and enforce safe block separation.
        """
        raise NotImplementedError("To be implemented by Bartlomiej")

    def process_braking_before_station(self, train: Train, brakes_zone: Zone, current_time_ms: int) -> str:
        """
        TODO (Bartlomiej - 3.0):
        Handle entry into the final brake run before the station (verify if Station
        is clear or hold the train on the brake run).
        """
        raise NotImplementedError("To be implemented by Bartlomiej")