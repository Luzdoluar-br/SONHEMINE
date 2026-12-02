"""
SONHE — /setup (só Direção)

Um painel efêmero com botões, no lugar de decorar comandos:
  🔎 Diagnóstico                 confere IDs de canais e cargos, permissões, hierarquia, banco, cérebro e ponte
  📖 Leia-antes                  diretrizes (7 mensagens) + botão de aceite, em 📖・leia-antes
  🎫 Painel de Registro          o seletor de tíquetes, em 🎫・abrir-registro
  📼 Painel de avisos            botões para ligar/desligar 📼 Aviso: Registros e 🚪 Aviso: Passagens
  🚀 Publicar tudo               os três painéis acima

Publicar é idempotente: o ID de cada mensagem fica na tabela `estado` e, ao publicar de novo,
o bot EDITA a mensagem anterior em vez de postar outra. Se alguém apagou uma delas, o bot posta um
conjunto novo e avisa (o que sobrou fica; nada é apagado pelo bot).
Os comandos manuais !enviar_diretrizes / !enviar_aceite / !enviar_painel_tickets continuam existindo.
"""

import logging
import os

import discord
from discord import app_commands
from discord.ext import commands

import canais
import config
import database
from cogs.tickets import PainelTickets, embed_painel_tickets
from cogs.verification import BotaoAceite

log = logging.getLogger("sonhe")

CUSTOM_ID_AVISO_REGISTROS = "sonhe:aviso:registros"
CUSTOM_ID_AVISO_PASSAGENS = "sonhe:aviso:passagens"

OK, AVISO, ERRO = "ok", "aviso", "erro"
ICONES = {OK: "✅", AVISO: "⚠️", ERRO: "❌"}

# Nome (normalizado) dos canais criados pelo blueprint do SUBÚRBIO; conferidos por nome no diagnóstico.
CANAIS_DA_COMUNIDADE = (
    ("servidores", "lista da rede"),
    ("apresentacoes", "apresentações"),
    ("diario-de-sonhos", "diário de sonhos"),
    ("trilha-onirica", "trilha onírica"),
    ("outros-jogos", "outros jogos"),
    ("statz-e-jogos", "Statz e jogos"),
    ("enquetes", "enquetes"),
    ("eventos", "eventos"),
    ("papo-com-a-madotsuki", "papo com a Madotsuki"),
)

PERMISSOES_BOT = (
    ("manage_roles", "Gerenciar cargos", ERRO),
    ("manage_channels", "Gerenciar canais (tíquetes)", ERRO),
    ("send_messages", "Enviar mensagens", ERRO),
    ("embed_links", "Inserir links (embeds)", ERRO),
    ("read_message_history", "Ver histórico de mensagens", ERRO),
    ("manage_messages", "Gerenciar mensagens (apaga o comando manual !enviar_*)", AVISO),
)


# ── Quem pode ───────────────────────────────────────────────────────────────
def eh_direcao(membro) -> bool:
    """Administrador do Discord, ou cargo ANÚBIS (dono) / Direção."""
    perms = getattr(membro, "guild_permissions", None)
    if perms is not None and perms.administrator:
        return True
    return any(r.id in (config.ROLE_ANUBIS_DONO_ID, config.ROLE_DIRECAO_ID) for r in getattr(membro, "roles", ()))


# ── Painel de avisos (autocargo) ────────────────────────────────────────────
def embed_painel_avisos() -> discord.Embed:
    embed = discord.Embed(
        title="Avisos",
        description=(
            "Escolha o que você quer receber. Cada botão **liga ou desliga** o cargo; toque de novo para sair.\n\n"
            f"📼 **Aviso: Registros** — novidades e registros de desenvolvimento (<#{config.CHANNEL_NOVIDADES_ID}>)\n"
            f"🚪 **Aviso: Passagens** — quando o mundo abre ou fecha (<#{config.CHANNEL_PASSAGEM_ID}>)"
        ),
        color=config.COR_BOAS_VINDAS_1,
    )
    embed.set_footer(text="SONHE • Sistema de Registro")
    return embed


