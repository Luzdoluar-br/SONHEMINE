"""/setup: permissão, painel de avisos, publicação sem duplicar e diagnóstico. Sem rede e sem Discord de verdade."""
import asyncio
import importlib
import sys
import types

import discord
import pytest
from discord.ext import commands

import config
import database

# O test_chat_cerebro recarrega "config"; aqui garantimos módulos coerentes entre si.
for _m in ("cogs.setup",):
    sys.modules.pop(_m, None)
setup = importlib.import_module("cogs.setup")


def rodar(coro):
    return asyncio.run(coro)


# ── fakes ────────────────────────────────────────────────────────────────────
class Cargo:
    def __init__(self, id, position=1, name="cargo"):
        self.id, self.position, self.name = id, position, name


class Membro:
    def __init__(self, cargos=(), admin=False):
        self.roles = list(cargos)
        self.guild_permissions = types.SimpleNamespace(administrator=admin)
        self.add_erro = None

    async def add_roles(self, cargo, reason=None):
        if self.add_erro:
            raise self.add_erro
        self.roles.append(cargo)

    async def remove_roles(self, cargo, reason=None):
        if self.add_erro:
            raise self.add_erro
        self.roles.remove(cargo)


def proibido():
    return discord.Forbidden(types.SimpleNamespace(status=403, reason="x"), "sem permissão")


def nao_achou():
    return discord.NotFound(types.SimpleNamespace(status=404, reason="x"), "sumiu")


class Mensagem:
    def __init__(self, id):
        self.id, self.editada_com = id, None

    async def edit(self, **kw):
        self.editada_com = kw


class Canal:
    def __init__(self, id=10):
        self.id, self.enviadas, self.mensagens, self._prox = id, [], {}, 1000 * id

    async def send(self, **kw):
        self._prox += 1
        m = Mensagem(self._prox)
        self.mensagens[m.id] = m
        self.enviadas.append(kw)
        return m

    async def fetch_message(self, id):
        if id not in self.mensagens:
            raise nao_achou()
        return self.mensagens[id]


@pytest.fixture
def estado(monkeypatch):
    dados: dict[str, str] = {}

    async def obter(chave):
        return dados.get(chave)

    async def definir(chave, valor):
        dados[chave] = valor

    monkeypatch.setattr(database, "obter_estado", obter)
    monkeypatch.setattr(database, "definir_estado", definir)
    return dados


# ── permissão ────────────────────────────────────────────────────────────────
def test_eh_direcao():
    assert setup.eh_direcao(Membro(admin=True))
    assert setup.eh_direcao(Membro([Cargo(config.ROLE_DIRECAO_ID)]))
    assert setup.eh_direcao(Membro([Cargo(config.ROLE_ANUBIS_DONO_ID)]))
    assert not setup.eh_direcao(Membro([Cargo(config.ROLE_GUARDA_ID), Cargo(config.ROLE_RECEPCAO_ID)]))
    assert not setup.eh_direcao(Membro())


# ── painel de avisos ─────────────────────────────────────────────────────────
def test_alternar_cargo_liga_e_desliga():
    m, c = Membro(), Cargo(1)
    assert "recebe" in rodar(setup.alternar_cargo(m, c, "📼 Registros")) and c in m.roles
    assert "não recebe mais" in rodar(setup.alternar_cargo(m, c, "📼 Registros")) and c not in m.roles


def test_alternar_cargo_sem_cargo_e_sem_permissao():
    assert "não existe" in rodar(setup.alternar_cargo(Membro(), None, "x"))
    m = Membro()
    m.add_erro = proibido()
    assert "Avise a Direção" in rodar(setup.alternar_cargo(m, Cargo(1), "x"))


def test_painel_de_avisos_e_persistente_e_tem_os_dois_botoes():
    async def teste():
        v = setup.PainelAvisos()
        assert v.is_persistent()
        assert {i.custom_id for i in v.children} == {setup.CUSTOM_ID_AVISO_REGISTROS, setup.CUSTOM_ID_AVISO_PASSAGENS}
    rodar(teste())
    e = setup.embed_painel_avisos()
    assert str(config.CHANNEL_NOVIDADES_ID) in e.description and str(config.CHANNEL_PASSAGEM_ID) in e.description


