"""
SONHE — pequenas defesas reaproveitadas pelos cogs (funções puras, fáceis de testar).

Existem porque texto vindo de fora (jogador no Minecraft, pessoa no Discord, resposta da IA)
não pode virar ping em massa, código de cor do jogo nem comparação de segredo vulnerável.
"""

import hmac
import re

import discord

# Nenhuma menção vira ping (nem @everyone, nem cargo, nem usuário, nem "responder").
NAO_MENCIONAR = discord.AllowedMentions.none()

_CONTROLE = re.compile(r"[\x00-\x08\x0b-\x1f\x7f​-‏‪-‮⁦-⁩]")
_MARCADOR_CARGO = re.compile(r"\[\s*CARGO\s*:[^\]]*\]", re.IGNORECASE)
_NOMES_RESERVADOS = re.compile(r"discord|clyde|everyone|here", re.IGNORECASE)


def comparar_segredo(recebido: str | None, esperado: str | None) -> bool:
    """Comparação em tempo constante. Vazio nunca confere."""
    if not recebido or not esperado:
        return False
    return hmac.compare_digest(recebido.encode("utf-8"), esperado.encode("utf-8"))


def limpar_para_minecraft(texto: str, limite: int = 400) -> str:
    """
    Texto do Discord que vai para o chat do jogo: sem «§» (código de cor/formatação do Minecraft),
    sem caracteres de controle ou de inversão de leitura, numa linha só e com tamanho limitado.
    """
    texto = (texto or "").replace("§", "")
    texto = _CONTROLE.sub("", texto)
    texto = " ".join(texto.split())
    return texto[:limite]


def nome_webhook_seguro(nome: str, padrao: str = "Jogador") -> str:
    """O Discord recusa nomes de webhook com «discord»/«clyde» ou fora de 2 a 80 caracteres."""
    nome = _NOMES_RESERVADOS.sub("", _CONTROLE.sub("", nome or "")).strip()
    if len(nome) < 2:
        nome = padrao
    return nome[:80]


def remover_marcadores_de_cargo(texto: str) -> str:
    """Tira de dentro da fala da pessoa qualquer coisa parecida com o marcador [CARGO:...] que só o sistema pode pôr."""
    return _MARCADOR_CARGO.sub("", texto or "").strip()