async def alternar_cargo(membro, cargo, nome: str) -> str:
    """Liga/desliga um cargo de aviso e devolve a frase (efêmera) para a pessoa."""
    if cargo is None:
        return "Esse cargo não existe mais no servidor. Avise a Direção."
    try:
        if cargo in membro.roles:
            await membro.remove_roles(cargo, reason=f"Painel de avisos — saiu de {nome}")
            return f"Pronto: você **não recebe mais** avisos de {nome}."
        await membro.add_roles(cargo, reason=f"Painel de avisos — entrou em {nome}")
        return f"Pronto: agora você **recebe** avisos de {nome}."
    except discord.Forbidden:
        return "Não consegui mexer no seu cargo. Avise a Direção."


class PainelAvisos(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)  # persistente

    @discord.ui.button(label="Aviso: Registros", emoji="📼", style=discord.ButtonStyle.secondary,
                       custom_id=CUSTOM_ID_AVISO_REGISTROS)
    async def registros(self, interaction: discord.Interaction, button: discord.ui.Button):
        cargo = interaction.guild.get_role(config.ROLE_AVISO_REGISTROS_ID)
        await interaction.response.send_message(
            await alternar_cargo(interaction.user, cargo, "📼 Registros"), ephemeral=True)

    @discord.ui.button(label="Aviso: Passagens", emoji="🚪", style=discord.ButtonStyle.secondary,
                       custom_id=CUSTOM_ID_AVISO_PASSAGENS)
    async def passagens(self, interaction: discord.Interaction, button: discord.ui.Button):
        cargo = interaction.guild.get_role(config.ROLE_AVISO_PASSAGENS_ID)
        await interaction.response.send_message(
            await alternar_cargo(interaction.user, cargo, "🚪 Passagens"), ephemeral=True)


# ── Publicar sem duplicar ───────────────────────────────────────────────────
def _ler_estado(valor: str | None) -> tuple[int, list[int]] | None:
    """'canal:id1,id2' → (canal, [ids]). Valor ausente ou torto → None."""
    try:
        canal, ids = (valor or "").split(":", 1)
        return int(canal), [int(i) for i in ids.split(",") if i]
    except ValueError:
        return None


async def publicar(canal, chave: str, itens: list[dict]) -> tuple[str, list[int]]:
    """
    Põe `itens` (kwargs de send/edit: embed=, view=) em `canal`. Devolve (modo, ids):
      "editado" — o conjunto anterior (guardado em `estado[chave]`) estava inteiro neste canal e foi editado no lugar;
      "novo"    — não havia conjunto anterior: posta pela primeira vez;
      "refeito" — havia, mas alguma mensagem sumiu (ou é de outro canal): posta um conjunto novo.
    O bot nunca apaga o que sobrou do conjunto anterior.
    """
    anterior = _ler_estado(await database.obter_estado(chave))
    if anterior and anterior[0] == canal.id and len(anterior[1]) == len(itens):
        try:
            mensagens = [await canal.fetch_message(i) for i in anterior[1]]
            for mensagem, kwargs in zip(mensagens, itens):
                await mensagem.edit(**kwargs)
            return "editado", anterior[1]
        except (discord.NotFound, discord.Forbidden):
            pass  # alguma sumiu: cai para o conjunto novo
    ids = []
    for kwargs in itens:
        ids.append((await canal.send(**kwargs)).id)
    await database.definir_estado(chave, f"{canal.id}:{','.join(map(str, ids))}")
    return ("refeito" if anterior else "novo"), ids


async def painel_existe(guild, chave: str) -> bool:
    """O conjunto publicado em `estado[chave]` ainda está inteiro no canal?"""
    anterior = _ler_estado(await database.obter_estado(chave))
    if not anterior:
        return False
    canal = guild.get_channel(anterior[0])
    if canal is None:
        return False
    try:
        for i in anterior[1]:
            await canal.fetch_message(i)
        return True
    except (discord.NotFound, discord.Forbidden, discord.HTTPException):
        return False


# ── Diagnóstico ─────────────────────────────────────────────────────────────
def _constantes(sufixo_ini: str) -> dict[str, int]:
    """{NOME: id} das constantes de config que começam com `sufixo_ini`, terminam em _ID e não valem 0."""
    return {n: v for n, v in vars(config).items()
            if n.startswith(sufixo_ini) and n.endswith("_ID") and isinstance(v, int) and v}


def _lista(nomes, limite=8) -> str:
    nomes = list(nomes)
    mais = f" (+{len(nomes) - limite})" if len(nomes) > limite else ""
    return ", ".join(nomes[:limite]) + mais