# ── publicar sem duplicar ────────────────────────────────────────────────────
def test_publicar_primeira_vez_depois_edita_no_lugar(estado):
    canal = Canal()
    itens = [{"embed": "a"}, {"embed": "b"}, {"embed": "c"}]
    modo, ids = rodar(setup.publicar(canal, "setup:x", itens))
    assert modo == "novo" and len(ids) == 3 and len(canal.enviadas) == 3
    assert estado["setup:x"] == f"{canal.id}:{','.join(map(str, ids))}"

    modo2, ids2 = rodar(setup.publicar(canal, "setup:x", [{"embed": "A"}, {"embed": "B"}, {"embed": "C"}]))
    assert modo2 == "editado" and ids2 == ids
    assert len(canal.enviadas) == 3  # nada novo foi enviado
    assert [canal.mensagens[i].editada_com for i in ids] == [{"embed": "A"}, {"embed": "B"}, {"embed": "C"}]


def test_publicar_refaz_se_uma_mensagem_sumiu(estado):
    canal = Canal()
    _, ids = rodar(setup.publicar(canal, "setup:x", [{"embed": 1}, {"embed": 2}]))
    del canal.mensagens[ids[1]]  # alguém apagou uma
    modo, novos = rodar(setup.publicar(canal, "setup:x", [{"embed": 1}, {"embed": 2}]))
    assert modo == "refeito" and len(novos) == 2 and not set(novos) & set(ids)
    assert estado["setup:x"].endswith(",".join(map(str, novos)))
    assert ids[0] in canal.mensagens  # o bot não apagou o que sobrou


def test_publicar_em_outro_canal_posta_de_novo(estado):
    a, b = Canal(10), Canal(20)
    rodar(setup.publicar(a, "setup:x", [{"embed": 1}]))
    modo, _ = rodar(setup.publicar(b, "setup:x", [{"embed": 1}]))
    assert modo == "refeito" and len(b.enviadas) == 1


def test_estado_torto_e_ignorado(estado):
    estado["setup:x"] = "lixo"
    modo, _ = rodar(setup.publicar(Canal(), "setup:x", [{"embed": 1}]))
    assert modo == "novo"


def test_painel_existe(estado):
    canal = Canal()
    guild = types.SimpleNamespace(get_channel=lambda i: canal if i == canal.id else None)
    assert not rodar(setup.painel_existe(guild, "setup:x"))
    _, ids = rodar(setup.publicar(canal, "setup:x", [{"embed": 1}, {"embed": 2}]))
    assert rodar(setup.painel_existe(guild, "setup:x"))
    del canal.mensagens[ids[0]]
    assert not rodar(setup.painel_existe(guild, "setup:x"))


# ── diagnóstico ──────────────────────────────────────────────────────────────
def guild_falso(*, sem_nome=None, sem_canal=None, sem_cargo=None, cargo_alto=None, permissoes=None, bot_pos=50):
    ids_canais = set(setup._constantes("CHANNEL_").values())
    ids_cargos = set(setup._constantes("ROLE_").values())
    if sem_canal:
        ids_canais.discard(config.__dict__[sem_canal])
    if sem_cargo:
        ids_cargos.discard(config.__dict__[sem_cargo])

    def pos(rid):
        return 99 if cargo_alto and rid == config.__dict__[cargo_alto] else 10

    perms = {a: True for a, _, _ in setup.PERMISSOES_BOT}
    perms.update(permissoes or {})
    eu = types.SimpleNamespace(guild_permissions=types.SimpleNamespace(**perms), top_role=Cargo(1, bot_pos, "Madotsuki"))
    return types.SimpleNamespace(
        get_channel=lambda i: object() if i in ids_canais else None,
        get_role=lambda i: Cargo(i, pos(i), f"r{i}") if i in ids_cargos else None,
        me=eu,
        channels=[types.SimpleNamespace(name=f"🌙˳⌡{t}") for t, _ in setup.CANAIS_DA_COMUNIDADE if t != sem_nome],
    )


def bot_falso(resumo="Anthropic"):
    chat = types.SimpleNamespace(_resumo_cerebro=lambda: resumo)
    return types.SimpleNamespace(
        intents=types.SimpleNamespace(members=True, message_content=True),
        get_cog=lambda nome: chat if nome == "Chat" else None,
    )


