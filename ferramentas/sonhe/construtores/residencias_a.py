"""01 — RESIDÊNCIAS, parte A (HOUSE_001 … HOUSE_023)."""
from ..registro import estrutura
from ..casas import montar_casa


@estrutura("HOUSE_001", "Residência familiar de dois andares", "Sobrado familiar", "COMPLETA", (26, 30),
           desc="Sobrado suburbano de dois andares em arenito liso cor de creme, com cantos de tronco descascado, faixa de madeira entre os pisos, "
                "telhado de duas águas em telha vermelha, garagem lateral e pequeno jardim frontal cercado por grade baixa.",
           finalidade="Casa de referência do bairro: a residência familiar que serve de medida para as outras.",
           sensacao="Nostalgia, conforto e familiaridade. Parece existir há muitos anos e pertencer naturalmente ao bairro.",
           local="Rua residencial.", placa=("Casa familiar", "Sobrado 2 pisos", "com garagem"))
def house_001(l):
    montar_casa(l, parede="creme", telhado="tijolo", forma="suave_x", andares=2, cw=14, cd=12, garagem="L", garagem_larg=7,
                arvores=[(1, 24, "carvalho"), (22, 24, "betula")], porta_dx=-1)


@estrutura("HOUSE_002", "Casa térrea de esquina azul-pálido", "Casa térrea", "COMPLETA", (26, 28),
           desc="Casa térrea de fachada azul-pálido com varanda coberta e colunas de tronco, telhado de quatro águas em ardósia e chaminé de pedra.",
           finalidade="Residência térrea com varanda, para ruas de lotes pequenos.",
           sensacao="Calma de fim de tarde; um lugar onde o tempo anda mais devagar.",
           local="Rua residencial tranquila.", placa=("Casa azul", "Terrea c/", "varanda"))
def house_002(l):
    montar_casa(l, parede="azul_palido", telhado="ardosia", forma="quatro", andares=1, cw=14, cd=11, varanda=dict(prof=3, x1=9, x2=19),
                chamine="L", arvores=[(21, 16, "betula")])
