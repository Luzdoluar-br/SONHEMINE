"""09 — VEGETAÇÃO (VEG_001 … VEG_035): árvores e canteiros com personalidade própria, uma silhueta por peça.
Cada árvore é desenhada à mão por camadas (não pelo gerador genérico `plantas.arvore`), com copa de raio diferente em cada altura:
dá para reconhecer a espécie pela forma, de longe. Folhas sempre persistentes (via `folha`). Pétalas caídas no chão são tapetes de lã."""
import math

from ..registro import estrutura
from ..apoio_pecas import *  # noqa: F401,F403
from ..apoio_pecas import M, L, O, S, N, esc, laj, tronco, pal, B, folha
from ..plantas import _folhas, RAIZ, OPOSTO_D, grama_alta


def _camada(l, cx, cy, cz, r, nome, ruido=0.35, solto=0.04):
    """Disco de folhas de raio r (com ruído) na altura cy, centrado em (cx, cz)."""
    pts = []
    for x in range(int(cx - r - 2), int(cx + r + 3)):
        for z in range(int(cz - r - 2), int(cz + r + 3)):
            if math.hypot(x - cx, z - cz) <= r + l.rnd.uniform(-ruido, ruido):
                pts.append((x, cy, z))
    _folhas(l, pts, nome, l.rnd, solto)


def _tronco(l, x, z, h, log, grosso=False):
    for y in range(1, h + 1):
        l.ponto(x, y, z, tronco(log, "y"))
        if grosso:
            for dx, dz in ((1, 0), (0, 1), (1, 1)):
                l.ponto(x + dx, y, z + dz, tronco(log, "y"))


def _raizes(l, celulas, log, p=0.6):
    """Escadas rentes ao chão em volta do tronco (todas as células vizinhas às do tronco), subindo em direção a ele."""
    tronco_cel = set(celulas)
    for (x, z) in celulas:
        for d, (dx, dz) in {L: (1, 0), O: (-1, 0), S: (0, 1), N: (0, -1)}.items():
            q = (x + dx, z + dz)
            if q in tronco_cel or not l.dentro(*q) or l.n(q[0], 1, q[1]) != "air" or l.rnd.random() > p:
                continue
            l.ponto(q[0], 1, q[1], (M + RAIZ[log], {"weirdo_direction": OPOSTO_D[d], "upside_down_bit": False}))


def _petalas(l, cx, cz, r, nome, dens=0.55):
    """Tapetes de pétalas caídas, mais densos perto do tronco."""
    for x in range(int(cx - r), int(cx + r + 1)):
        for z in range(int(cz - r), int(cz + r + 1)):
            d = math.hypot(x - cx, z - cz)
            if d <= r and l.dentro(x, z) and l.vazio(x, 1, z) and l.n(x, 0, z) not in ("air",) and l.rnd.random() < dens * (1 - d / (r + 0.5)):
                l.ponto(x, 1, z, nome)


# ================================================================================================================= VEG_001
@estrutura("VEG_001", "Carvalho de rua", "Árvore", "INDIVIDUAL", (15, 15),
           desc="Carvalho velho de tronco grosso de 2 por 2 blocos, raízes de escada rentes ao chão e copa larga de 11 blocos em cinco camadas, mais cheia em cima do que "
                "embaixo. O pé fica numa cova quadrada de terra e musgo com borda de laje, no meio de calçada de pedra clara. Dois galhos grossos saem do tronco.",
           finalidade="Árvore de sombra de rua: a peça que dá escala e frescor a uma calçada ou a uma esquina.",
           sensacao="Sombra funda e fresca; a árvore está ali desde antes das casas.",
           local="Calçada larga, esquina, em frente a casas e comércios.",
           placa=("Carvalho", "Tronco duplo", "Sombra larga"))
