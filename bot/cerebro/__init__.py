"""Camada de provedores de IA da Madotsuki, copiada da Kiza (BotVulpus/cerebro) para o SONHE rodar sozinho.

Vários serviços de IA (Google, NVIDIA, Groq, OpenRouter, Vercel) atrás de uma interface só, com cadeia de reserva, limite de
requisições por minuto e disjuntor. O `cogs/chat.py` continua sendo a casca do Discord. Se mudar aqui, mude na Kiza também.
"""
