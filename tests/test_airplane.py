import pytest

from src.airplane import Aeroplane


def test_aeroplane_initialization_success() -> None:
    a = Aeroplane("UAL123", "United States", 268.79, 10203.18)
    assert a.callsign == "UAL123"
    assert a.origin_country == "United States"
    assert a.velocity == 268.79
    assert a.baro_altitude == 10203.18


def test_aeroplane_initialization_with_invalid_velocity() -> None:
    with pytest.raises(ValueError, match="Скорость не может быть отрицательной"):
        Aeroplane("TEST", "Russia", -5.0, 1000.0)


def test_aeroplane_initialization_with_invalid_altitude() -> None:
    with pytest.raises(ValueError, match="Высота не может быть отрицательной"):
        Aeroplane("TEST", "Russia", 100.0, -10.0)


def test_aeroplane_initialization_with_empty_callsign() -> None:
    with pytest.raises(ValueError, match="Позывной не может быть пустым"):
        Aeroplane("", "Russia", 100.0, 1000.0)


def test_aeroplane_initialization_with_empty_country() -> None:
    with pytest.raises(ValueError, match="Страна регистрации не может быть пустой"):
        Aeroplane("TEST", "", 100.0, 1000.0)


def test_aeroplane_comparison_by_velocity_less() -> None:
    a = Aeroplane("A", "C", 100.0, 1000.0)
    b = Aeroplane("B", "C", 200.0, 1000.0)
    assert a < b
    assert b > a
    assert a <= b
    assert b >= a
    assert a != b


def test_aeroplane_compare_by_altitude() -> None:
    a = Aeroplane("A", "C", 100.0, 1000.0)
    b = Aeroplane("B", "C", 200.0, 2000.0)
    assert a.compare_by_altitude(b) == -1
    assert b.compare_by_altitude(a) == 1
    assert a.compare_by_altitude(a) == 0


def test_aeroplane_equality() -> None:
    a1 = Aeroplane("A", "C", 100.0, 1000.0)
    a2 = Aeroplane("A", "C", 100.0, 1000.0)
    assert a1 == a2


def test_cast_to_object_list() -> None:
    data = [
        {"callsign": "UAL123", "origin_country": "United States", "velocity": 268.79, "baro_altitude": 10203.18},
        {"callsign": "", "origin_country": "Russia", "velocity": 100.0, "baro_altitude": 500.0},
        {"callsign": "AFL456", "origin_country": "Russia", "velocity": 250.0, "baro_altitude": 8000.0},
    ]
    aeroplanes = Aeroplane.cast_to_object_list(data)
    assert len(aeroplanes) == 2
    assert aeroplanes[0].callsign == "UAL123"


def test_cast_to_object_list_with_invalid_velocity() -> None:
    data = [
        {"callsign": "TEST", "origin_country": "Russia", "velocity": "abc", "baro_altitude": 1000.0},
    ]
    aeroplanes = Aeroplane.cast_to_object_list(data)
    assert len(aeroplanes) == 0
