"""
SONHE — Leitura do diário de sonhos (Madotsuki)

Depois de 20 minutos sem mensagem nova num post do fórum 📓 diário de sonhos, a Madotsuki lê o post e os comentários
e escreve UMA leitura do sonho, uma vez só por post. O id do post lido fica no banco (`estado`), então um reinício
nunca repete. Só vale para posts criados depois que o recurso entrou no ar (os antigos não recebem leitura).

Regras do jeito de ler (ver PROMPT_LEITURA): só o que está escrito, sem chute e sem sentença; assume o que não dá para
saber; termina com uma pergunta. Quem não quiser põe [sem leitura] no título (ou uma tag com esse nome).

Sinal de sofrimento sério (frases de automutilação/suicídio): ela lê do mesmo jeito, acolhe, cita o CVV (188), manda uma
mensagem curta no privado (se a DM estiver aberta) e avisa a moderação em silêncio. A detecção é por palavras (REGEX_RISCO):
não pega tudo, então a equipe continua sendo quem acompanha de verdade.
"""

import asyncio
import re
from datetime import datetime, timedelta, timezone

import discord
from discord.ext import commands, tasks

import canais
import config
import database
from persona import SYSTEM_PROMPT

ESPERA_MIN = 20  # minutos sem mensagem nova antes de ler
LIMITE_TEXTO = 6000  # caracteres do post + comentários que vão para a IA
LIMITE_LEITURA = 3500  # caracteres da leitura no Discord

PROMPT_LEITURA = SYSTEM_PROMPT + """

AGORA VOCÊ ESTÁ LENDO UM SONHO DO DIÁRIO. Aqui pode escrever um pouco mais (de 2 a 4 parágrafos curtos, até uns 900
caracteres), no seu jeito calmo. Regras:
- Leia o sonho de verdade: o que aconteceu, quem apareceu, o que a pessoa sentiu, o que ela contou nos comentários.
- Use só o que está escrito. Cite trechos ou imagens do sonho. Nada de significado de dicionário de sonhos nem chute.
- Diga o que o sonho parece estar tocando (um sentimento, uma lembrança, um medo, uma saudade) como possibilidade, nunca
  como sentença. Admita o que não dá para saber.
- Não diagnostique, não dê conselho clínico e não fale da vida da pessoa além do que ela contou.
- Termine com uma pergunta curta que ajude a pessoa a olhar para o próprio sonho.
- Texto corrido, sem lista e sem título."""

PROMPT_SENSIVEL = """

ATENÇÃO: há sinais de sofrimento sério no que a pessoa escreveu. Leia o sonho normalmente, mas com mais cuidado e calor.
Reconheça o que ela sente sem julgar nem minimizar. Diga que ela não precisa passar por isso sozinha, que a equipe do SONHE
está por perto e que o CVV atende 24 horas pelo 188 (ligação gratuita). Não interprete o risco, não dê sermão."""

MENSAGEM_DM = (
    "Oi. Li o seu sonho no diário e fiquei com uma coisa na cabeça: parece que tem muito peso aí. "
    "Se for isso, você não precisa carregar sozinha(o). Pode falar comigo aqui, ou com a equipe do SONHE quando quiser. "
    "E se estiver difícil de verdade agora, o CVV atende 24 horas pelo 188 (ligação gratuita) ou em cvv.org.br. 🌙"
)

REGEX_RISCO = re.compile(
    r"(me\s+matar|vou\s+me\s+matar|querer\s+morrer|quero\s+morrer|quero\s+sumir\s+pra\s+sempre|"
    r"acabar\s+com\s+(a\s+minha\s+vida|tudo)|tirar\s+(a\s+)?minha\s+vida|suic[ií]d|"
    r"me\s+cortar|me\s+machucar|automutila|n[aã]o\s+quero\s+mais\s+viver|n[aã]o\s+aguento\s+mais\s+viver|"
    r"melhor\s+(eu\s+)?(n[aã]o\s+existir|morrer))",
    re.IGNORECASE,
)


def tem_risco(texto: str) -> bool:
    """True se o texto traz frase de automutilação/suicídio da lista. Heurística: pode não pegar tudo."""
    return bool(REGEX_RISCO.search(texto or ""))


def pediu_sem_leitura(titulo: str, tags: list[str]) -> bool:
    alvo = canais.normalizar(titulo)
    return "sem-leitura" in alvo or any("sem-leitura" in canais.normalizar(t) for t in tags)


def deve_ler(*, agora: datetime, ultima_atividade: datetime, criado_em: datetime, inicio: datetime, ja_lido: bool, dono_e_bot: bool,
             titulo: str = "", tags: list[str] | None = None) -> bool:
    """Decide se o post está pronto para a leitura: novo (depois do início), parado há ESPERA_MIN, não lido, de gente, sem pedido de exclusão."""
    if ja_lido or dono_e_bot or criado_em < inicio:
        return False
    if pediu_sem_leitura(titulo, tags or []):
        return False
    return agora - ultima_atividade >= timedelta(minutes=ESPERA_MIN)