def _cargos_a_conceder() -> dict[str, int]:
    """Cargos que o bot precisa conseguir dar: progressão, aceite, avisos, separadores e silenciado."""
    nomes = {f"nível {nome}": rid for _min, rid, nome in config.NIVEIS_XP}
    nomes["Explorador"] = config.ROLE_EXPLORADOR_ID
    nomes["Recém-chegado"] = config.ROLE_RECEM_CHEGADO_ID
    nomes["Aviso: Registros"] = config.ROLE_AVISO_REGISTROS_ID
    nomes["Aviso: Passagens"] = config.ROLE_AVISO_PASSAGENS_ID
    nomes["Silenciado"] = config.ROLE_SILENCIADO_ID
    for i, rid in enumerate(config.CARGOS_SEPARADORES, 1):
        nomes[f"separador {i}"] = rid
    return nomes


async def coletar_diagnostico(bot, guild) -> list[tuple[str, str]]:
    """Lista de (status, texto). Só nomes e contagens: nunca valores de variáveis nem chaves."""
    itens: list[tuple[str, str]] = []

    canais_cfg = _constantes("CHANNEL_")
    faltam = [n for n, i in canais_cfg.items() if guild.get_channel(i) is None]
    itens.append((ERRO, f"Canais não encontrados ({len(faltam)} de {len(canais_cfg)}): {_lista(faltam)}") if faltam
                 else (OK, f"Canais: {len(canais_cfg)} de {len(canais_cfg)} encontrados"))

    # Canais que nasceram depois do config.py: achados pelo nome, sem ID chumbado.
    sem_nome = [t for t, _ in CANAIS_DA_COMUNIDADE if canais.localizar_canal(guild, t) is None]
    itens.append((AVISO, f"Canais da comunidade não achados pelo nome: {_lista(sem_nome)}. "
                         "Se foram renomeados, a Madotsuki só deixa de citá-los; nada quebra.") if sem_nome
                 else (OK, f"Canais da comunidade achados pelo nome: {len(CANAIS_DA_COMUNIDADE)} de {len(CANAIS_DA_COMUNIDADE)}"))

    cargos = _constantes("ROLE_")
    faltam = [n for n, i in cargos.items() if guild.get_role(i) is None]
    itens.append((ERRO, f"Cargos não encontrados ({len(faltam)} de {len(cargos)}): {_lista(faltam)}") if faltam
                 else (OK, f"Cargos: {len(cargos)} de {len(cargos)} encontrados"))

    eu = guild.me
    if eu is None:
        itens.append((ERRO, "Não achei o próprio bot na lista de membros do servidor."))
    else:
        perms = eu.guild_permissions
        sem = [(rotulo, gravidade) for attr, rotulo, gravidade in PERMISSOES_BOT if not getattr(perms, attr, False)]
        if not sem:
            itens.append((OK, "Permissões do bot: todas as necessárias"))
        for rotulo, gravidade in sem:
            itens.append((gravidade, f"Falta a permissão «{rotulo}»"))

        topo = eu.top_role.position
        altos = [nome for nome, rid in _cargos_a_conceder().items()
                 if (r := guild.get_role(rid)) is not None and r.position >= topo]
        itens.append((ERRO, f"Cargos acima do cargo do bot (ele não consegue dar): {_lista(altos)}. "
                            "Suba o cargo «Madotsuki» acima deles em Configurações → Cargos.") if altos
                     else (OK, "Hierarquia: o cargo do bot está acima de todos os cargos que ele dá"))

    itens.append((OK, "Intents Server Members e Message Content ativos (o bot conectou)")
                 if bot.intents.members and bot.intents.message_content
                 else (ERRO, "Intents Server Members / Message Content desligados no código"))

    if not os.getenv("DATA_DIR"):
        itens.append((AVISO, "DATA_DIR não definido: o banco fica no disco temporário e some a cada deploy. "
                             "Crie o Volume em /data e defina DATA_DIR=/data."))
    else:
        try:
            await database.obter_estado("setup:ping")
            itens.append((OK, f"Banco (sonhe.db) responde, em {os.path.dirname(database.CAMINHO_DB)}"))
        except Exception as e:  # noqa: BLE001 — qualquer falha de disco/SQLite vira linha do diagnóstico
            itens.append((ERRO, f"Banco não responde ({type(e).__name__})"))

    chat = bot.get_cog("Chat")
    if chat is None:
        itens.append((AVISO, "Cog de conversa não carregado"))
    else:
        resumo = chat._resumo_cerebro()
        itens.append((AVISO if resumo.startswith("nenhum") else OK, f"Cérebro: {resumo}"))

    itens.append((OK, "Ponte com o Minecraft: BRIDGE_SECRET definido") if config.BRIDGE_SECRET
                 else (AVISO, "BRIDGE_SECRET não definido: o addon do Minecraft não consegue falar com o bot"))

    for chave, rotulo in PAINEIS.items():
        existe = await painel_existe(guild, chave)
        itens.append((OK, f"Painel «{rotulo}» publicado") if existe
                     else (AVISO, f"Painel «{rotulo}» ainda não publicado (ou foi apagado)"))
    return itens


