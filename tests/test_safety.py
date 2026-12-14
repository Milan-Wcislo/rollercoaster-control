"""Testy modułu safety.py (część Bartłomieja).

Uruchomienie z głównego folderu projektu:
    py -m unittest tests.test_safety -v

Tor budujemy tu ręcznie (zamiast z CSV), żeby testy sprawdzały TYLKO safety.py
i nie psuły się przez błędy w innych plikach.
"""
import unittest

from src.models import Track, TrackSegment, Zone, Train
from src.safety import SafetyController


def make_track() -> Track:
    """Mały tor-pętla: stacja -> wyciąg -> hamulce -> (z powrotem stacja)."""
    station = Zone("Station", [TrackSegment("station", "Station", 5000)], max_weight_kg=1000.0)
    lift = Zone("Lift Hill", [TrackSegment("lift", "Lift Hill", 10000)])
    brakes = Zone("Station Brakes", [TrackSegment("brakes", "Station Brakes", 3000)])
    return Track([station, lift, brakes])


class TestStationWeight(unittest.TestCase):
    def setUp(self):
        # setUp odpala się przed KAŻDYM testem -> każdy test ma świeży tor.
        self.track = make_track()
        self.safety = SafetyController(self.track)
        self.station = self.track.get_zone("Station")

    def test_lighter_train_ok(self):
        ok, msg = self.safety.check_station_weight(Train(1, 950.0), self.station)
        self.assertTrue(ok)
        self.assertEqual(msg, "OK")

    def test_weight_equal_to_limit_ok(self):
        # Granica: równo 1000 kg przy limicie 1000 kg ma przejść.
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
        lift = self.track.get_zone("Lift Hill")  # wyciąg nie ma limitu wagi
        ok, _ = self.safety.check_station_weight(Train(2, 99999.0), lift)
        self.assertTrue(ok)


class TestCanEnterZone(unittest.TestCase):
    def setUp(self):
        self.track = make_track()
        self.safety = SafetyController(self.track)
        self.lift = self.track.get_zone("Lift Hill")  # przejazd trwa 10000 ms
        self.t1 = Train(1, 950.0)
        self.t2 = Train(2, 900.0)

    def test_empty_zone_ok(self):
        ok, _ = self.safety.can_enter_zone(self.t1, self.lift, 0)
        self.assertTrue(ok)

    def test_occupied_zone_blocked(self):
        self.lift.occupy(self.t1, 0)  # pociąg 1 zajmuje wyciąg w [0, 10000)
        ok, msg = self.safety.can_enter_zone(self.t2, self.lift, 5000)
        self.assertFalse(ok)
        self.assertIn("Train #1", msg)

    def test_half_open_interval_end(self):
        self.lift.occupy(self.t1, 0)
        # 9999 ms -> jeszcze zajęte
        self.assertFalse(self.safety.can_enter_zone(self.t2, self.lift, 9999)[0])
        # 10000 ms -> koniec przedziału NIE należy do niego, więc już wolne
        self.assertTrue(self.safety.can_enter_zone(self.t2, self.lift, 10000)[0])

    def test_after_release_ok(self):
        self.lift.occupy(self.t1, 0)
        self.lift.release()  # zdarzenie EXIT
        ok, _ = self.safety.can_enter_zone(self.t2, self.lift, 1000)
        self.assertTrue(ok)


class TestBrakingBeforeStation(unittest.TestCase):
    def setUp(self):
        self.track = make_track()
        self.safety = SafetyController(self.track)
        self.station = self.track.get_zone("Station")       # 5000 ms
        self.brakes = self.track.get_zone("Station Brakes")  # 3000 ms
        self.t1 = Train(1, 950.0)
        self.t2 = Train(2, 900.0)

    def test_station_clear(self):
        self.brakes.occupy(self.t1, 20000)
        msg = self.safety.process_braking_before_station(self.t1, self.brakes, 20000)
        self.assertTrue(msg.startswith("BRAKING"))
        self.assertIn("23000", msg)  # 20000 + 3000 ms hamulców

    def test_station_frees_before_arrival(self):
        # Stacja zajęta do 22000, pociąg dojedzie w 23000 -> nie trzeba trzymać.
        self.station.occupy(self.t2, 17000)
        self.brakes.occupy(self.t1, 20000)
        msg = self.safety.process_braking_before_station(self.t1, self.brakes, 20000)
        self.assertTrue(msg.startswith("BRAKING"))

    def test_station_busy_hold(self):
        # Stacja zajęta do 25000, pociąg dojechałby w 23000 -> HOLD do 25000.
        self.station.occupy(self.t2, 20000)
        self.brakes.occupy(self.t1, 20000)
        msg = self.safety.process_braking_before_station(self.t1, self.brakes, 20000)
        self.assertTrue(msg.startswith("HOLD"))
        # Hamulce mają być zajęte dłużej, żeby kolejny pociąg w nie nie wjechał.
        self.assertEqual(self.brakes.occupied_until_ms, 25000)
        self.assertFalse(self.safety.can_enter_zone(Train(3, 800.0), self.brakes, 24000)[0])


if __name__ == "__main__":
    unittest.main()
