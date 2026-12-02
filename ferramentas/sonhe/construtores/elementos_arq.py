"""07 — ELEMENTOS ARQUITETÔNICOS (ARCH_001 … ARCH_035): muros, portões, cercas, fachadas isoladas, telhados soltos, chaminés,
varandas, escadas externas, entradas, garagens e peças modulares. Frente = norte (z menor); y=0 = terreno."""
import math

from ..registro import estrutura
from .. import paletas as PL
from .. import telhados as TL
from .. import casa as C
from ..nucleo import (M, L, O, S, N, esc, laj, tronco, lanterna, bloco_porta, cerca_nome, pal, B, folha, portao, VEC, CARD, OPOSTO, tocha)
from ..plantas import arvore, FLORES_PASTEL
from ..apoio_arq import *   # noqa: F401,F403
from .. import apoio_arq as A


# =============================================================================================================== MUROS
@estrutura("ARCH_001", "Muro de tijolo com pilares", "Muro", "MODULAR", (20, 8),
           desc="Trecho de muro de tijolo à vista de 3 blocos de altura, dividido em painéis por pilares 2x2 de pé de pedra e capitel de laje com lanterna. "
                "Os painéis têm rodapé de pedra, fiada de tijolo misturado com terracota e capa de lajes que avança sobre os dois lados; o painel central "
                "leva um mosaico de azulejo azul e branco. Atrás, uma bétula e uma moita de azaleia sobem acima da linha do muro.",
           finalidade="Divisa clássica de lote residencial: define o limite da rua sem fechar a vista, e emenda com os outros trechos de muro do bairro.",
           sensacao="Segurança tranquila de rua antiga; tijolo quente de fim de tarde.", local="Divisa frontal de lotes residenciais.",
           placa=("Muro de tijolo", "com pilares", "Painel azulejo"))
def arch_001(l):
    l.placa_x = 3
    calcada(l, 0, 2)
    tij, ped = p_tijolo(11), p_pedra(12)
    for x0 in (0, 6, 12, 18):
        for dx in range(2):
            for dz in range(2):
                for y in (1, 2):
                    l.ponto(x0 + dx, y, 3 + dz, ped)
                for y in (3, 4):
                    l.ponto(x0 + dx, y, 3 + dz, tij)
        for dx in range(-1, 3):                              # capitel: anel de lajes + bloco central
            for dz in range(-1, 3):
                x, z = x0 + dx, 3 + dz
                if l.dentro(x, z):
                    l.ponto(x, 5, z, "stone_bricks" if (0 <= dx < 2 and 0 <= dz < 2) else laj("stone_brick"))
        for dx in range(2):
            for dz in range(2):
                l.ponto(x0 + dx, 6, 3 + dz, laj("stone_brick"))
    l.ponto(1, 7, 3, lanterna(False))
    l.ponto(18, 7, 3, lanterna(False))
    for xa in (2, 8, 14):
        for x in range(xa, xa + 4):
            l.ponto(x, 1, 4, ped)
            l.ponto(x, 2, 4, tij)
            l.ponto(x, 3, 4, tij)
            for z in (3, 4, 5):
                l.ponto(x, 4, z, laj("stone_brick"))
    for x in (9, 10):                                       # azulejo no painel central
        for y in (2, 3):
            l.ponto(x, y, 4, "blue_terracotta" if (x + y) % 2 else "white_terracotta")
    A.arbusto_fofo(l, 3, 6, "azalea_leaves_flowered", 1, 2)
    A.arbusto_fofo(l, 9, 6, "azalea_leaves", 1, 1)
    arvore(l, 15, 6, "betula")
    A.tufos(l, 0, 5, 19, 7, 0.18, 0.06)


@estrutura("ARCH_002", "Muro de reboco com cobertura de telha", "Muro", "MODULAR", (22, 8),
           desc="Muro de dois blocos de espessura pintado de creme, com barra laranja no pé, pilastras de calcita e capa em duas águas de escadas de tijolo "
                "(cobertura de telha). No meio, uma portinhola de serviço azul com verga e lanterna de parede; uma buganvília de azaleia florida "
                "escorre por cima do muro com trepadeiras pendendo para a calçada.",
           finalidade="Muro de fundo e lateral de lote: fechamento opaco, de baixa manutenção, com porta de serviço para o lixo e para o jardineiro.",
           sensacao="Verão de subúrbio, muro caiado e flores caindo na calçada.", local="Divisas laterais e de fundo; ruas de quarteirão fechado.",
           placa=("Muro de reboco", "com telhinha", "Portinha azul"))