def embed_diagnostico(itens: list[tuple[str, str]]) -> discord.Embed:
    erros = sum(1 for s, _ in itens if s == ERRO)
    avisos = sum(1 for s, _ in itens if s == AVISO)
    resumo = "tudo certo" if not (erros or avisos) else f"{erros} erro(s), {avisos} aviso(s)"
    embed = discord.Embed(
        title=f"🔎 Diagnóstico — {resumo}",
        description="\n".join(f"{ICONES[s]} {t}" for s, t in itens)[:4000],
        color=0xE05C5C if erros else (0xE0A860 if avisos else config.COR_DREAMCORE),
    )
    embed.set_footer(text="Só nomes e contagens aparecem aqui; nenhuma chave é mostrada.")
    return embed


# ── Painéis publicáveis ─────────────────────────────────────────────────────
CHAVE_DIRETRIZES, CHAVE_ACEITE = "setup:diretrizes", "setup:aceite"
CHAVE_REGISTRO, CHAVE_AVISOS = "setup:registro", "setup:avisos"
PAINEIS = {
    CHAVE_DIRETRIZES: "Diretrizes",
    CHAVE_ACEITE: "Botão de aceite",
    CHAVE_REGISTRO: "Registro (tíquetes)",
    CHAVE_AVISOS: "Avisos",
}


