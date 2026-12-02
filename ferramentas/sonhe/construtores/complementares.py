"""10 — ELEMENTOS COMPLEMENTARES (AUX_001 … AUX_015): peças de quintal e de fundo de lote, sobre grama.
Mesma escala das peças pequenas (1 bloco = 1 m). Sem entidades, sem blocos de conteúdo."""
from ..registro import estrutura
from ..apoio_pecas import *  # noqa: F401,F403
from ..apoio_pecas import M, L, O, S, N, esc, laj, tronco, lanterna, pal, B, folha, forma_n, disco
from ..plantas import grama_alta


def _mato(l, x1, z1, x2, z2, dens=0.35):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if l.dentro(x, z) and l.vazio(x, 1, z) and l.n(x, 0, z) == "grass_block" and l.rnd.random() < dens:
                grama_alta(l, x, z)


# ================================================================================================================= AUX_001
@estrutura("AUX_001", "Varal de quintal", "Varal", "INDIVIDUAL", (14, 9),
           desc="Varal de duas hastes de abeto de 4 blocos de altura, uma corrente esticada entre elas e três lençóis de vidraça branca pendurados, todos do mesmo "
                "tamanho e com um bloco de vão entre si. No chão, uma cesta de roupa. O capim ao redor foi cortado com tesoura.",
           finalidade="Peça de quintal que dá cara de casa habitada a um lote.",
           sensacao="Tarde de sol, roupa branca parada; o vento já foi embora.",
           local="Fundo de casa, ao lado de muro ou de cerca.",
           placa=("Varal", "3 lencois", "Todos brancos"), estranheza=1)
def aux_001(l):
    l.placa_x = 1
    for x in (2, 11):
        col(l, x, 4, 1, 4, "spruce_fence")
        l.ponto(x, 5, 4, lj("spruce_planks"))
    for x in range(3, 11):
        l.ponto(x, 4, 4, (M + "iron_chain", {"pillar_axis": "x"}))
    for x0 in (3, 6, 9):                               # três lençóis: 2 de largura, 2 de altura, com 1 de vão
        for x in (x0, x0 + 1):
            for y in (2, 3):
                l.ponto(x, y, 4, "white_stained_glass_pane")
    l.ponto(5, 1, 7, (M + "barrel", {"facing_direction": 1, "open_bit": False}))
    gramado(l, 1, 1, 12, 7, 0.10, 0.04)


# ================================================================================================================= AUX_002
@estrutura("AUX_002", "Balanço de quintal", "Brinquedo", "INDIVIDUAL", (14, 10),
           desc="Pórtico de balanço de cercas de abeto, 8 blocos de largura e 4 de altura, com duas pernas por lado e viga de topo. "
                "Dois assentos de laje de abeto pendem de duas correntes cada, a 0,5 m do chão, sobre uma faixa de areia delimitada por tábuas. Joelhos ralados, cheiro de grama.",
           finalidade="Brinquedo clássico de quintal; ponto de brincadeira para um lote com crianças.",
           sensacao="Infância de fim de tarde: o balanço ainda está se mexendo, só um pouco.",
           local="Fundo ou lateral de casa, em grama aberta.",
           placa=("Balanco", "2 assentos", "Cerca e elo"))
def aux_002(l):
    l.placa_x = 1
    for x in range(3, 11):
        for z in range(3, 8):
            l.ponto(x, 0, z, "sand")
    for x in range(2, 12):
        for z in (2, 8):
            l.ponto(x, 1, z, lj("spruce_planks"))
    for z in range(2, 9):
        for x in (2, 11):
            if l.vazio(x, 1, z):
                l.ponto(x, 1, z, lj("spruce_planks"))
    for x in (3, 10):                                    # duas pernas por lado, travessa de cerca no alto
        for z in (3, 7):
            col(l, x, z, 1, 4, "spruce_fence")
        for z in (4, 5, 6):
            l.ponto(x, 4, z, "spruce_fence")
    for x in range(4, 10):                               # viga principal de cerca, ligando as duas travessas
        l.ponto(x, 4, 5, "spruce_fence")
    for x0 in (4, 7):                                     # dois assentos de 2 blocos, cada um pendurado por 2 correntes
        for x in (x0, x0 + 1):
            for y in (2, 3):
                l.ponto(x, y, 5, (M + "iron_chain", {"pillar_axis": "y"}))
            l.ponto(x, 1, 5, lj("spruce_planks", True))
    gramado(l, 1, 1, 12, 9, 0.12, 0.04)


