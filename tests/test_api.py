from unittest.mock import MagicMock, patch

import pytest

from src.api import AeroplanesApi


@patch("src.api.requests.get")
def test_get_country_coordinates(mock_get: MagicMock) -> None:
    mock_response = MagicMock()
    mock_response.json.return_value = [{"boundingbox": ["35.0", "42.0", "25.0", "44.0"]}]
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    api = AeroplanesApi()
    coords = api.get_country_coordinates("Spain")
    assert coords["south"] == 35.0
    assert coords["north"] == 42.0
    assert coords["west"] == 25.0
    assert coords["east"] == 44.0


@patch("src.api.requests.get")
def test_get_country_coordinates_empty(mock_get: MagicMock) -> None:
    mock_response = MagicMock()
    mock_response.json.return_value = []
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    api = AeroplanesApi()
    with pytest.raises(ValueError, match="Страна 'Noname' не найдена"):
        api.get_country_coordinates("Noname")


@patch("src.api.requests.get")
def test_get_aeroplanes(mock_get: MagicMock) -> None:
    mock_response1 = MagicMock()
    mock_response1.json.return_value = [{"boundingbox": ["35.0", "42.0", "25.0", "44.0"]}]
    mock_response1.raise_for_status.return_value = None

    mock_response2 = MagicMock()
    mock_response2.json.return_value = {
        "states": [
            [
                "abc123",
                "UAL123",
                "United States",
                123456,
                123456,
                40.0,
                -3.5,
                10000.0,
                False,
                250.0,
                0,
                0,
                None,
                10000.0,
                None,
                False,
                0,
            ]
        ]
    }
    mock_response2.raise_for_status.return_value = None

    mock_get.side_effect = [mock_response1, mock_response2]

    api = AeroplanesApi()
    result = api.get_aeroplanes("Spain")
    assert len(result) == 1
    assert result[0]["callsign"] == "UAL123"
