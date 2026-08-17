from abc import ABC, abstractmethod
from typing import Any, Dict, List

import requests


class BaseApi(ABC):
    """Абстрактный базовый класс для API-сервисов."""

    @abstractmethod
    def get_country_coordinates(self, country: str) -> Dict[str, float]:
        """Получает географические координаты страны (boundingbox)."""
        pass

    @abstractmethod
    def get_aeroplanes(self, country: str) -> List[Dict[str, Any]]:
        """Получает список самолётов в воздушном пространстве страны."""
        pass


class AeroplanesApi(BaseApi):
    """Класс для работы с API nominatim и opensky-network."""

    def __init__(self) -> None:
        self.nominatim_url = "https://nominatim.openstreetmap.org/search"
        self.opensky_url = "https://opensky-network.org/api/states/all"

    def get_country_coordinates(self, country: str) -> Dict[str, float]:
        """Получает координаты boundingbox для страны."""
        params: Dict[str, str] = {"q": country, "format": "json", "limit": "1"}
        headers = {"User-Agent": "aircraft-project/0.1"}
        response = requests.get(self.nominatim_url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        if not data:
            raise ValueError(f"Страна '{country}' не найдена")
        boundingbox = data[0]["boundingbox"]
        south, north, west, east = map(float, boundingbox)
        return {"south": south, "north": north, "west": west, "east": east}

    def get_aeroplanes(self, country: str) -> List[Dict[str, Any]]:
        """Получает список самолётов в заданной стране."""
        coords = self.get_country_coordinates(country)
        params = {
            "lamin": coords["south"],
            "lamax": coords["north"],
            "lomin": coords["west"],
            "lomax": coords["east"],
        }
        response = requests.get(self.opensky_url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        if data.get("states") is None:
            return []
        result = []
        for state in data["states"]:
            result.append(
                {
                    "icao24": state[0],
                    "callsign": state[1].strip() if state[1] else "",
                    "origin_country": state[2],
                    "time_position": state[3],
                    "last_contact": state[4],
                    "longitude": state[5],
                    "latitude": state[6],
                    "baro_altitude": state[7],
                    "on_ground": state[8],
                    "velocity": state[9],
                    "true_track": state[10],
                    "vertical_rate": state[11],
                    "sensors": state[12],
                    "geo_altitude": state[13],
                    "squawk": state[14],
                    "spi": state[15],
                    "position_source": state[16],
                }
            )
        return result
