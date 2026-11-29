from __future__ import annotations


class TrackSegment:
    def __init__(self, segment_type: str, name: str, duration_ms: int, g_force: float = 1.0):
        self.segment_type: str = segment_type
        self.name: str = name
        self.duration_ms: int = duration_ms
        self.g_force: float = g_force

    def __repr__(self):
        return f"TrackSegment('{self.name}', type='{self.segment_type}', {self.duration_ms}ms)"


class Train:
    def __init__(self, train_id: int, weight_kg: float):
        self.train_id: int = train_id
        self.weight_kg: float = weight_kg
        self.current_zone: Zone | None = None
        self.zone_entered_at_ms: int | None = None

    def get_current_segment(self, current_time_ms: int):
        """Returns the exact track segment the train is currently traversing"""
        if self.current_zone is None or self.zone_entered_at_ms is None:
            return None
        elapsed_ms = current_time_ms - self.zone_entered_at_ms
        return self.current_zone.get_segment_at(elapsed_ms)

    def __repr__(self):
        zone_name = self.current_zone.name if self.current_zone else "Out of track"
        return f"Train(id={self.train_id}, weight={self.weight_kg}kg, zone='{zone_name}')"


class Zone:
    """Seperates main track from other important zones like station, lift, brakes"""

    def __init__(
        self,
        name: str,
        segments: list[TrackSegment],
        max_weight_kg: float | None = None,
    ):
        if not segments:
            raise ValueError(f"Strefa '{name}' musi zawierać co najmniej jeden odcinek.")
        self.name: str = name
        self.segments: list[TrackSegment] = segments
        self.max_weight_kg: float | None = max_weight_kg
        self.occupied_by: Train | None = None
        self.occupied_until_ms: int | None = None

    @property
    def duration_ms(self):
        return sum(seg.duration_ms for seg in self.segments)

    def get_segment_at(self, elapsed_ms: int):
        """Returns the segment corresponding to elapsed_ms since entering the zone."""
        if elapsed_ms < 0:
            return self.segments[0]
        accumulated = 0
        for segment in self.segments:
            accumulated += segment.duration_ms
            if elapsed_ms < accumulated:
                return segment
        return self.segments[-1]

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
        self.occupied_until_ms = start_time_ms + self.duration_ms
        train.current_zone = self
        train.zone_entered_at_ms = start_time_ms

    def release(self):
        self.occupied_by = None
        self.occupied_until_ms = None

    def __repr__(self):
        status = f"occupied by #{self.occupied_by.train_id}" if self.occupied_by else "free"
        return f"Zone('{self.name}', segments={len(self.segments)}, duration={self.duration_ms}ms, {status})"


class Track:
    def __init__(self, zones: list[Zone]):
        if not zones:
            raise ValueError("Track must have at least 1 zone")
        self.zones: list[Zone] = zones

    def get_zone(self, name: str):
        for zone in self.zones:
            if zone.name == name:
                return zone
        raise ValueError(f"Unknown Zone: {name}")

    def get_next_zone(self, current_zone: Zone):
        idx = self.zones.index(current_zone)
        next_idx = (idx + 1) % len(self.zones)
        return self.zones[next_idx]
