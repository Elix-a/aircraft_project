from unittest.mock import MagicMock, patch

import pytest

from src.airplane import Aeroplane
from src.main import (
    filter_aeroplanes_by_country,
    get_aeroplanes_by_altitude_range,
    get_top_aeroplanes,
    print_aeroplanes,
    sort_aeroplanes_by_altitude,
    user_interaction,
)


@pytest.fixture
def sample_aeroplanes() -> list:
    return [
        Aeroplane("A1", "Russia", 250.0, 10000.0),
        Aeroplane("A2", "USA", 300.0, 5000.0),
        Aeroplane("A3", "Russia", 200.0, 8000.0),
        Aeroplane("A4", "Canada", 280.0, 12000.0),
    ]


def test_sort_aeroplanes_by_altitude(sample_aeroplanes: list) -> None:
    sorted_aeroplanes = sort_aeroplanes_by_altitude(sample_aeroplanes)
    assert sorted_aeroplanes[0].callsign == "A4"
    assert sorted_aeroplanes[-1].callsign == "A2"


def test_get_top_aeroplanes(sample_aeroplanes: list) -> None:
    top = get_top_aeroplanes(sample_aeroplanes, 2)
    assert len(top) == 2
    assert top[0].baro_altitude == 12000.0
    assert top[1].baro_altitude == 10000.0


def test_filter_aeroplanes_by_country(sample_aeroplanes: list) -> None:
    filtered = filter_aeroplanes_by_country(sample_aeroplanes, ["Russia"])
    assert len(filtered) == 2
    assert all(a.origin_country == "Russia" for a in filtered)


def test_filter_aeroplanes_by_country_case_insensitive(sample_aeroplanes: list) -> None:
    filtered = filter_aeroplanes_by_country(sample_aeroplanes, ["russia"])
    assert len(filtered) == 2


def test_get_aeroplanes_by_altitude_range(sample_aeroplanes: list) -> None:
    ranged = get_aeroplanes_by_altitude_range(sample_aeroplanes, "6000-11000")
    assert len(ranged) == 2
    assert {a.callsign for a in ranged} == {"A1", "A3"}


def test_get_aeroplanes_by_altitude_range_invalid(sample_aeroplanes: list) -> None:
    with pytest.raises(ValueError, match="Некорректный формат диапазона высот"):
        get_aeroplanes_by_altitude_range(sample_aeroplanes, "invalid")


def test_print_aeroplanes(capsys: pytest.CaptureFixture) -> None:
    aero = [Aeroplane("TEST", "Russia", 100.0, 1000.0)]
    print_aeroplanes(aero)
    captured = capsys.readouterr()
    assert "TEST" in captured.out
    assert "Russia" in captured.out


def test_print_aeroplanes_empty(capsys: pytest.CaptureFixture) -> None:
    print_aeroplanes([])
    captured = capsys.readouterr()
    assert "Нет самолётов" in captured.out


@patch("src.main.JsonFileManager")
@patch("src.main.AeroplanesApi")
def test_user_interaction_quit(mock_api_class: MagicMock, mock_file_manager_class: MagicMock) -> None:
    inputs = iter(["quit"])
    with patch("builtins.input", lambda *args: next(inputs)):
        user_interaction()
    mock_api_class.return_value.get_aeroplanes.assert_not_called()


@patch("src.main.print_aeroplanes")
@patch("src.main.Aeroplane.cast_to_object_list")
@patch("src.main.JsonFileManager")
@patch("src.main.AeroplanesApi")
def test_user_interaction_success(
    mock_api_class: MagicMock,
    mock_file_manager_class: MagicMock,
    mock_cast: MagicMock,
    mock_print: MagicMock,
) -> None:
    fake_api = MagicMock()
    fake_json_saver = MagicMock()
    mock_api_class.return_value = fake_api
    mock_file_manager_class.return_value = fake_json_saver

    raw_data = [
        {"callsign": "A1", "origin_country": "Russia", "velocity": 250.0, "baro_altitude": 10000.0},
        {"callsign": "A2", "origin_country": "USA", "velocity": 300.0, "baro_altitude": 5000.0},
    ]
    fake_api.get_aeroplanes.return_value = raw_data

    fake_aeroplanes = [
        Aeroplane("A1", "Russia", 250.0, 10000.0),
        Aeroplane("A2", "USA", 300.0, 5000.0),
    ]
    mock_cast.return_value = fake_aeroplanes

    inputs = iter(["Spain", "2", "", "quit"])
    with patch("builtins.input", lambda *args: next(inputs)):
        user_interaction()

    fake_api.get_aeroplanes.assert_called_once_with("Spain")
    assert fake_json_saver.add_aeroplane.call_count == 2
    assert mock_print.called


@patch("src.main.print_aeroplanes")
@patch("src.main.Aeroplane.cast_to_object_list")
@patch("src.main.JsonFileManager")
@patch("src.main.AeroplanesApi")
def test_user_interaction_error_on_add(
    mock_api_class: MagicMock,
    mock_file_manager_class: MagicMock,
    mock_cast: MagicMock,
    mock_print: MagicMock,
) -> None:
    fake_api = MagicMock()
    fake_json_saver = MagicMock()
    mock_api_class.return_value = fake_api
    mock_file_manager_class.return_value = fake_json_saver

    raw_data = [
        {"callsign": "A1", "origin_country": "Russia", "velocity": 250.0, "baro_altitude": 10000.0},
    ]
    fake_api.get_aeroplanes.return_value = raw_data

    fake_aeroplanes = [Aeroplane("A1", "Russia", 250.0, 10000.0)]
    mock_cast.return_value = fake_aeroplanes

    # Настраиваем, что при добавлении будет ValueError
    fake_json_saver.add_aeroplane.side_effect = ValueError("Дубликат")

    inputs = iter(["Spain", "1", "", "quit"])
    with patch("builtins.input", lambda *args: next(inputs)):
        user_interaction()

    fake_json_saver.add_aeroplane.assert_called_once()
