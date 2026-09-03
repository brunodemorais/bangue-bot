"""Testes da lógica de previsão (weather.py check_rain).

Nenhuma chamada de rede real: requests.get é mockado. A data "hoje" é congelada
com freezegun pra o filtro por dia ser determinístico independente do relógio.
"""
from unittest.mock import MagicMock, patch

from freezegun import freeze_time

import weather


def _hourly_payload(times, probs):
    """Monta uma resposta da API Open-Meteo no formato que check_rain espera."""
    return {"hourly": {"time": times, "precipitation_probability": probs}}


def _mock_get(payload):
    """Retorna um mock de requests.get cujo .json() devolve payload."""
    response = MagicMock()
    response.json.return_value = payload
    return MagicMock(return_value=response)


# meio-dia UTC = 09:00 em America/Sao_Paulo (UTC-3), então a data local é
# inequivocamente 2026-09-03 (evita o desvio de fuso na virada do dia).
@freeze_time("2026-09-03 12:00:00")
def test_returns_only_target_day_tomorrow():
    # hoje = 2026-09-03; amanhã = 2026-09-04
    payload = _hourly_payload(
        times=["2026-09-03T10:00", "2026-09-04T08:00", "2026-09-04T09:00"],
        probs=[80, 40, 0],
    )
    with patch.object(weather, "requests") as req:
        req.get.return_value.json.return_value = payload
        result = weather.check_rain(-30.0, -51.0, "America/Sao_Paulo", day_offset=1)
    # só a hora de amanhã com prob > 0
    assert result == [("2026-09-04T08:00", 40)]


@freeze_time("2026-09-03 12:00:00")
def test_returns_only_target_day_today():
    payload = _hourly_payload(
        times=["2026-09-03T10:00", "2026-09-03T11:00", "2026-09-04T08:00"],
        probs=[80, 0, 90],
    )
    with patch.object(weather, "requests") as req:
        req.get.return_value.json.return_value = payload
        result = weather.check_rain(-30.0, -51.0, "America/Sao_Paulo", day_offset=0)
    # só a hora de hoje com prob > 0 (11:00 tem 0% e é filtrada)
    assert result == [("2026-09-03T10:00", 80)]


@freeze_time("2026-09-03 12:00:00")
def test_filters_out_zero_probability():
    payload = _hourly_payload(
        times=["2026-09-04T08:00", "2026-09-04T09:00"],
        probs=[0, 0],
    )
    with patch.object(weather, "requests") as req:
        req.get.return_value.json.return_value = payload
        result = weather.check_rain(-30.0, -51.0, "America/Sao_Paulo", day_offset=1)
    assert result == []


@freeze_time("2026-09-03 12:00:00")
def test_no_rain_returns_empty_list():
    # nenhuma hora do dia alvo
    payload = _hourly_payload(
        times=["2026-09-03T10:00"],
        probs=[50],
    )
    with patch.object(weather, "requests") as req:
        req.get.return_value.json.return_value = payload
        result = weather.check_rain(-30.0, -51.0, "America/Sao_Paulo", day_offset=1)
    assert result == []


def test_malformed_response_no_hourly():
    # resposta sem 'hourly' não deve estourar (o código usa .get)
    with patch.object(weather, "requests") as req:
        req.get.return_value.json.return_value = {}
        result = weather.check_rain(-30.0, -51.0, "America/Sao_Paulo", day_offset=1)
    assert result == []


def test_malformed_response_missing_keys():
    # hourly presente mas sem time/probability
    with patch.object(weather, "requests") as req:
        req.get.return_value.json.return_value = {"hourly": {}}
        result = weather.check_rain(-30.0, -51.0, "America/Sao_Paulo", day_offset=1)
    assert result == []


def test_request_url_contains_params():
    # confirma que a URL carrega lat/lon/timezone/forecast_days
    with patch.object(weather, "requests") as req:
        req.get.return_value.json.return_value = {"hourly": {}}
        weather.check_rain(-30.0, -51.0, "America/Sao_Paulo", day_offset=1)
    called_url = req.get.call_args[0][0]
    assert "latitude=-30.0" in called_url
    assert "longitude=-51.0" in called_url
    assert "timezone=America/Sao_Paulo" in called_url
    assert "forecast_days=2" in called_url
    assert "precipitation_probability" in called_url