def diag(monkeypatch, guild, bot=None, data_dir="/data", bridge="segredo-falso"):
    if data_dir:
        monkeypatch.setenv("DATA_DIR", data_dir)
    else:
        monkeypatch.delenv("DATA_DIR", raising=False)
    monkeypatch.setattr(config, "BRIDGE_SECRET", bridge)

    async def painel(g, chave):
        return True

    monkeypatch.setattr(setup, "painel_existe", painel)

    async def ping(chave):
        return None

    monkeypatch.setattr(database, "obter_estado", ping)
    return rodar(setup.coletar_diagnostico(bot or bot_falso(), guild))


def so(itens, status):
    return [t for s, t in itens if s == status]


def test_diagnostico_tudo_certo(monkeypatch):
    itens = diag(monkeypatch, guild_falso())
    assert not so(itens, setup.ERRO) and not so(itens, setup.AVISO), itens
    assert any("Cérebro: Anthropic" in t for t in so(itens, setup.OK))


def test_diagnostico_acha_canal_e_cargo_faltando(monkeypatch):
    itens = diag(monkeypatch, guild_falso(sem_canal="CHANNEL_LOGS_ID", sem_cargo="ROLE_GUARDA_ID"))
    erros = " | ".join(so(itens, setup.ERRO))
    assert "CHANNEL_LOGS_ID" in erros and "ROLE_GUARDA_ID" in erros


def test_diagnostico_confere_canais_da_comunidade_por_nome(monkeypatch):
    itens = diag(monkeypatch, guild_falso(sem_nome="eventos"))
    assert any("eventos" in t for t in so(itens, setup.AVISO))  # só aviso: sem o canal nada quebra
    itens_ok = diag(monkeypatch, guild_falso())
    assert any("achados pelo nome" in t for t in so(itens_ok, setup.OK))


def test_diagnostico_hierarquia_e_permissoes(monkeypatch):
    itens = diag(monkeypatch, guild_falso(cargo_alto="ROLE_EXPLORADOR_ID", permissoes={"manage_roles": False, "manage_messages": False}))
    erros, avisos = " | ".join(so(itens, setup.ERRO)), " | ".join(so(itens, setup.AVISO))
    assert "Cargos acima do cargo do bot" in erros and "Explorador" in erros
    assert "Gerenciar cargos" in erros
    assert "Gerenciar mensagens" in avisos  # só aviso: afeta o comando manual


def test_diagnostico_avisos_de_ambiente(monkeypatch):
    itens = diag(monkeypatch, guild_falso(), bot_falso("nenhum (conversa desligada)"), data_dir="", bridge=None)
    avisos = " | ".join(so(itens, setup.AVISO))
    assert "DATA_DIR" in avisos and "BRIDGE_SECRET" in avisos and "Cérebro: nenhum" in avisos


def test_diagnostico_nunca_mostra_segredo(monkeypatch):
    itens = diag(monkeypatch, guild_falso(), bridge="SEGREDO-NAO-PODE-APARECER")
    assert "SEGREDO-NAO-PODE-APARECER" not in str(itens)
    assert "SEGREDO-NAO-PODE-APARECER" not in str(setup.embed_diagnostico(itens).to_dict())


def test_embed_diagnostico_resume():
    e = setup.embed_diagnostico([(setup.OK, "a"), (setup.ERRO, "b"), (setup.AVISO, "c")])
    assert "1 erro(s), 1 aviso(s)" in e.title and "❌ b" in e.description
    assert "tudo certo" in setup.embed_diagnostico([(setup.OK, "a")]).title


# ── integração com o bot ─────────────────────────────────────────────────────
def test_cog_registra_o_comando_setup_so_para_administradores():
    async def teste():
        bot = commands.Bot(command_prefix="!", intents=discord.Intents.none())
        await bot.load_extension("cogs.setup")
        cmd = bot.tree.get_command("setup")
        assert cmd is not None
        assert cmd.default_permissions.administrator is True
        assert cmd.guild_only is True
    rodar(teste())


def test_diretrizes_tem_sete_mensagens():
    from cogs.regras import Regras
    msgs = Regras(commands.Bot(command_prefix="!", intents=discord.Intents.none())).mensagens_diretrizes()
    assert len(msgs) == 7  # 4 documentos + 3 divisores