def veg_001(l):
    l.placa_x = 1
    pedestal(l, "pedra", 1, 1, 13, 13, meio_fio="stone_bricks")
    for x in range(6, 10):
        for z in range(6, 10):
            l.ponto(x, 0, z, pal([("coarse_dirt", 3), ("moss_block", 2), ("podzol", 1)], 5))
    for x in range(5, 11):
        for z in range(5, 11):
            if (x in (5, 10) or z in (5, 10)) and not (x in (5, 10) and z in (5, 10)):
                l.ponto(x, 0, z, "stone_bricks")
    _tronco(l, 7, 7, 5, "oak_log", grosso=True)
    l.ponto(9, 5, 7, tronco("oak_log", "x"))              # galhos
    l.ponto(10, 5, 7, tronco("oak_log", "x"))
    l.ponto(6, 6, 8, tronco("oak_log", "x"))
    l.ponto(5, 6, 8, tronco("oak_log", "x"))
    for y, r in ((6, 3.6), (7, 4.9), (8, 5.3), (9, 4.8), (10, 3.6), (11, 2.0)):
        _camada(l, 7.5, y, 7.5, r, "oak_leaves")
    _raizes(l, [(7, 7), (8, 7), (7, 8), (8, 8)], "oak_log", 0.6)


# ================================================================================================================= VEG_002
@estrutura("VEG_002", "Ipê amarelo", "Árvore", "INDIVIDUAL", (13, 13),
           desc="Ipê florido de tronco reto de pedra-parda e copa em guarda-chuva dourada, larga em cima (9 blocos) e com um pé alto e limpo de 6 blocos. As pétalas amarelas "
                "caídas formam um tapete no pavimento em volta do tronco, mais denso perto do pé. Calçada de pedra clara e meio-fio de lajota.",
           finalidade="Árvore de rua de floração marcante; cor vibrante que dá identidade a um quarteirão.",
           sensacao="Agosto: tudo ficou dourado de repente e ninguém reparou onde.",
           local="Calçadas largas, praças, divisa entre ruas.",
           placa=("Ipe amarelo", "Copa dourada", "Petalas no chao"))
def veg_002(l):
    l.placa_x = 1
    pedestal(l, "lajota", 1, 1, 11, 11, meio_fio="smooth_stone")
    _tronco(l, 6, 6, 6, "jungle_log")
    l.ponto(5, 6, 6, tronco("jungle_log", "x"))           # dois garfos no alto
    l.ponto(7, 6, 6, tronco("jungle_log", "x"))
    l.ponto(5, 7, 6, tronco("jungle_log", "y"))
    l.ponto(7, 7, 6, tronco("jungle_log", "y"))
    for y, r in ((7, 2.0), (8, 3.6), (9, 4.5), (10, 4.3), (11, 3.2), (12, 1.6)):
        _camada(l, 6, y, 6, r, "yellow_poplar_leaves", 0.4, 0.07)
    _petalas(l, 6, 6, 4.8, "yellow_carpet", 0.8)


# ================================================================================================================= VEG_003
@estrutura("VEG_003", "Ipê rosa", "Árvore", "INDIVIDUAL", (13, 13),
           desc="Ipê rosa alto e esbelto: tronco reto de 8 blocos de cerejeira e copa oval estreita que sobe até 14 blocos, com o miolo mais largo no meio e a ponta fina. "
                "Pétalas rosa pelo chão, em tapetes e em montinhos de flor. Calçada de tijolo vermelho com meio-fio de pedra.",
           finalidade="Árvore de rua alta e delicada; vista de longe, é um pincel rosa contra o céu.",
           sensacao="Primavera longa de quarto de criança: o rosa que não machuca.",
           local="Calçadas estreitas, em fileira, em frente a fachadas claras.",
           placa=("Ipe rosa", "Copa estreita", "Petalas rosa"))
def veg_003(l):
    l.placa_x = 1
    pedestal(l, "tijolo", 1, 1, 11, 11, meio_fio="smooth_stone")
    _tronco(l, 6, 6, 8, "cherry_log")
    for y, r in ((8, 1.5), (9, 2.3), (10, 2.9), (11, 3.1), (12, 2.9), (13, 2.2), (14, 1.2)):
        _camada(l, 6, y, 6, r, "cherry_leaves", 0.3, 0.06)
    _petalas(l, 6, 6, 4.3, "pink_carpet", 0.8)
    for _ in range(7):
        x, z = 6 + l.rnd.randint(-3, 3), 6 + l.rnd.randint(-3, 3)
        if l.dentro(x, z) and l.vazio(x, 1, z):
            l.ponto(x, 1, z, (M + "pink_petals", {"growth": l.rnd.randint(0, 3), "minecraft:cardinal_direction": "north"}))


