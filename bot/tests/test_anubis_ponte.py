"""Heartbeat para a Solaris: assinatura idêntica à do repositório ANUBIS, corpo mínimo e desligado sem variáveis."""
import json

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cogs import anubis_ponte as ap

# calculado com nucleo/ponte.py:assinar do repositório ANUBIS (mesmo protocolo)
VETOR = "8f07ff5e11476641e203e0e9f4153735259221470b3ff14d5347194bc35b2a41"


def test_assinatura_igual_a_da_solaris():
    corpo = b'{"ping_ms":40,"uptime_s":10,"versao":"1.0"}'
    assert ap.assinar("segredo-de-teste", "sonhe", 1700000000, "abcdef0123456789abcdef01", corpo) == VETOR


def test_pedido_so_leva_versao_latencia_e_uptime():
    corpo, cab = ap.montar_pedido("s", "sonhe", "madotsuki", 42, 99, 1700000000.5)
    assert json.loads(corpo) == {"ping_ms": 42, "uptime_s": 99, "versao": "madotsuki"}
    assert cab["X-Anubis-Projeto"] == "sonhe" and cab["X-Anubis-Ts"] == "1700000000" and len(cab["X-Anubis-Nonce"]) == 24
    assert cab["X-Anubis-Assinatura"] == ap.assinar("s", "sonhe", 1700000000, cab["X-Anubis-Nonce"], corpo)


def test_valores_absurdos_sao_limitados():
    corpo, _ = ap.montar_pedido("s", "sonhe", "v" * 500, 10**9, -5, 1.0)
    d = json.loads(corpo)
    assert len(d["versao"]) == 80 and d["ping_ms"] == 10**6 and d["uptime_s"] == 0


def test_desligada_sem_variaveis(monkeypatch):
    monkeypatch.delenv("ANUBIS_URL", raising=False); monkeypatch.delenv("ANUBIS_SEGREDO", raising=False)
    assert ap.AnubisPonte(bot=object()).ligado is False
    monkeypatch.setenv("ANUBIS_URL", "https://x"); monkeypatch.setenv("ANUBIS_SEGREDO", "s")
    assert ap.AnubisPonte(bot=object()).ligado is True