def montar_transcricao(titulo: str, mensagens: list[tuple[str, bool, str]], limite: int = LIMITE_TEXTO) -> str:
    """mensagens: (autor, é_o_autor_do_post, texto) em ordem. Corta no limite, preferindo manter o começo (o sonho) e o fim."""
    linhas = [f"Título do post: {titulo}"]
    for autor, e_dono, texto in mensagens:
        texto = (texto or "").strip()
        if texto:
            linhas.append(f"[{'AUTOR DO SONHO' if e_dono else 'comentário de ' + autor}] {texto}")
    corpo = "\n\n".join(linhas)
    if len(corpo) <= limite:
        return corpo
    metade = limite // 2
    return corpo[:metade] + "\n\n[... trecho do meio cortado por tamanho ...]\n\n" + corpo[-metade:]


class Diario(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self._lendo: set[int] = set()

    async def cog_load(self):
        self.vigiar.start()

    async def cog_unload(self):
        self.vigiar.cancel()

    async def _inicio(self) -> datetime:
        """Momento em que o recurso entrou no ar (gravado uma vez). Posts anteriores não recebem leitura."""
        bruto = await database.obter_estado("diario:inicio")
        if bruto:
            return datetime.fromisoformat(bruto)
        agora = datetime.now(timezone.utc)
        await database.definir_estado("diario:inicio", agora.isoformat())
        return agora

    @tasks.loop(minutes=2)
    async def vigiar(self):
        try:
            inicio = await self._inicio()
            for guild in self.bot.guilds:
                forum = canais.localizar_canal(guild, "diario-de-sonhos")
                if not isinstance(forum, discord.ForumChannel):
                    continue
                for th in list(forum.threads):
                    await self._talvez_ler(guild, th, inicio)
        except Exception as e:  # noqa: BLE001 — o vigia nunca cai por causa de um post
            print(f"[diario] erro no vigia: {type(e).__name__}: {str(e)[:200]}")

    @vigiar.before_loop
    async def _antes(self):
        await self.bot.wait_until_ready()

    async def _talvez_ler(self, guild: discord.Guild, th: discord.Thread, inicio: datetime):
        if th.id in self._lendo:
            return
        ultima = discord.utils.snowflake_time(th.last_message_id or th.id)
        ja = bool(await database.obter_estado(f"diario:lido:{th.id}"))
        if not deve_ler(agora=datetime.now(timezone.utc), ultima_atividade=ultima, criado_em=th.created_at or discord.utils.snowflake_time(th.id),
                        inicio=inicio, ja_lido=ja, dono_e_bot=th.owner_id == self.bot.user.id, titulo=th.name, tags=[t.name for t in th.applied_tags]):
            return
        self._lendo.add(th.id)
        try:
            await database.definir_estado(f"diario:lido:{th.id}", datetime.now(timezone.utc).isoformat())  # marca ANTES: nunca repete
            await self._ler(guild, th)
        finally:
            self._lendo.discard(th.id)

    async def _ler(self, guild: discord.Guild, th: discord.Thread):
        chat = self.bot.get_cog("Chat")
        if chat is None:
            return
        mensagens: list[tuple[str, bool, str]] = []
        async for m in th.history(limit=60, oldest_first=True):
            if m.author.bot:
                continue
            mensagens.append((m.author.display_name, m.author.id == th.owner_id, m.content))
        if not mensagens:
            return
        transcricao = montar_transcricao(th.name, mensagens)
        sensivel = tem_risco(" ".join(t for _, _, t in mensagens))
        prompt = PROMPT_LEITURA + (PROMPT_SENSIVEL if sensivel else "")
        pedido = [{"role": "user", "content": transcricao}]
        texto = await chat._chamar_anthropic(pedido, prompt) or await chat._chamar_provedores(pedido, prompt)
        if not texto:
            print(f"[diario] sem resposta da IA para o post {th.id}; não vou tentar de novo")
            return
        embed = discord.Embed(title="🌙 Li o seu sonho", description=texto[:LIMITE_LEITURA], colour=0x9B8CD9)
        embed.set_footer(text="Uma leitura só, e é só uma leitura: você é quem sabe o que ele quis dizer.")
        dono = guild.get_member(th.owner_id) if th.owner_id else None
        try:
            await th.send(content=dono.mention if dono else None, embed=embed, allowed_mentions=discord.AllowedMentions(users=[dono] if dono else []))
        except discord.HTTPException as e:
            print(f"[diario] não consegui postar a leitura em {th.id}: {type(e).__name__}")
            return
        if sensivel:
            await self._acolher(guild, th, dono)

    async def _acolher(self, guild: discord.Guild, th: discord.Thread, dono: discord.Member | None):
        """Sinal de sofrimento: DM curta (se der) e aviso discreto para a moderação. Nada do conteúdo do sonho vai para o aviso."""
        enviada = False
        if dono is not None:
            try:
                await dono.send(MENSAGEM_DM)
                enviada = True
            except (discord.Forbidden, discord.HTTPException):
                enviada = False
        canal = guild.get_channel(config.CHANNEL_MODERACAO_ID)
        if canal is not None:
            try:
                await canal.send(
                    f"⚠️ Possível sofrimento no diário: {th.mention}. A Madotsuki respondeu com acolhimento e "
                    f"{'mandou' if enviada else 'tentou mandar (DM fechada)'} mensagem no privado com o CVV (188). Alguém da equipe pode acompanhar com cuidado.",
                    allowed_mentions=discord.AllowedMentions.none())
            except discord.HTTPException:
                pass


async def setup(bot: commands.Bot):
    await bot.add_cog(Diario(bot))
