"""Testes de parsing/formatação de horário de alerta (config.py)."""
from datetime import time

import pytest

from config import parse_alert_time, format_alert_time


class TestParseAlertTime:
    def test_valid_time(self):
        assert parse_alert_time("18:00") == time(18, 0)

    def test_valid_time_with_leading_zero(self):
        assert parse_alert_time("09:05") == time(9, 5)

    def test_midnight(self):
        assert parse_alert_time("00:00") == time(0, 0)

    def test_last_minute_of_day(self):
        assert parse_alert_time("23:59") == time(23, 59)

    @pytest.mark.parametrize(
        "value",
        [
            "25:00",   # hora inexistente
            "12:60",   # minuto inexistente
            "9h",      # formato errado
            "abc",     # lixo
            "",        # vazio
            "18:00:00",  # segundos sobrando
            None,      # tipo errado
            123,       # tipo errado
        ],
    )
    def test_invalid_returns_none(self, value):
        assert parse_alert_time(value) is None

    def test_single_digit_hour_accepted(self):
        # decisão de produto: aceitamos hora de 1 dígito ("9:00" = 09:00),
        # porque a intenção do usuário é clara. %H aceita 1 ou 2 dígitos.
        assert parse_alert_time("9:00") == time(9, 0)


class TestFormatAlertTime:
    def test_format_pads_zero(self):
        assert format_alert_time(time(9, 5)) == "09:05"

    def test_format_evening(self):
        assert format_alert_time(time(18, 0)) == "18:00"

    def test_round_trip(self):
        # parse -> format devolve a string normalizada (com zero-padding)
        assert format_alert_time(parse_alert_time("9:00")) == "09:00"
