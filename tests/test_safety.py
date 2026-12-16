import unittest

from src.models import Track, TrackSegment, Zone, Train
from src.safety import SafetyController


def make_track() -> Track:
    station = Zone("Station", [TrackSegment("station", "Station", 5000)], max_weight_kg=1000.0)
    lift = Zone("Lift Hill", [TrackSegment("lift", "Lift Hill", 10000)])
    brakes = Zone("Station Brakes", [TrackSegment("brakes", "Station Brakes", 3000)])
    return Track([station, lift, brakes])


class TestStationWeight(unittest.TestCase):
    def setUp(self):
        self.track = make_track()
        self.safety = SafetyController(self.track)
        self.station = self.track.get_zone("Station")

    def test_lighter_train_ok(self):
        ok, msg = self.safety.check_station_weight(Train(1, 950.0), self.station)
        self.assertTrue(ok)
        self.assertEqual(msg, "OK")

    def test_weight_equal_to_limit_ok(self):
        ok, _ = self.safety.check_station_weight(Train(1, 1000.0), self.station)
        self.assertTrue(ok)

    def test_too_heavy_rejected(self):
        ok, msg = self.safety.check_station_weight(Train(2, 1100.0), self.station)
        self.assertFalse(ok)
        self.assertIn("exceeds", msg)

    def test_invalid_weight_rejected(self):
        ok, _ = self.safety.check_station_weight(Train(3, -50.0), self.station)
        self.assertFalse(ok)

    def test_no_limit_means_ok(self):
        lift = self.track.get_zone("Lift Hill")
        ok, _ = self.safety.check_station_weight(Train(2, 99999.0), lift)
        self.assertTrue(ok)


class TestCanEnterZone(unittest.TestCase):
    def setUp(self):
        self.track = make_track()
        self.safety = SafetyController(self.track)
        self.lift = self.track.get_zone("Lift Hill")
        self.t1 = Train(1, 950.0)
        self.t2 = Train(2, 900.0)

    def test_empty_zone_ok(self):
        ok, _ = self.safety.can_enter_zone(self.t1, self.lift, 0)
        self.assertTrue(ok)

    def test_occupied_zone_blocked(self):
        self.lift.occupy(self.t1, 0)
        ok, msg = self.safety.can_enter_zone(self.t2, self.lift, 5000)
        self.assertFalse(ok)
        self.assertIn("Train #1", msg)

    def test_half_open_interval_end(self):
        self.lift.occupy(self.t1, 0)
        self.assertFalse(self.safety.can_enter_zone(self.t2, self.lift, 9999)[0])
        self.assertTrue(self.safety.can_enter_zone(self.t2, self.lift, 10000)[0])

    def test_after_release_ok(self):
        self.lift.occupy(self.t1, 0)
        self.lift.release()
        ok, _ = self.safety.can_enter_zone(self.t2, self.lift, 1000)
        self.assertTrue(ok)


class TestBrakingBeforeStation(unittest.TestCase):
    def setUp(self):
        self.track = make_track()
        self.safety = SafetyController(self.track)
        self.station = self.track.get_zone("Station")
        self.brakes = self.track.get_zone("Station Brakes")
        self.t1 = Train(1, 950.0)
        self.t2 = Train(2, 900.0)

    def test_station_clear(self):
        self.brakes.occupy(self.t1, 20000)
        msg = self.safety.process_braking_before_station(self.t1, self.brakes, 20000)
        self.assertTrue(msg.startswith("BRAKING"))
        self.assertIn("23000", msg)

    def test_station_frees_before_arrival(self):
        self.station.occupy(self.t2, 17000)
        self.brakes.occupy(self.t1, 20000)
        msg = self.safety.process_braking_before_station(self.t1, self.brakes, 20000)
        self.assertTrue(msg.startswith("BRAKING"))

    def test_station_busy_hold(self):
        self.station.occupy(self.t2, 20000)
        self.brakes.occupy(self.t1, 20000)
        msg = self.safety.process_braking_before_station(self.t1, self.brakes, 20000)
        self.assertTrue(msg.startswith("HOLD"))
        self.assertEqual(self.brakes.occupied_until_ms, 25000)
        self.assertFalse(self.safety.can_enter_zone(Train(3, 800.0), self.brakes, 24000)[0])


if __name__ == "__main__":
    unittest.main()
