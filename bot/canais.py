"""
SONHE — achar canais por NOME (sem ID chumbado).

Os canais criados depois do `config.py` (apresentações, diário de sonhos, papo com a Madotsuki, eventos...)
não têm ID no código. Em vez de pedir ao dono para copiar cada um, o bot procura pelo nome, ignorando
enfeites (emoji, `˳⌡`, letras matemáticas), acento e caixa. Se o canal for renomeado para outra coisa, a
busca simplesmente não acha e o bot segue sem ele.
"""

import re
import unicodedata


def normalizar(nome: str) -> str:
    """'🌙˳⌡papo-com-a-madotsuki' → 'papo-com-a-madotsuki'; '𝗗𝗘𝗦𝗣𝗘𝗥𝗧𝗔𝗥' → 'despertar'; 'diário' → 'diario'."""
    s = unicodedata.normalize("NFKD", nome or "").lower()
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def localizar_canal(guild, trecho: str):
    """Primeiro canal do servidor cujo nome (normalizado) contém `trecho` (normalizado). None se não houver."""
    alvo = normalizar(trecho)
    if not alvo:
        return None
    for canal in getattr(guild, "channels", ()):
        if alvo in normalizar(getattr(canal, "name", "")):
            return canal
    return None
