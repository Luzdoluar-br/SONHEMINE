"""Leitura do diário: quando ler, quem fica de fora e o sinal de sofrimento. Sem rede e sem Discord."""
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cogs import diario  # noqa: E402

AGORA = datetime(2026, 12, 3, 15, 0, tzinfo=timezone.utc)
INICIO = AGORA - timedelta(days=1)


def pronto(**kw):
    base = dict(agora=AGORA, ultima_atividade=AGORA - timedelta(minutes=21), criado_em=AGORA - timedelta(hours=1), inicio=INICIO,
                ja_lido=False, dono_e_bot=False, titulo="Metasonho [real]", tags=[])
    base.update(kw)
    return diario.deve_ler(**base)


def test_le_depois_de_20_minutos_parado():
    assert pronto()
    assert not pronto(ultima_atividade=AGORA - timedelta(minutes=19))


def test_so_uma_vez():
    assert not pronto(ja_lido=True)


def test_posts_antigos_e_do_bot_ficam_de_fora():
    assert not pronto(criado_em=INICIO - timedelta(hours=1))
    assert not pronto(dono_e_bot=True)


def test_pedido_de_exclusao_no_titulo_ou_na_tag():
    assert not pronto(titulo="Cume [sem leitura]")
    assert not pronto(tags=["Sem leitura"])
    assert pronto(titulo="Cume [aviso]")


def test_deteccao_de_risco():
    assert diario.tem_risco("Acordei pensando que quero morrer")
    assert diario.tem_risco("sonhei que ia me matar")
    assert not diario.tem_risco("No sonho o cozinheiro comia vivo e eu fugi")
    assert not diario.tem_risco("")


def test_transcricao_marca_o_autor_e_corta_no_limite():
    t = diario.montar_transcricao("Volta", [("Ana", True, "Sonhei com minha avó."), ("Beto", False, "Que bonito.")])
    assert "[AUTOR DO SONHO] Sonhei com minha avó." in t and "[comentário de Beto] Que bonito." in t
    grande = diario.montar_transcricao("X", [("Ana", True, "a" * 20000)], limite=1000)
    assert len(grande) < 1200 and "cortado por tamanho" in grande


def test_persona_nao_despreza_sonhos():
    import persona
    p = persona.montar_prompt("padrao")
    assert "nunca trata sonho como" in p and "REGRA DE OURO DO TOM" in p
