"""A conversa da Madotsuki: Anthropic primeiro, cadeia de provedores como reserva. Sem rede e sem chave de verdade."""
import asyncio
import os
import sys
import types
from pathlib import Path

import anthropic
import discord
import pytest
from discord.ext import commands

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

CHAVES = ("BOT_TOKEN", "CEREBRO_API_KEY", "ANTHROPIC_API_KEY", "CEREBRO_MODELO", "CEREBRO_PROVEDOR", "CEREBRO_FALLBACKS",
          "GOOGLE_API_KEY", "NVIDIA_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY", "VERCEL_AI_GATEWAY_KEY")


def carregar(env: dict):
    """Importa config e o cog com o ambiente dado (valores falsos)."""
    for k in list(os.environ):
        if k.strip() in CHAVES:
            del os.environ[k]
    os.environ.update(env)
    for m in ("config", "cogs", "cogs.chat"):  # "cogs" também: o pacote guarda o submódulo antigo (com a config antiga)
        sys.modules.pop(m, None)
    import importlib
    config = importlib.import_module("config")
    chat = importlib.import_module("cogs.chat")
    return config, chat


def novo_cog(env: dict):
    config, chat = carregar(env)
    bot = commands.Bot(command_prefix="!", intents=discord.Intents.none())
    return config, chat.Chat(bot)


def rodar(cog, texto="oi"):
    return asyncio.run(cog._gerar_resposta((1, 1), texto))


class Roteador:
    def __init__(self, texto="oi da cadeia", falha=False):
        self.cadeia = [types.SimpleNamespace(provedor="google", modelo="m")]
        self.chave_morta = set()
        self.texto, self.falha, self.chamadas = texto, falha, []

    async def completar(self, msgs, **kw):
        self.chamadas.append(msgs)
        return None if self.falha else types.SimpleNamespace(texto=self.texto, provedor="google")


def com_anthropic(cog, resultado):
    class Msgs:
        async def create(self, **kw):
            if isinstance(resultado, Exception):
                raise resultado
            return types.SimpleNamespace(content=[types.SimpleNamespace(type="text", text=resultado)])
    cog.client = types.SimpleNamespace(messages=Msgs())


def erro_http(cls, status, msg="x"):
    import httpx
    req = httpx.Request("POST", "https://api.anthropic.com/v1/messages")
    resp = httpx.Response(status, request=req, headers={"retry-after": "30"}, json={"error": {"message": msg}})
    return cls(msg, response=resp, body={"error": {"message": msg}})


def test_variaveis_como_na_kiza():
    c, _ = carregar({"ANTHROPIC_API_KEY": "  falsa-1  "})
    assert c.ANTHROPIC_API_KEY == "falsa-1"
    c, _ = carregar({"ANTHROPIC_API_KEY": "velha", "CEREBRO_API_KEY": "nova"})
    assert c.ANTHROPIC_API_KEY == "nova"
    c, _ = carregar({"ANTHROPIC_API_KEY ": "espaco-no-nome"})
    assert c.ANTHROPIC_API_KEY == "espaco-no-nome"
    c, _ = carregar({"CEREBRO_MODELO": "gemini-x"})
    assert c.CLAUDE_MODEL == "claude-sonnet-5-5"  # modelo de outro provedor não vira modelo da Anthropic
    c, _ = carregar({"CEREBRO_MODELO": " claude-haiku-5-5 "})
    assert c.CLAUDE_MODEL == "claude-haiku-5-5"


def test_sem_nada_a_conversa_desliga_mas_o_cog_sobe():
    _, cog = novo_cog({})
    assert cog.client is None and cog._roteador() is None
    assert rodar(cog) is None
    assert "desligada" in cog._resumo_cerebro()


def test_so_provedores_a_cadeia_e_o_cerebro_todo():
    _, cog = novo_cog({"GOOGLE_API_KEY": "AIzaFAKE"})
    assert cog.client is None and cog._roteador() is not None
    cog._rot = Roteador("resposta grátis <think>pensando</think>ok")
    assert rodar(cog) == "ok" or rodar(cog) == "resposta grátis ok"
    sistema, usuario = cog._rot.chamadas[-1][0], cog._rot.chamadas[-1][-1]
    assert sistema["role"] == "system" and usuario == {"role": "user", "content": "oi"}


def test_anthropic_vai_primeiro():
    _, cog = novo_cog({"ANTHROPIC_API_KEY": "falsa", "GOOGLE_API_KEY": "AIzaFAKE"})
    com_anthropic(cog, "oi da anthropic")
    cog._rot = Roteador()
    assert rodar(cog) == "oi da anthropic"
    assert cog._rot.chamadas == []


@pytest.mark.parametrize("erro", [
    lambda: erro_http(anthropic.AuthenticationError, 401),
    lambda: erro_http(anthropic.PermissionDeniedError, 403),
    lambda: erro_http(anthropic.RateLimitError, 429),
    lambda: erro_http(anthropic.BadRequestError, 400, "Your credit balance is too low"),
    lambda: RuntimeError("rede caiu"),
])
def test_falha_da_anthropic_cai_na_cadeia(erro):
    _, cog = novo_cog({"ANTHROPIC_API_KEY": "falsa", "GOOGLE_API_KEY": "AIzaFAKE"})
    com_anthropic(cog, erro())
    cog._rot = Roteador("reserva")
    assert rodar(cog) == "reserva"


def test_chave_recusada_e_limite_ficam_marcados():
    _, cog = novo_cog({"ANTHROPIC_API_KEY": "falsa"})
    com_anthropic(cog, erro_http(anthropic.AuthenticationError, 401))
    assert rodar(cog) is None and cog._chave_morta
    assert "recusada" in cog._resumo_cerebro()
    _, cog = novo_cog({"ANTHROPIC_API_KEY": "falsa"})
    com_anthropic(cog, erro_http(anthropic.RateLimitError, 429))
    assert rodar(cog) is None and cog._pausado_ate > 0


def test_tudo_falhando_vira_none_para_a_frase_de_erro():
    _, cog = novo_cog({"ANTHROPIC_API_KEY": "falsa", "GOOGLE_API_KEY": "AIzaFAKE"})
    com_anthropic(cog, RuntimeError("x"))
    cog._rot = Roteador(falha=True)
    assert rodar(cog) is None


def test_resumo_nao_vaza_chave():
    _, cog = novo_cog({"ANTHROPIC_API_KEY": "sk-ant-SEGREDO", "GOOGLE_API_KEY": "AIzaSEGREDO"})
    r = cog._resumo_cerebro()
    assert "SEGREDO" not in r and "Anthropic" in r and "google" in r