def arch_002(l):
    l.placa_x = 4
    calcada(l, 0, 2, semente=8)
    rb = p_reboco(21, "creme")
    for x in range(22):
        for z in (4, 5):
            l.ponto(x, 1, z, "orange_terracotta")
            l.ponto(x, 2, z, rb)
            l.ponto(x, 3, z, rb)
        l.ponto(x, 4, 4, esc("brick", S))
        l.ponto(x, 4, 5, esc("brick", N))
    for x in (0, 7, 14, 21):                                   # pilastras de calcita avançando para a rua
        for y in (1, 2, 3):
            l.ponto(x, y, 3, "calcite" if y > 1 else "orange_terracotta")
            l.ponto(x, y, 4, "calcite" if y > 1 else "orange_terracotta")
            l.ponto(x, y, 5, "calcite" if y > 1 else "orange_terracotta")
        l.ponto(x, 4, 3, esc("brick", S))
        l.ponto(x, 4, 4, "brick_block")
        l.ponto(x, 4, 5, esc("brick", N))
    for x in (10, 11):                                          # portinha de serviço: vão atravessa os 2 blocos de espessura
        pass
    x = 10
    l.ponto(x, 1, 5, "air"); l.ponto(x, 2, 5, "air")
    l.ponto(x, 1, 3, "stone_brick_slab")
    A.porta_n(l, x, 1, 4, "birch")
    l.ponto(x, 3, 4, "light_blue_terracotta")
    for dx in (-1, 1):
        for y in (1, 2, 3):
            l.ponto(x + dx, y, 4, "light_blue_terracotta" if y < 3 else "calcite")
            l.ponto(x + dx, y, 5, "light_blue_terracotta" if y < 3 else "calcite")
    l.ponto(x, 4, 4, "brick_block")
    l.ponto(x, 4, 5, "brick_block")
    l.ponto(12, 2, 3, lanterna(False)) if l.vazio(12, 1, 3) else None
    l.ponto(12, 3, 3, lanterna(False))
    for x in range(3, 19):                                      # buganvília por cima do muro
        for z in (4, 5):
            if l.rnd.random() < 0.55:
                l.ponto(x, 5, z, folha("azalea_leaves_flowered"))
    for x in (4, 5, 8, 13, 16):
        A.trepadeira(l, x, 4, 3, S, 2)
    for x in range(3, 19):
        if l.rnd.random() < 0.35 and l.n(x, 5, 4) != "air":
            l.ponto(x, 6, 4, folha("azalea_leaves_flowered"))
    A.tufos(l, 0, 6, 21, 7, 0.2, 0.05)
    A.arbusto_fofo(l, 17, 7, "azalea_leaves_flowered", 1, 2)


@estrutura("ARCH_003", "Muro de pedra seca com passadiço", "Muro", "MODULAR", (20, 9),
           desc="Muro de pedra empilhada sem argamassa, mais largo no pé (3 blocos) que no topo, de cobblestone, pedra musgosa, andesito e tufo com altura "
                "irregular entre 2 e 4 blocos. No meio, um passadiço de degraus de pedra permite passar por cima. Musgo, samambaias e grama brotam no topo.",
           finalidade="Divisa rural ou de chácara dentro do bairro: separa o lote sem cercar, e deixa os caminhos de gente e de gato passarem.",
           sensacao="Calma de campo antigo; o tempo se acumulando nas pedras.", local="Lotes de esquina, praças e trilhas.",
           placa=("Muro de pedra", "seca c/ degrau", "Passadico"))
