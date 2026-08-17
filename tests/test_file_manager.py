from pathlib import Path

import pytest

from src.airplane import Aeroplane
from src.file_manager import JsonFileManager


@pytest.fixture
def json_file_manager(tmp_path: Path) -> JsonFileManager:
    filename = tmp_path / "test_aeroplanes.json"
    return JsonFileManager(str(filename))


def test_add_and_get(json_file_manager: JsonFileManager) -> None:
    aero = Aeroplane("UAL123", "United States", 250.0, 10000.0)
    json_file_manager.add_aeroplane(aero)
    result = json_file_manager.get_aeroplanes()
    assert len(result) == 1
    assert result[0].callsign == "UAL123"


def test_add_duplicate(json_file_manager: JsonFileManager) -> None:
    aero = Aeroplane("UAL123", "United States", 250.0, 10000.0)
    json_file_manager.add_aeroplane(aero)
    with pytest.raises(ValueError, match="Самолёт с таким позывным уже существует"):
        json_file_manager.add_aeroplane(aero)


def test_delete(json_file_manager: JsonFileManager) -> None:
    aero = Aeroplane("UAL123", "United States", 250.0, 10000.0)
    json_file_manager.add_aeroplane(aero)
    json_file_manager.delete_aeroplane(aero)
    result = json_file_manager.get_aeroplanes()
    assert len(result) == 0


def test_delete_not_found(json_file_manager: JsonFileManager) -> None:
    aero = Aeroplane("UAL123", "United States", 250.0, 10000.0)
    with pytest.raises(ValueError, match="Самолёт не найден"):
        json_file_manager.delete_aeroplane(aero)


def test_get_with_criteria_country(json_file_manager: JsonFileManager) -> None:
    a1 = Aeroplane("A1", "USA", 100.0, 1000.0)
    a2 = Aeroplane("A2", "Russia", 200.0, 5000.0)
    json_file_manager.add_aeroplane(a1)
    json_file_manager.add_aeroplane(a2)
    result = json_file_manager.get_aeroplanes({"origin_country": "Russia"})
    assert len(result) == 1
    assert result[0].callsign == "A2"


def test_get_with_criteria_velocity_range(json_file_manager: JsonFileManager) -> None:
    a1 = Aeroplane("A1", "USA", 100.0, 1000.0)
    a2 = Aeroplane("A2", "Russia", 200.0, 5000.0)
    json_file_manager.add_aeroplane(a1)
    json_file_manager.add_aeroplane(a2)
    result = json_file_manager.get_aeroplanes({"min_velocity": 150.0, "max_velocity": 250.0})
    assert len(result) == 1
    assert result[0].callsign == "A2"


def test_get_with_criteria_altitude_range(json_file_manager: JsonFileManager) -> None:
    a1 = Aeroplane("A1", "USA", 100.0, 1000.0)
    a2 = Aeroplane("A2", "Russia", 200.0, 5000.0)
    json_file_manager.add_aeroplane(a1)
    json_file_manager.add_aeroplane(a2)
    result = json_file_manager.get_aeroplanes({"min_altitude": 2000.0, "max_altitude": 6000.0})
    assert len(result) == 1
    assert result[0].callsign == "A2"
