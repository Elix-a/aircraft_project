from typing import Any, Dict, List


class Aeroplane:
    """Класс для хранения информации о самолёте."""

    callsign: str
    origin_country: str
    velocity: float
    baro_altitude: float

    def __init__(self, callsign: str, origin_country: str, velocity: float, baro_altitude: float) -> None:
        """Инициализация объекта самолёта с валидацией."""
        if not callsign:
            raise ValueError("Позывной не может быть пустым")
        if not origin_country:
            raise ValueError("Страна регистрации не может быть пустой")
        if velocity < 0:
            raise ValueError("Скорость не может быть отрицательной")
        if baro_altitude < 0:
            raise ValueError("Высота не может быть отрицательной")
        self.callsign = callsign
        self.origin_country = origin_country
        self.velocity = float(velocity)
        self.baro_altitude = float(baro_altitude)

    def __str__(self) -> str:
        return (
            f"{self.callsign} ({self.origin_country}) | speed: {self.velocity} m/s | altitude: {self.baro_altitude} m"
        )

    def __lt__(self, other: "Aeroplane") -> bool:
        return self.velocity < other.velocity

    def __gt__(self, other: "Aeroplane") -> bool:
        return self.velocity > other.velocity

    def __le__(self, other: "Aeroplane") -> bool:
        return self.velocity <= other.velocity

    def __ge__(self, other: "Aeroplane") -> bool:
        return self.velocity >= other.velocity

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.callsign == other.callsign and self.velocity == other.velocity

    def compare_by_altitude(self, other: "Aeroplane") -> int:
        """Сравнение по высоте. Возвращает -1, 0 или 1."""
        if self.baro_altitude < other.baro_altitude:
            return -1
        elif self.baro_altitude > other.baro_altitude:
            return 1
        return 0

    @staticmethod
    def cast_to_object_list(data: List[Dict[str, Any]]) -> List["Aeroplane"]:
        """Преобразует список словарей в список объектов Aeroplane."""
        aeroplanes = []
        for item in data:
            try:
                callsign = str(item.get("callsign", "")).strip()
                origin_country = str(item.get("origin_country", "")).strip()
                velocity = float(item.get("velocity", 0) or 0)
                altitude = float(item.get("baro_altitude", 0) or 0)
                if not callsign:
                    continue
                aeroplanes.append(Aeroplane(callsign, origin_country, velocity, altitude))
            except (ValueError, TypeError):
                continue
        return aeroplanes
