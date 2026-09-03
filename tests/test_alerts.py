"""Testes de resolve_and_save_alert_time (alerts.py).

Usa fake_context (bot.send_message / job_queue mockados), make_update e
profiles_file (persistência temporária). schedule_user_job é mockado pra afirmar
o (re)agendamento sem depender do PTB real.
"""
from unittest.mock import patch

import texts
from storage import save_profiles, load_profiles
from alerts import resolve_and_save_alert_time


def _profile_with_location(paused=False):
    profile = {
        "chat_id": 1,
        "location": {
            "city": "Porto Alegre",
            "lat": -30.03,
            "lon": -51.23,
            "timezone": "America/Sao_Paulo",
        },
    }
    if paused:
        profile["alerts_paused"] = True
    return {"1": profile}


async def test_invalid_time_replies_usage_and_does_not_save(profiles_file, fake_context, make_update):
    save_profiles(_profile_with_location())
    update = make_update(1)

    with patch("alerts.schedule_user_job") as sched:
        await resolve_and_save_alert_time(update, fake_context, "99:99")

    fake_context.bot.send_message.assert_awaited_once()
    assert fake_context.bot.send_message.await_args.kwargs["text"] == texts.SETALERTTIME_USAGE
    sched.assert_not_called()
    # nada de alert_time salvo
    assert "alert_time" not in load_profiles()["1"]


async def test_no_location_nudges_to_setlocation(profiles_file, fake_context, make_update):
    save_profiles({"1": {"chat_id": 1}})  # sem location
    update = make_update(1)

    with patch("alerts.schedule_user_job") as sched:
        await resolve_and_save_alert_time(update, fake_context, "09:00")

    assert fake_context.bot.send_message.await_args.kwargs["text"] == texts.SETALERTTIME_NO_LOCATION
    sched.assert_not_called()
    assert "alert_time" not in load_profiles()["1"]


async def test_happy_path_saves_and_schedules(profiles_file, fake_context, make_update):
    save_profiles(_profile_with_location())
    update = make_update(1)

    with patch("alerts.schedule_user_job") as sched:
        await resolve_and_save_alert_time(update, fake_context, "09:05")

    # persiste o horário normalizado
    assert load_profiles()["1"]["alert_time"] == "09:05"
    # agenda o job
    sched.assert_called_once()
    # resposta de sucesso com a cidade e o horário
    text = fake_context.bot.send_message.await_args.kwargs["text"]
    assert text == texts.SETALERTTIME_SET.format(city="Porto Alegre", alert_time="09:05")


async def test_paused_user_saves_but_does_not_schedule(profiles_file, fake_context, make_update):
    save_profiles(_profile_with_location(paused=True))
    update = make_update(1)

    with patch("alerts.schedule_user_job") as sched:
        await resolve_and_save_alert_time(update, fake_context, "07:30")

    # salva mesmo pausado...
    assert load_profiles()["1"]["alert_time"] == "07:30"
    # ...mas não reagenda (pausado = sem job)
    sched.assert_not_called()


async def test_whitespace_is_stripped(profiles_file, fake_context, make_update):
    save_profiles(_profile_with_location())
    update = make_update(1)

    with patch("alerts.schedule_user_job"):
        await resolve_and_save_alert_time(update, fake_context, "  08:15  ")

    assert load_profiles()["1"]["alert_time"] == "08:15"
