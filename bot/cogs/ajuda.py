"""
SONHE — /ajuda
Lista os comandos que EXISTEM de verdade (lidos da árvore de comandos do bot, não de um texto fixo), por grupo,
sem os de equipe, e diz onde ir. Quando um comando novo nasce, ele aparece aqui sozinho (em «Outros»).
"""

import discord
from discord import app_commands
from discord.ext import commands

import canais
import config

# (título do grupo, comandos raiz que entram nele)
GRUPOS = (
    ("🌙 Seu perfil e seus Statz", ("perfil", "daily", "mines", "casar")),
    ("⛏️ Minecraft", ("status", "vincular", "inventario")),
    ("💬 Conversa e privacidade", ("esquecer",)),
)

# Canais da comunidade achados por nome: (trecho do nome, para que serve)
CANAIS_UTEIS = (
    ("apresentacoes", "se apresentar"),
    ("diario-de-sonhos", "contar um sonho"),
    ("papo-com-a-madotsuki", "conversar com ela"),
)


def comandos_publicos(arvore) -> dict[str, str]:
    """{'/perfil': descrição, '/casar pedir': descrição, ...} sem os comandos de equipe ('[Staff]') e sem /ajuda."""
    saida = {}
    for cmd in arvore.walk_commands():
        if not isinstance(cmd, app_commands.Command):
            continue
        descricao = cmd.description or ""
        if descricao.startswith("[Staff]") or cmd.qualified_name == "ajuda":
            continue
        saida[f"/{cmd.qualified_name}"] = descricao
    return saida


def montar_embed(arvore, guild=None) -> discord.Embed:
    publicos = comandos_publicos(arvore)
    usados: set[str] = set()
    embed = discord.Embed(
        title="Ajuda",
        description="Eu sou a Madotsuki. Pode me mencionar ou me chamar no privado pra conversar. "
                    "Os comandos que existem agora:",
        color=config.COR_DREAMCORE,
    )
    for titulo, raizes in GRUPOS:
        linhas = [f"`{c}` — {d}" for c, d in publicos.items() if c.split()[0].lstrip("/") in raizes]
        usados.update(c for c in publicos if c.split()[0].lstrip("/") in raizes)
        if linhas:
            embed.add_field(name=titulo, value="\n".join(linhas)[:1024], inline=False)
    sobras = [f"`{c}` — {d}" for c, d in publicos.items() if c not in usados]
    if sobras:
        embed.add_field(name="Outros", value="\n".join(sobras)[:1024], inline=False)

    lugares = [
        f"📖 Regras: <#{config.CHANNEL_LEIA_ANTES_ID}>",
        f"🎫 Falar com a equipe: <#{config.CHANNEL_ABRIR_REGISTRO_ID}>",
        f"📼 Novidades: <#{config.CHANNEL_NOVIDADES_ID}>",
    ]
    if guild is not None:
        for trecho, para in CANAIS_UTEIS:
            canal = canais.localizar_canal(guild, trecho)
            if canal is not None:
                lugares.append(f"{canal.mention} — {para}")
    embed.add_field(name="🗺️ Onde ir", value="\n".join(lugares)[:1024], inline=False)
    embed.set_footer(text="Eu só guardo um pedacinho das nossas conversas, por 7 dias. /esquecer apaga tudo.")
    return embed


class Ajuda(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="ajuda", description="Mostra os comandos da Madotsuki e onde ir no servidor.")
    async def ajuda(self, interaction: discord.Interaction):
        await interaction.response.send_message(
            embed=montar_embed(self.bot.tree, interaction.guild), ephemeral=True
        )


async def setup(bot: commands.Bot):
    await bot.add_cog(Ajuda(bot))
