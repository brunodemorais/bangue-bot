"""Testes de agendamento (jobs.py schedule_user_job / cancel_user_job).

O job_queue do PTB é mockado; afirmamos as chamadas (get_jobs_by_name, run_daily,
schedule_removal) sem rodar um scheduler real.
"""
from datetime import time
from unittest.mock import MagicMock

from config import ALERT_TIME
from jobs import schedule_user_job, cancel_user_job, daily_rain_check


def test_schedule_uses_default_when_no_alert_time():
    job_queue = MagicMock()
    job_queue.get_jobs_by_name.return_value = []

    schedule_user_job(job_queue, "1", "America/Sao_Paulo")

    job_queue.run_daily.assert_called_once()
    scheduled_time = job_queue.run_daily.call_args.kwargs["time"]
    # cai no ALERT_TIME global (só compara hora/minuto; o tz é anexado)
    assert (scheduled_time.hour, scheduled_time.minute) == (ALERT_TIME.hour, ALERT_TIME.minute)


def test_schedule_uses_given_alert_time():
    job_queue = MagicMock()
    job_queue.get_jobs_by_name.return_value = []

    schedule_user_job(job_queue, "1", "America/Sao_Paulo", alert_time=time(9, 30))

    scheduled_time = job_queue.run_daily.call_args.kwargs["time"]
    assert (scheduled_time.hour, scheduled_time.minute) == (9, 30)


def test_schedule_names_job_by_chat_id():
    job_queue = MagicMock()
    job_queue.get_jobs_by_name.return_value = []

    schedule_user_job(job_queue, 42, "America/Sao_Paulo")

    assert job_queue.run_daily.call_args.kwargs["name"] == "42"
    assert job_queue.run_daily.call_args.kwargs["data"] == {"chat_id": 42}


def test_schedule_cancels_existing_job_first():
    job_queue = MagicMock()
    existing = MagicMock()
    job_queue.get_jobs_by_name.return_value = [existing]

    schedule_user_job(job_queue, "1", "America/Sao_Paulo")

    # cancela o antigo antes de reagendar
    existing.schedule_removal.assert_called_once()
    job_queue.run_daily.assert_called_once()


def test_cancel_removes_jobs_and_returns_true():
    job_queue = MagicMock()
    job = MagicMock()
    job_queue.get_jobs_by_name.return_value = [job]

    assert cancel_user_job(job_queue, "1") is True
    job.schedule_removal.assert_called_once()


def test_cancel_returns_false_when_no_jobs():
    job_queue = MagicMock()
    job_queue.get_jobs_by_name.return_value = []

    assert cancel_user_job(job_queue, "1") is False
