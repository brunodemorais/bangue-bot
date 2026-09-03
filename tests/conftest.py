"""Fixtures compartilhados pelos testes do Banguela.

Objetivos de segurança dos testes:
- nenhuma chamada de rede real (requests.get sempre mockado nos testes que precisam);
- nunca tocar no profiles.json real: PROFILES_FILE aponta pra um arquivo temporário;
- data determinística nos testes de forecast (via freezegun no próprio teste).
"""
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

import config
import storage


@pytest.fixture
def profiles_file(tmp_path, monkeypatch):
    """Redireciona a persistência de perfis pra um arquivo temporário.

    storage.py lê config.PROFILES_FILE por referência de módulo, então basta
    reapontar o atributo em ambos os módulos que o importaram.
    """
    path = tmp_path / "profiles.json"
    monkeypatch.setattr(config, "PROFILES_FILE", str(path))
    monkeypatch.setattr(storage, "PROFILES_FILE", str(path))
    return path


@pytest.fixture
def fake_context():
    """Um context estilo python-telegram-bot com bot.send_message e job_queue mockados.

    - context.bot.send_message: AsyncMock, pra afirmar a resposta enviada ao usuário.
    - context.application.job_queue: MagicMock, pra afirmar (re)agendamentos sem PTB real.
    """
    bot = SimpleNamespace(send_message=AsyncMock())
    job_queue = MagicMock()
    application = SimpleNamespace(job_queue=job_queue)
    return SimpleNamespace(bot=bot, application=application)


@pytest.fixture
def make_update():
    """Fábrica de updates falsos com um effective_chat.id dado."""
    def _make(chat_id):
        chat = SimpleNamespace(id=chat_id)
        return SimpleNamespace(effective_chat=chat)
    return _make