class MenuSetup(discord.ui.View):
    """Menu efêmero do /setup. Cada botão confere de novo se quem clicou é da Direção."""

    def __init__(self, cog: "Setup"):
        super().__init__(timeout=600)
        self.cog = cog

    async def _executar(self, interaction: discord.Interaction, acao):
        if not eh_direcao(interaction.user):
            await interaction.response.send_message("Sem permissão.", ephemeral=True)
            return
        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            texto = await acao(interaction)
        except discord.Forbidden:
            texto = "❌ O Discord recusou: o bot não tem permissão nesse canal. Rode o 🔎 Diagnóstico."
        except discord.HTTPException as e:
            log.exception("/setup: falha ao publicar")
            texto = f"❌ O Discord devolveu um erro ({e.status}). Tente de novo."
        await interaction.followup.send(texto, ephemeral=True)

    @discord.ui.button(label="Diagnóstico", emoji="🔎", style=discord.ButtonStyle.primary, row=0)
    async def diagnostico(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not eh_direcao(interaction.user):
            await interaction.response.send_message("Sem permissão.", ephemeral=True)
            return
        await interaction.response.defer(ephemeral=True, thinking=True)
        itens = await coletar_diagnostico(self.cog.bot, interaction.guild)
        await interaction.followup.send(embed=embed_diagnostico(itens), ephemeral=True)

    @discord.ui.button(label="Leia-antes", emoji="📖", style=discord.ButtonStyle.secondary, row=1)
    async def leia_antes(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._executar(interaction, self.cog.publicar_leia_antes)

    @discord.ui.button(label="Painel de Registro", emoji="🎫", style=discord.ButtonStyle.secondary, row=1)
    async def registro(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._executar(interaction, self.cog.publicar_registro)

    @discord.ui.button(label="Painel de avisos", emoji="📼", style=discord.ButtonStyle.secondary, row=1)
    async def avisos(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._executar(interaction, self.cog.publicar_avisos)

    @discord.ui.button(label="Publicar tudo", emoji="🚀", style=discord.ButtonStyle.success, row=2)
    async def tudo(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._executar(interaction, self.cog.publicar_tudo)


class Setup(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    async def cog_load(self):
        self.bot.add_view(PainelAvisos())  # os botões de aviso sobrevivem a restart

    # ── ações ──
    def _canal(self, interaction: discord.Interaction, canal_id: int):
        return interaction.guild.get_channel(canal_id)

    @staticmethod
    def _frase(rotulo: str, canal, modo: str) -> str:
        if modo == "editado":
            return f"✅ {rotulo} em {canal.mention}: **editado no lugar** (sem duplicar)."
        if modo == "refeito":
            return (f"⚠️ {rotulo} em {canal.mention}: a versão anterior estava incompleta ou em outro canal, "
                    "então **postei de novo**. O que sobrou fica; apague à mão se quiser.")
        return f"✅ {rotulo} em {canal.mention}: **publicado**."

    async def publicar_leia_antes(self, interaction: discord.Interaction) -> str:
        canal = self._canal(interaction, config.CHANNEL_LEIA_ANTES_ID)
        if canal is None:
            return "❌ Não achei o canal 📖・leia-antes (config.CHANNEL_LEIA_ANTES_ID)."
        regras = self.bot.get_cog("Regras")
        if regras is None:
            return "❌ O cog de diretrizes não está carregado."
        modo_d, _ = await publicar(canal, CHAVE_DIRETRIZES, [{"embed": e} for e in regras.mensagens_diretrizes()])
        modo_a, _ = await publicar(canal, CHAVE_ACEITE, [{"view": BotaoAceite()}])
        return "\n".join([self._frase("Diretrizes", canal, modo_d), self._frase("Botão de aceite", canal, modo_a)])

    async def publicar_registro(self, interaction: discord.Interaction) -> str:
        canal = self._canal(interaction, config.CHANNEL_ABRIR_REGISTRO_ID)
        if canal is None:
            return "❌ Não achei o canal 🎫・abrir-registro (config.CHANNEL_ABRIR_REGISTRO_ID)."
        modo, _ = await publicar(canal, CHAVE_REGISTRO, [{"embed": embed_painel_tickets(), "view": PainelTickets()}])
        return self._frase("Painel de Registro", canal, modo)

    async def publicar_avisos(self, interaction: discord.Interaction) -> str:
        canal = self._canal(interaction, config.CHANNEL_AUTOCARGO_ID) if config.CHANNEL_AUTOCARGO_ID else interaction.channel
        if canal is None:
            return "❌ Não achei o canal do painel de avisos."
        modo, _ = await publicar(canal, CHAVE_AVISOS, [{"embed": embed_painel_avisos(), "view": PainelAvisos()}])
        return self._frase("Painel de avisos", canal, modo)

    async def publicar_tudo(self, interaction: discord.Interaction) -> str:
        return "\n".join([await self.publicar_leia_antes(interaction),
                          await self.publicar_registro(interaction),
                          await self.publicar_avisos(interaction)])

    # ── comando ──
    @app_commands.command(name="setup", description="[Staff] Painel de configuração (Direção): diagnóstico e painéis fixos.")
    @app_commands.guild_only()
    @app_commands.default_permissions(administrator=True)
    async def comando_setup(self, interaction: discord.Interaction):
        if not eh_direcao(interaction.user):
            await interaction.response.send_message("Sem permissão.", ephemeral=True)
            return
        embed = discord.Embed(
            title="⚙️ Setup do SONHE",
            description=(
                "**🔎 Diagnóstico** — confere canais, cargos, permissões, hierarquia, banco, cérebro e ponte.\n"
                f"**📖 Leia-antes** — diretrizes e botão de aceite em <#{config.CHANNEL_LEIA_ANTES_ID}>.\n"
                f"**🎫 Painel de Registro** — seletor de tíquetes em <#{config.CHANNEL_ABRIR_REGISTRO_ID}>.\n"
                "**📼 Painel de avisos** — botões dos cargos Aviso: Registros e Aviso: Passagens "
                "(no canal **onde você usou /setup**).\n"
                "**🚀 Publicar tudo** — os três painéis.\n\n"
                "Publicar de novo **edita** as mensagens anteriores; não duplica."
            ),
            color=config.COR_DREAMCORE,
        )
        await interaction.response.send_message(embed=embed, view=MenuSetup(self), ephemeral=True)


async def setup(bot: commands.Bot):
    await bot.add_cog(Setup(bot))