# ================================================================================================================= VEG_004
@estrutura("VEG_004", "Cerejeira de calçada", "Árvore", "INDIVIDUAL", (15, 15),
           desc="Cerejeira de copa em camadas de pagode: um tronco torto de 5 blocos e três andares de folhagem rosa separados por vãos, cada um mais estreito que o de baixo. "
                "Em volta do pé, uma proteção baixa de cerca de cerejeira com um vão na frente. Pétalas rosa no chão e calçada de lajota.",
           finalidade="Árvore de calçada com silhueta própria, a mais fácil de reconhecer de longe pelos andares.",
           sensacao="Calma de fim de primavera; o vento deixa as pétalas pensarem antes de cair.",
           local="Calçadas, praças e jardins da frente das casas.",
           placa=("Cerejeira", "3 andares", "Cerca de pe"))
def veg_004(l):
    l.placa_x = 1
    pedestal(l, "lajota", 1, 1, 13, 13, meio_fio="smooth_stone")
    for y in range(1, 5):
        l.ponto(7, y, 7, tronco("cherry_log", "y"))
    l.ponto(8, 4, 7, tronco("cherry_log", "x"))
    l.ponto(8, 5, 7, tronco("cherry_log", "y"))
    l.ponto(9, 5, 7, tronco("cherry_log", "x"))
    l.ponto(9, 6, 7, tronco("cherry_log", "y"))
    for y, r, c in ((5, 3.6, (8, 7)), (7, 3.9, (8.5, 7)), (9, 2.6, (8.5, 7))):
        _camada(l, c[0], y, c[1], r, "cherry_leaves", 0.35, 0.10)
    for y, r, c in ((6, 2.2, (8.5, 7)), (8, 1.8, (8.5, 7))):
        _camada(l, c[0], y, c[1], r, "cherry_leaves", 0.3, 0.55)
    for x in range(5, 10):                                 # proteção de pé, com vão na frente (norte)
        for z in range(5, 10):
            if (x in (5, 9) or z in (5, 9)) and not (z == 5 and x in (6, 7, 8)):
                l.ponto(x, 1, z, M + "cherry_fence")
    _petalas(l, 7.5, 7.5, 5.2, "pink_carpet", 0.8)


# ================================================================================================================= VEG_005
@estrutura("VEG_005", "Mangueira de quintal", "Árvore", "INDIVIDUAL", (15, 15),
           desc="Mangueira de copa baixa e densa, em cúpula de 12 blocos, com um tronco curto e grosso de 2 por 2 blocos e galhos pesados que descem até a altura da cabeça. "
                "Ao pé, um toco de tronco descascado serve de banquinho e há um quadrado de terra pisada. Gramado de quintal em volta.",
           finalidade="Árvore de sombra de quintal, a que se escala e debaixo da qual se descansa.",
           sensacao="Tarde de sábado de alguém: a sombra é o único cômodo da casa que não tem porta.",
           local="Fundo de quintal, em lote grande, longe da rua.",
           placa=("Mangueira", "Copa baixa", "Toco de banco"))
def veg_005(l):
    l.placa_x = 1
    _tronco(l, 7, 7, 4, "jungle_log", grosso=True)
    l.ponto(6, 4, 7, tronco("jungle_log", "x"))
    l.ponto(5, 4, 7, tronco("jungle_log", "x"))
    l.ponto(9, 4, 8, tronco("jungle_log", "x"))
    l.ponto(10, 4, 8, tronco("jungle_log", "x"))
    l.ponto(7, 4, 9, tronco("jungle_log", "z"))
    l.ponto(7, 3, 10, tronco("jungle_log", "z"))
    for y, r in ((4, 5.2), (5, 6.0), (6, 6.2), (7, 5.6), (8, 4.2), (9, 2.4)):
        _camada(l, 7.5, y, 7.5, r, "jungle_leaves", 0.55, 0.05)
    for x in range(6, 10):
        for z in range(6, 10):
            if l.n(x, 0, z) == "grass_block":
                l.ponto(x, 0, z, pal([("coarse_dirt", 3), ("dirt", 1), ("podzol", 1)], 6))
    l.ponto(4, 1, 10, tronco("stripped_jungle_log", "y"))   # toco de banquinho
    _raizes(l, [(7, 7), (8, 7), (7, 8), (8, 8)], "jungle_log", 0.5)
    gramado(l, 1, 1, 13, 13, 0.14, 0.03)