def arch_003(l):
    l.placa_x = 2
    calcada(l, 0, 1, semente=15)
    rocha = p_rocha(31)
    rnd = l.rnd
    alt = [3, 3, 4, 4, 3, 3, 2, 2, 2, 2, 2, 2, 2, 3, 3, 4, 4, 3, 3, 3]
    for x in range(20):
        h = alt[x]
        lim = 9 <= x <= 11
        for y in range(1, h + 1):
            larg = 3 if y == 1 else (2 if y <= 3 else 1)
            for z in range(3, 6):
                dentro_ = (z - 3) < larg + (0 if y > 1 else 0)
                if y == 1 or (y <= 3 and z >= 4) or (y >= 4 and z == 4):
                    if y >= 2 and z == 3 and rnd.random() < 0.5 and y == 2:
                        l.ponto(x, y, z, rocha)
                    elif y >= 2 and z == 3:
                        continue
                    else:
                        l.ponto(x, y, z, rocha)
        topo = h
        if not lim:
            l.ponto(x, topo + 1, 4, "moss_block" if rnd.random() < 0.5 else "grass_block") if h < 4 or True else None
    for x in range(20):
        t = alt[x]
        if not (9 <= x <= 11) and l.n(x, t + 1, 4) in ("moss_block", "grass_block"):
            r = rnd.random()
            if r < 0.5:
                l.ponto(x, t + 2, 4, M + rnd.choice(["fern", "short_grass", "dandelion", "oxeye_daisy"]))
    for x in (9, 10, 11):                                       # passadiço: rebaixa o muro e põe degraus dos dois lados
        for y in range(2, 6):
            for z in range(3, 6):
                l.ponto(x, y, z, "air")
        for z in (3, 4, 5):
            l.ponto(x, 1, z, "stone")
        l.ponto(x, 1, 4, "cobblestone")
        l.ponto(x, 2, 3, esc("stone", S))
        l.ponto(x, 2, 5, esc("stone", N))
        l.ponto(x, 1, 2, esc("stone", S))
        l.ponto(x, 1, 6, esc("stone", N))
        l.ponto(x, 2, 4, laj("stone_brick"))
    for x in (8, 12):
        l.ponto(x, 5, 4, "air")
    arvore(l, 3, 7, "carvalho")
    A.tufos(l, 0, 6, 19, 8, 0.3, 0.05, 0.4)
    A.arbusto_fofo(l, 16, 7, "oak_leaves", 1, 1)


@estrutura("ARCH_004", "Muro de cobogó", "Muro", "MODULAR", (20, 8),
           desc="Muro de elementos vazados (cobogós) em terracota, em três painéis de 4 por 3 blocos com buracos em xadrez, entre pilares de calcita e viga "
                "superior. Sob cada painel corre um barrado maciço de terracota escura. Deixa a brisa e a luz passarem: por trás aparecem folhagens e uma "
                "palmeira-ráfia de azaleias.",
           finalidade="Divisa moderna e ventilada, para quintais e áreas de serviço; protege sem bloquear a luz.",
           sensacao="Modernismo tropical de meados do século; luz recortada no chão ao fim da tarde.", local="Fachadas de casas modernistas, quintais e áreas de lazer.",
           placa=("Muro cobogo", "terracota", "3 paineis"))
def arch_004(l):
    l.placa_x = 3
    calcada(l, 0, 2, semente=21)
    cal = "calcite"
    for x0 in (0, 6, 12, 18):
        for dx in range(2):
            for y in range(1, 6):
                l.ponto(x0 + dx, y, 4, cal)
                l.ponto(x0 + dx, y, 5, cal)
        l.ponto(x0, 6, 4, laj("stone_brick"))
    cores = ["orange_terracotta", "white_terracotta", "pink_terracotta"]
    for i, xa in enumerate((2, 8, 14)):
        c = cores[i]
        for x in range(xa, xa + 4):
            l.ponto(x, 1, 4, "brown_terracotta")
            l.ponto(x, 5, 4, cal)
            for y in (2, 3, 4):
                if (x + y + i) % 2 == 0:
                    l.ponto(x, y, 4, c)
                elif i == 1 and y == 3:
                    l.ponto(x, y, 4, c)
        for x in range(xa, xa + 4):
            l.ponto(x, 6, 4, laj("stone_brick"))
    for x in range(0, 20):
        l.ponto(x, 6, 4, laj("stone_brick")) if l.vazio(x, 6, 4) else None
    for x in (3, 9, 15):
        A.arbusto_fofo(l, x, 6, "azalea_leaves", 1, 2)
    for x in range(0, 20):
        for z in (6, 7):
            if l.rnd.random() < 0.3:
                l.ponto(x, 1, z, M + l.rnd.choice(["fern", "short_grass", "large_fern"]) if False else M + "fern")
    for x in (5, 17):
        l.ponto(x, 1, 7, (M + "large_fern", {"upper_block_bit": False}))
        l.ponto(x, 2, 7, (M + "large_fern", {"upper_block_bit": True}))
    l.ponto(1, 7, 4, lanterna(False)) if False else None
