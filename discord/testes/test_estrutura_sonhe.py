"""Estrutura do servidor Discord do SONHE: só acrescenta, reaproveita o que está lá e liga os cargos de equipe por id.

Este teste usa o motor de estrutura do repositório ANUBIS (nucleo/estrutura.py), que precisa estar na pasta ao lado (`../ANUBIS`).
Sem ele, o teste é pulado: o SONHE não depende do ANUBIS para rodar, só usou o motor para montar o servidor.
"""
import json
import sys
from pathlib import Path

import pytest

ANUBIS = Path(__file__).resolve().parents[3] / "ANUBIS"
if not (ANUBIS / "nucleo" / "estrutura.py").exists():
    pytest.skip("repositório ANUBIS não está ao lado de SONHEMINE", allow_module_level=True)
sys.path.insert(0, str(ANUBIS))
sys.path.insert(0, str(ANUBIS / "tests"))

from nucleo import estrutura, rede  # noqa: E402
from nucleo.banco import Banco  # noqa: E402
from fabrica import GuildFalso, com_banco  # noqa: E402

CAMINHO = Path(__file__).resolve().parent.parent / "estrutura" / "blueprint.json"
BP = json.loads(CAMINHO.read_text(encoding="utf-8"))

# retrato do SONHE real em 2026-12-02 (só o que importa para o blueprint)
CATEGORIAS = ["𝗗 𝗘 𝗦 𝗣 𝗘 𝗥 𝗧 𝗔 𝗥", "𝗣 𝗔 𝗦 𝗦 𝗔 𝗚 𝗘 𝗠", "𝗘 𝗫  𝗣 𝗘 𝗗 𝗜 𝗖 𝗔 𝗢", "𝗔 𝗥 𝗤 𝗨 𝗜 𝗩 𝗢 𝗦", "𝗦 𝗜 𝗟 𝗘 𝗡 𝗖 𝗜 𝗢", "𝗔 𝗡 𝗨 𝗕 𝗜 𝗦"]
ROLES = {1534589369711726794: "👑 ANÚBIS", 1534589402917900318: "🛡️ Direção", 1534589426737479901: "⚙️ Guarda", 1534589657273077800: "🔇 Silenciado"}


def sonhe_de_mentira():
    g = GuildFalso()
    cats = {n: g._novo_canal(n, "categoria") for n in CATEGORIAS}
    g._novo_canal("📼˳⌡novidades", "texto", cats[CATEGORIAS[0]].id)
    g._novo_canal("💬˳⌡sala-de-estar", "texto", cats[CATEGORIAS[1]].id)
    g._novo_canal("🔊˳⌡Sala de Estar", "voz", cats[CATEGORIAS[4]].id)
    g._novo_canal("🔊˳⌡sala-reservada", "voz", cats[CATEGORIAS[4]].id)
    g._novo_canal("🔇˳⌡silêncio", "voz", cats[CATEGORIAS[4]].id)
    g._novo_canal("📮˳⌡sugestões", "forum", cats[CATEGORIAS[3]].id)
    g.divisor = g._role("───────────── ANÚBIS ───────────────")  # mesmo nome normalizado do cargo de equipe: o id evita a confusão
    g.roles.append(g.divisor)
    for i, nome in ROLES.items():
        r = g._role(nome)
        r.id = i
        g.roles.append(r)
    return g


def test_blueprint_do_sonhe_e_valido_e_tem_o_canal_da_rede():
    assert estrutura.validar_blueprint(BP) == []
    canais = [c for cat in BP["categorias"] for c in cat["canais"]]
    assert [c["nome"] for c in canais].count(rede.NOME_CANAL_REDE) == 1
    assert all(isinstance(c["id"], int) for c in BP["cargos"])
    assert not any(estrutura.permissoes_de(c["perms"]).administrator for c in BP["cargos"])


def test_o_plano_reaproveita_o_que_existe_e_so_cria_o_novo():
    g = sonhe_de_mentira()
    plano = {(a.tipo, a.chave): a for a in estrutura.planejar(estrutura.instantaneo_de(g), BP)}
    assert all(plano[("cargo", k)].estado == "reaproveitar" for k in ("dono", "guardiao", "moderador", "silenciado"))
    assert plano[("cargo", "dono")].alvo_id == 1534589369711726794 != g.divisor.id
    assert plano[("categoria", "despertar")].estado == "reaproveitar" and plano[("categoria", "silencio")].estado == "reaproveitar"
    assert plano[("categoria", "suburbio")].estado == "criar"
    novos = {k[1] for k, a in plano.items() if k[0] == "canal" and a.estado == "criar"}
    assert novos == {"servidores", "apresentacoes", "diario", "trilha", "outros_jogos", "statz", "enquetes", "eventos", "papo_madotsuki", "voz_jogos", "voz_radio"}


def test_aplicar_no_sonhe_de_mentira_acrescenta_sem_tocar_em_nada_existente():
    async def corpo(b: Banco):
        g = sonhe_de_mentira()
        antes = list(g.channels)
        roles_antes = list(g.roles)
        rel = await estrutura.aplicar(g, BP, b, simular=False, pausa=0, variaveis={"rede": rede.texto_rede()})
        assert not rel.avisos, rel.avisos
        assert all(c in g.channels for c in antes) and all(r in g.roles for r in roles_antes) and len(g.roles) == len(roles_antes), "nenhum cargo criado"
        for c in antes:
            c.edit.assert_not_awaited()
            c.move.assert_not_awaited()
            c.send.assert_not_awaited()
        g.edit_role_positions.assert_not_awaited()  # hierarquia dos 27 cargos intacta
        nomes = {c.name for c in g.channels} - {c.name for c in antes}
        assert "♊☏-servidores-☏♊" in nomes and "🌙˳⌡papo-com-a-madotsuki" in nomes and "𝗦 𝗨 𝗕 𝗨 𝗥 𝗕 𝗜 𝗢" in nomes and len(nomes) == 12
        # segunda rodada: nada novo e nenhuma mensagem repetida
        envios = sum(c.send.await_count for c in g.channels)
        rel2 = await estrutura.aplicar(g, BP, b, simular=False, pausa=0, variaveis={"rede": rede.texto_rede()})
        assert not rel2.criados and sum(c.send.await_count for c in g.channels) == envios

    com_banco(corpo)


def test_as_mensagens_do_sonhe_so_prometem_o_que_o_bot_faz():
    """Confere os números do guia de Statz contra o config.py real do bot, se ele estiver ao lado."""
    cfg = Path(__file__).resolve().parents[3] / "bot" / "config.py"
    texto = next(c["mensagem"]["texto"] for cat in BP["categorias"] for c in cat["canais"] if c["chave"] == "statz")
    if not cfg.exists():
        return
    fonte = cfg.read_text(encoding="utf-8")
    assert "DAILY_STATZ = (50, 150)" in fonte and "50 a 150" in texto
    assert "STATZ_POR_MENSAGEM = (1, 5)" in fonte and "1 a 5" in texto
    assert "COOLDOWN_MENSAGEM_ECONOMIA = 60" in fonte
    assert "CUSTO_CASAMENTO = 10_000" in fonte and "10.000" in texto
    for xp in ("(0, ROLE_RECEM", "(50, ROLE_EXPLORADOR", "(200, ROLE_INVEST", "(800, ROLE_GUARDIAO", "(3000, ROLE_VETERANO", "(10000, ROLE_LENDA"):
        assert xp in fonte
    for marco in ("(0)", "(50)", "(200)", "(800)", "(3.000)", "(10.000)"):
        assert marco in texto
