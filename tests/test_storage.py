"""Testes de persistência de perfis (storage.py).

Todos usam a fixture profiles_file, que aponta PROFILES_FILE pra um arquivo
temporário; o profiles.json real nunca é tocado.
"""
import json

from storage import load_profiles, save_profiles


def test_load_missing_file_returns_empty(profiles_file):
    # arquivo ainda não existe
    assert not profiles_file.exists()
    assert load_profiles() == {}


def test_load_empty_file_returns_empty(profiles_file):
    profiles_file.write_text("", encoding="utf-8")
    assert load_profiles() == {}


def test_load_invalid_json_returns_empty(profiles_file):
    profiles_file.write_text("{ not valid json ", encoding="utf-8")
    assert load_profiles() == {}


def test_save_then_load_round_trip(profiles_file):
    profiles = {
        "123": {
            "chat_id": 123,
            "location": {
                "city": "Porto Alegre",
                "lat": -30.03,
                "lon": -51.23,
                "timezone": "America/Sao_Paulo",
            },
            "alert_time": "09:00",
        }
    }
    save_profiles(profiles)
    assert load_profiles() == profiles


def test_save_writes_readable_json(profiles_file):
    save_profiles({"1": {"chat_id": 1}})
    # o arquivo é JSON válido e legível de fora do storage
    data = json.loads(profiles_file.read_text(encoding="utf-8"))
    assert data == {"1": {"chat_id": 1}}


def test_save_overwrites_previous(profiles_file):
    save_profiles({"1": {"chat_id": 1}})
    save_profiles({"2": {"chat_id": 2}})
    assert load_profiles() == {"2": {"chat_id": 2}}