# ================================================================================================================= AUX_003
@estrutura("AUX_003", "Casinha de cachorro", "Casinha", "INDIVIDUAL", (10, 9),
           desc="Casinha de tábuas de abeto de 3 por 3 blocos com paredes de 2 de altura, porta baixa de 1 bloco, telhado em pirâmide de escadas e lajes de carvalho escuro e "
                "cama de lã vermelha dentro. Na frente, uma tigela de tijolo do Nether sobre um quadrado de pedrisco. O chão em volta foi pisado.",
           finalidade="Peça de quintal; marca onde mora o bicho da casa.",
           sensacao="Mundo pequeno, quente e seco: cabe um sono ali dentro.",
           local="Lado da varanda ou fundo do quintal.",
           placa=("Casinha", "Abeto e telha", "Cama vermelha"))
def aux_003(l):
    l.placa_x = 1
    for x in (4, 5, 6):
        for z in (2, 3):
            l.ponto(x, 0, z, pal([("gravel", 3), ("coarse_dirt", 2), ("cobblestone", 1)], 2))
    x0, z0 = 3, 4
    for x in range(x0, x0 + 3):
        for z in range(z0, z0 + 3):
            for y in (1, 2):
                if (x, z) != (x0 + 1, z0 + 1):
                    l.ponto(x, y, z, "spruce_planks")
    l.ponto(x0 + 1, 1, z0, "air")                        # porta baixa no meio da frente (1 bloco)
    l.ponto(x0 + 1, 1, z0 + 1, M + "red_carpet")
    cx, cz = x0 + 1, z0 + 1                              # telhado em pirâmide com beiral de meio bloco
    for dx in (-2, -1, 0, 1, 2):
        for dz in (-2, -1, 0, 1, 2):
            if max(abs(dx), abs(dz)) == 2:
                l.ponto(cx + dx, 3, cz + dz, lj("dark_oak_planks"))
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            if (dx, dz) == (0, 0):
                l.ponto(cx, 3, cz, "dark_oak_planks")
            elif dx == 0:
                l.ponto(cx, 3, cz + dz, es("dark_oak_planks", S if dz < 0 else N))
            elif dz == 0:
                l.ponto(cx + dx, 3, cz, es("dark_oak_planks", L if dx < 0 else O))
            else:
                l.ponto(cx + dx, 3, cz + dz, lj("dark_oak_planks"))
    l.ponto(cx, 4, cz, lj("dark_oak_planks"))
    l.ponto(6, 1, 3, lj("red_nether_brick"))             # tigela
    gramado(l, 1, 1, 9, 8, 0.12, 0.03)


# ================================================================================================================= AUX_004
@estrutura("AUX_004", "Caixa d'água elevada", "Caixa d'água", "INDIVIDUAL", (11, 11),
           desc="Torre de caixa d'água com quatro pernas de parede de tijolo de pedra e travamento em cruz, plataforma de laje de pedra lisa e reservatório cilíndrico de "
                "concreto branco com uma faixa azul-clara, tampa em pirâmide e para-raios. Escada de mão encostada na perna da frente.",
           finalidade="Marco vertical do bairro: do alto de qualquer rua se vê onde a água fica guardada.",
           sensacao="Calma de quintal grande; o reservatório está sempre ali, no mesmo lugar.",
           local="Fundo de quarteirão, perto de instituição ou de quadra.",
           placa=("Caixa d'agua", "Torre elevada", "Escada de mao"))
def aux_004(l):
    l.placa_x = 1
    pernas = ((3, 3), (7, 3), (3, 7), (7, 7))
    for (x, z) in pernas:
        col(l, x, z, 1, 5, "stone_brick_wall")
    for y in (3, 5):                                      # travamento em cruz
        for (a, b) in (((3, 3), (7, 3)), ((3, 7), (7, 7))):
            for x in range(a[0], b[0] + 1):
                l.ponto(x, y, a[1], "stone_brick_wall")
        for (a, b) in (((3, 3), (3, 7)), ((7, 3), (7, 7))):
            for z in range(a[1], b[1] + 1):
                l.ponto(a[0], y, z, "stone_brick_wall")
    for x in range(3, 8):                                 # plataforma
        for z in range(3, 8):
            l.ponto(x, 6, z, lj("smooth_stone"))
    for r, y in ((0, 7), (1, 8), (2, 9)):
        for x in range(3, 8):
            for z in range(3, 8):
                d = ((x - 5) ** 2 + (z - 5) ** 2) ** 0.5
                if d <= 2.45:
                    l.ponto(x, y, z, "white_concrete" if y != 8 else "light_blue_concrete")
    for x in range(4, 7):
        for z in range(4, 7):
            l.ponto(x, 10, z, "white_concrete")
    l.ponto(5, 11, 5, (M + "lightning_rod", {"facing_direction": 1, "powered_bit": False}))
    for y in range(1, 7):
        l.ponto(3, y, 2, (M + "ladder", {"facing_direction": 2}))
    gramado(l, 1, 1, 9, 9, 0.10, 0.03)
