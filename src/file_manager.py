import json
import os
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from .airplane import Aeroplane


class BaseFileManager(ABC):
    """Абстрактный класс для хранения самолётов."""

    @abstractmethod
    def add_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Добавление самолёта в файл."""
        pass

    @abstractmethod
    def get_aeroplanes(self, criteria: Optional[Dict[str, Any]] = None) -> List[Aeroplane]:
        """Получение самолётов по критериям."""
        pass

    @abstractmethod
    def delete_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Удаление самолёта из файла."""
        pass


class JsonFileManager(BaseFileManager):
    """Класс для сохранения информации о самолётах в JSON-файл."""

    def __init__(self, filename: str = "aeroplanes.json") -> None:
        self.filename = filename
        if not os.path.exists(self.filename):
            with open(self.filename, "w", encoding="utf-8") as f:
                json.dump([], f)

    def _load(self) -> List[Dict[str, Any]]:
        """Загружает данные из файла."""
        with open(self.filename, "r", encoding="utf-8") as f:
            data: List[Dict[str, Any]] = json.load(f)
            return data

    def _save(self, data: List[Dict[str, Any]]) -> None:
        """Сохраняет данные в файл."""
        with open(self.filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def add_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Добавляет самолёт в JSON-файл."""
        data = self._load()
        entry = {
            "callsign": aeroplane.callsign,
            "origin_country": aeroplane.origin_country,
            "velocity": aeroplane.velocity,
            "baro_altitude": aeroplane.baro_altitude,
        }
        if any(item.get("callsign") == entry["callsign"] for item in data):
            raise ValueError("Самолёт с таким позывным уже существует")
        data.append(entry)
        self._save(data)

    def get_aeroplanes(self, criteria: Optional[Dict[str, Any]] = None) -> List[Aeroplane]:
        """Возвращает список самолётов, удовлетворяющих критериям."""
        data = self._load()
        result = []
        for item in data:
            if criteria:
                if "origin_country" in criteria and item["origin_country"] != criteria["origin_country"]:
                    continue
                if "min_velocity" in criteria and item["velocity"] < criteria["min_velocity"]:
                    continue
                if "max_velocity" in criteria and item["velocity"] > criteria["max_velocity"]:
                    continue
                if "min_altitude" in criteria and item["baro_altitude"] < criteria["min_altitude"]:
                    continue
                if "max_altitude" in criteria and item["baro_altitude"] > criteria["max_altitude"]:
                    continue
            result.append(
                Aeroplane(
                    callsign=item["callsign"],
                    origin_country=item["origin_country"],
                    velocity=item["velocity"],
                    baro_altitude=item["baro_altitude"],
                )
            )
        return result

    def delete_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Удаляет самолёт из файла по позывному."""
        data = self._load()
        updated = [item for item in data if item.get("callsign") != aeroplane.callsign]
        if len(updated) == len(data):
            raise ValueError("Самолёт не найден")
        self._save(updated)
