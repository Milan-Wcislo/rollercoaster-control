from __future__ import annotations


class Train:
    def __init__(self, train_id: int, weight_kg: float):
        self.train_id: int = train_id
        self.weight_kg: float = weight_kg
        self.current_zone: Zone | None = None
        self.zone_entered_at_ms: int | None = None

    def __repr__(self):
        zone_name = self.current_zone.name if self.current_zone else "Out of track"
        return f"Train(id={self.train_id}, weight={self.weight_kg}kg, zone='{zone_name}')"


class Zone:
    """Seperates a track to segments"""

    def __init__(
        self,
        segment_type: str,
        name: str,
        length: float,
        min_speed: int | None = None,
        max_weight: float | None = None,
        max_duration_ms: int | None = None, 
        # g_force: float = 1.0,
    ):
        self.segment_type: str = segment_type
        self.name: str = name
        self.length = length
        self.min_speed = min_speed
        self.max_weight: float | None = max_weight
        self.max_duration_ms: int = max_duration_ms
        self.occupied_by: Train | None = None
        self.occupied_until_ms: int | None = None
        # self.g_force: float = g_force

    def is_free(self, current_time_ms: int):
        """Checks if zone is empty"""
        if self.occupied_by is None:
            return True
        if self.occupied_until_ms is not None and current_time_ms >= self.occupied_until_ms:
            return True
        return False

    def occupy(self, train: Train, start_time_ms: int):
        """Assigns a train to current Zone"""
        self.occupied_by = train
        self.occupied_until_ms = start_time_ms + self.max_duration_ms
        train.current_zone = self
        train.zone_entered_at_ms = start_time_ms

    def release(self):
        self.occupied_by = None
        self.occupied_until_ms = None

    def __repr__(self):
        status = f"occupied by #{self.occupied_by.train_id}" if self.occupied_by else "free"
        return f"Zone('{self.name}', {status})"


class Track:
    """Whole track"""
    def __init__(self, zones: list[Zone]):
        if not zones:
            raise ValueError("Track must have at least 1 zone")
        self.zones: list[Zone] = zones

    def get_zone(self, seg_type: str):
        for zone in self.zones:
            if zone.segment_type == seg_type:
                return zone
        raise ValueError(f"Unknown Zone: {seg_type}")

    def get_next_zone(self, current_zone: Zone):
        idx = self.zones.index(current_zone)
        next_idx = (idx + 1) % len(self.zones)
        return self.zones[next_idx]

    def __repr__(self):
        track = self.zones
        return f"Track alignment: {track}"
