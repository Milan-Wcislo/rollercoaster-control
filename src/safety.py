from src.models import Track, Zone, Train


class SafetyController:
    """Bartlomiej's module: block zone safety rules, weight validation, and station braking.

    Ogólna idea (tzw. "block zone" / system blokowy):
    - Tor jest podzielony na strefy (Zone): stacja, wyciąg, trasa główna, hamulce...
    - W JEDNEJ strefie może być naraz tylko JEDEN pociąg.
    - Zanim pociąg wjedzie do kolejnej strefy, sterownik sprawdza, czy jest wolna.
      Jeśli nie jest, pociąg musi czekać (zatrzymanie).

    Każda metoda zwraca wynik + komunikat tekstowy, który main.py wypisuje na ekran.
    """

    def __init__(self, track: Track) -> None:
        # Zapamiętujemy cały tor, bo przy hamowaniu musimy znaleźć strefę,
        # która jest PO hamulcach (czyli stację).
        self.track = track

    # ------------------------------------------------------------------
    # 1. Kontrola wagi na stacji
    # ------------------------------------------------------------------
    def check_station_weight(self, train: Train, station: Zone) -> tuple[bool, str]:
        """Sprawdza, czy pociąg nie jest za ciężki, żeby odjechać ze stacji.

        Zwraca:
            (True, "OK")                 -> pociąg może odjechać
            (False, "powód odrzucenia")  -> odjazd zablokowany
        """
        limit = station.max_weight_kg

        # Jeżeli strefa nie ma ustawionego limitu (None), to nie ma czego sprawdzać
        # i przepuszczamy pociąg.
        if limit is None:
            return True, "OK"

        # Waga ujemna albo zero oznacza błędny odczyt - takiego pociągu
        # nie wypuszczamy, bo nie wiemy ile naprawdę waży.
        if train.weight_kg <= 0:
            return False, f"REJECTED: invalid train weight {train.weight_kg} kg"

        # Właściwa kontrola: waga RÓWNA limitowi jest jeszcze dozwolona,
        # dopiero WIĘKSZA od limitu blokuje odjazd.
        if train.weight_kg > limit:
            return False, (
                f"REJECTED: weight {train.weight_kg} kg exceeds "
                f"station limit {limit} kg"
            )

        return True, "OK"

    # ------------------------------------------------------------------
    # 2. Czy pociąg może wjechać do strefy
    # ------------------------------------------------------------------
    def can_enter_zone(self, train: Train, target_zone: Zone, current_time_ms: int) -> tuple[bool, str]:
        """Sprawdza, czy pociąg może wjechać do target_zone w chwili current_time_ms.

        Strefa jest zajęta w przedziale PÓŁOTWARTYM [start, end):
        - start = moment wjazdu poprzedniego pociągu (włącznie),
        - end   = start + czas przejazdu strefy (occupied_until_ms) - BEZ tej chwili.

        Czyli: jeśli poprzedni pociąg zwalnia strefę dokładnie w 10000 ms,
        to następny MOŻE wjechać w 10000 ms (strefa w tej chwili jest już wolna),
        ale NIE może w 9999 ms.
        """
        # Przypadek 1: ten sam pociąg już "siedzi" w tej strefie - to nie jest
        # kolizja z innym pociągiem, więc nie blokujemy.
        if target_zone.occupied_by is train:
            return True, "ENTER OK"

        # Przypadek 2: strefa wolna -> wjazd dozwolony.
        if self._is_free_at(target_zone, current_time_ms):
            return True, "ENTER OK"

        # Przypadek 3: w strefie jest inny pociąg -> STOP.
        # Podajemy w komunikacie kto blokuje i do kiedy, żeby log był czytelny.
        blocker = target_zone.occupied_by
        return False, (
            f"STOP: zone occupied by Train #{blocker.train_id} "
            f"until {target_zone.occupied_until_ms} ms"
        )

    # ------------------------------------------------------------------
    # 3. Hamulce przed stacją
    # ------------------------------------------------------------------
    def process_braking_before_station(self, train: Train, brakes_zone: Zone, current_time_ms: int) -> str:
        """Obsługuje pociąg, który właśnie wjechał na ostatnie hamulce przed stacją.

        main.py woła tę metodę PO tym, jak pociąg już zajął strefę hamulców.
        Pytanie brzmi: czy po przejechaniu hamulców stacja będzie wolna?
        - TAK -> pociąg normalnie hamuje i wjeżdża na stację.
        - NIE -> pociąg zostaje zatrzymany na hamulcach, aż stacja się zwolni.
        """
        # Tor jest pętlą: ... -> hamulce -> stacja -> wyciąg -> ...
        # Więc stacja to po prostu następna strefa po hamulcach.
        station = self.track.get_next_zone(brakes_zone)

        # Kiedy pociąg dojechałby do stacji, gdyby nic go nie zatrzymało:
        # moment wjazdu na hamulce + czas przejazdu przez hamulce.
        arrival_ms = current_time_ms + brakes_zone.duration_ms

        # Sprawdzamy stację na moment PRZYJAZDU, a nie "teraz" - bo jeśli
        # stacja zwolni się zanim dojedziemy, to nie ma powodu zatrzymywać pociągu.
        if self._is_free_at(station, arrival_ms):
            return f"BRAKING: station clear, arriving at {arrival_ms} ms"

        # Stacja będzie wtedy zajęta -> trzymamy pociąg na hamulcach.
        # Przedłużamy zajętość strefy hamulców do momentu, aż stacja się zwolni.
        # Dzięki temu kolejny pociąg z tyłu NIE wjedzie na hamulce
        # (bo can_enter_zone zobaczy, że hamulce są dalej zajęte).
        release_ms = station.occupied_until_ms
        brakes_zone.occupied_until_ms = release_ms

        blocker = station.occupied_by
        return (
            f"HOLD: station occupied by Train #{blocker.train_id}, "
            f"train held on brakes until {release_ms} ms"
        )

    # ------------------------------------------------------------------
    # Funkcja pomocnicza (podkreślnik na początku = "do użytku wewnątrz klasy")
    # ------------------------------------------------------------------
    @staticmethod
    def _is_free_at(zone: Zone, time_ms: int) -> bool:
        """Zwraca True, jeśli strefa jest wolna w chwili time_ms.

        To jest serce przedziału półotwartego [start, end):
        strefa jest zajęta tylko gdy  time_ms < end.
        Jeśli time_ms == end, to strefa jest już wolna.
        """
        # Nikt nie zajmuje strefy -> wolna.
        if zone.occupied_by is None:
            return True

        # Ktoś jest, ale nie wiemy do kiedy -> dla bezpieczeństwa traktujemy
        # strefę jako zajętą (lepiej zatrzymać pociąg niż ryzykować zderzenie).
        if zone.occupied_until_ms is None:
            return False

        # Zwykły przypadek: wolna od chwili end (włącznie) - stąd ">=", a nie ">".
        return time_ms >= zone.occupied_until_ms