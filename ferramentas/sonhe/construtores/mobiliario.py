"""08 — MOBILIÁRIO URBANO (FURN_001 … FURN_025): peças pequenas da calçada e da praça, sobre pedestal de pavimento.
Escala: 1 bloco = 1 m. Banco 0,5 m de assento, orelhão com concha de 3 m, nada de blocos de conteúdo (baú, barril aberto).
Fixa o vocabulário das peças pequenas: pedestal + meio-fio, ferro escuro (blackstone), madeira de abeto, uma cor viva por peça."""
from ..registro import estrutura
from ..apoio_pecas import *  # noqa: F401,F403
from ..apoio_pecas import M, L, O, S, N, esc, laj, tronco, lanterna, pal, B, folha, forma_n, disco

FERRO = "polished_blackstone_wall"


# ================================================================================================================= FURN_001
@estrutura("FURN_001", "Banco de praça de ripas", "Banco", "INDIVIDUAL", (9, 8),
           desc="Banco de praça de ripas de abeto e carvalho escuro, com laterais de ferro (blackstone polido) que servem de apoio de braço e de pé. O assento "
                "é de duas ripas de profundidade, a 0,5 m do chão; o encosto tem duas ripas de tons diferentes e dois montantes de ferro nas pontas. "
                "Fica sobre um retângulo de lajota com meio-fio, de frente para o norte.",
           finalidade="Peça-base de descanso para praças, calçadas largas e pontos de espera.",
           sensacao="Intervalo de domingo à tarde: alguém acabou de levantar e o banco ainda está morno.",
           local="Praças, beira de calçada larga, ao lado de postes e árvores.",
           placa=("Banco ripado", "Abeto e ferro", "Para 3 pessoas"))
def furn_001(l):
    l.placa_x = 1
    pedestal(l, "lajota", 1, 1, 7, 6, meio_fio="stone_bricks")
    for x in (2, 6):                                   # laterais de ferro: apoio de braço e pé
        for z in (3, 4, 5):
            l.ponto(x, 1, z, FERRO)
        l.ponto(x, 2, 5, lj("polished_blackstone"))     # topo do montante do encosto
    for x in (3, 4, 5):
        l.ponto(x, 1, 3, lj("spruce_planks"))           # assento: duas ripas
        l.ponto(x, 1, 4, lj("spruce_planks"))
        l.ponto(x, 1, 5, lj("spruce_planks", True))     # ripa baixa do encosto
        l.ponto(x, 2, 5, lj("dark_oak_planks"))         # ripa alta do encosto
    arbusto(l, 7, 7, "azalea_leaves", 1, 0)


# ================================================================================================================= FURN_002
@estrutura("FURN_002", "Ponto de ônibus coberto", "Abrigo", "INDIVIDUAL", (14, 9),
           desc="Abrigo de ponto de ônibus de 7 por 5 blocos: quatro postes de ferro, telhado plano de laje de pedra lisa, fundo de vidraça sobre murinho de "
                "andesito polido e um banco de abeto com apoio de ferro nas pontas. Uma lanterna pende do teto. Ao lado, a haste da placa com o disco "
                "azul do ponto, a 3 m do chão.",
           finalidade="Marca o ponto onde se espera o ônibus e dá abrigo de sol e chuva.",
           sensacao="Espera calma: o ônibus não vem, mas também ninguém tem pressa.",
           local="Beira de rua, junto da calçada; de frente para a pista (norte).",
           placa=("Ponto de onibus", "Abrigo coberto", "Banco, lampiao"))
def furn_002(l):
    l.placa_x = 1
    pedestal(l, "concreto", 1, 1, 12, 7, meio_fio="smooth_stone")
    for x in (3, 9):
        for z in (3, 6):
            col(l, x, z, 1, 3, FERRO)
    for x in range(2, 11):                              # telhado plano com beiral de meio bloco
        for z in range(2, 8):
            l.ponto(x, 4, z, lj("smooth_stone"))
    for x in range(4, 9):                               # fundo: murinho + vidraça
        l.ponto(x, 1, 6, "polished_andesite")
        l.ponto(x, 2, 6, "glass_pane")
        l.ponto(x, 3, 6, "glass_pane")
    for x in range(4, 9):                               # banco
        l.ponto(x, 1, 5, lj("spruce_planks"))
    for x in (4, 8):
        l.ponto(x, 1, 5, FERRO)
    l.ponto(6, 3, 4, lanterna(True))
    col(l, 11, 2, 1, 2, FERRO)                          # haste da placa
    l.caixa(10, 3, 2, 12, 5, 2, "blue_concrete")                # placa quadrada azul 3x3 no alto da haste
    l.ponto(11, 4, 2, "white_concrete")


# ================================================================================================================= FURN_003
@estrutura("FURN_003", "Telefone público (orelhão)", "Telefone", "INDIVIDUAL", (9, 8),
           desc="Orelhão: concha de arenito vermelho liso de 3 por 3 blocos sobre uma haste fina de ferro, aberta para a frente, com tampa abaulada de "
                "lajes. Dentro, o aparelho cinza apoiado numa prateleira, e uma lanterna pendurada acende o vão à noite. Base de concreto com meio-fio.",
           finalidade="Peça de memória do bairro: a cabine aberta onde se ligava a cobrar.",
           sensacao="Nostalgia silenciosa: ninguém mais usa, mas a luz continua ligada.",
           local="Esquina de calçada larga, junto de ponto de ônibus ou praça.",
           placa=("Orelhao", "Concha vermelha", "Luz acesa"))
def furn_003(l):
    l.placa_x = 1
    pedestal(l, "concreto", 1, 1, 7, 6, meio_fio="smooth_stone")
    col(l, 4, 4, 1, 2, FERRO)                           # haste
    for x in (3, 4, 5):
        for z in (3, 4, 5):
            l.ponto(x, 3, z, "smooth_red_sandstone")    # piso da concha
            if (x, z) != (4, 4):
                l.ponto(x, 4, z, "smooth_red_sandstone")
    l.ponto(4, 3, 4, "black_concrete")                  # corpo do aparelho
    l.ponto(4, 4, 4, "gray_concrete")                   # fone
    l.ponto(4, 4, 3, "air")                             # vão da frente
    l.ponto(4, 3, 3, lj("polished_andesite", True))     # prateleira
    l.ponto(4, 4, 3, lanterna(True))
    for dx in (-1, 0, 1):                               # tampa abaulada: anel de lajes e miolo mais alto
        for dz in (-1, 0, 1):
            if (dx, dz) == (0, 0):
                l.ponto(4, 5, 4, "smooth_red_sandstone")
            else:
                l.ponto(4 + dx, 5, 4 + dz, lj("smooth_red_sandstone"))


# ================================================================================================================= FURN_004
@estrutura("FURN_004", "Caixa de correio de rua", "Correio", "INDIVIDUAL", (9, 7),
           desc="Pilar de correio azul de 2 por 2 blocos e 3 de altura, com a boca escura da carta num dos blocos da frente, uma etiqueta branca ao lado e "
                "uma faixa azul-clara embaixo. Tampa de laje de pedra lisa e pequeno plinto de laje de tijolo de pedra em volta.",
           finalidade="Ponto de coleta de correspondência na calçada, referência de endereço no bairro.",
           sensacao="Cartas que ainda chegam: o hábito de escrever, sem pressa de ser lida.",
           local="Cantos de calçada, perto de praça e comércio.",
           placa=("Correio", "Pilar azul", "Coleta carta"))
def furn_004(l):
    l.placa_x = 1
    pedestal(l, "lajota", 1, 1, 7, 5, meio_fio="stone_bricks")
    for x in (3, 4):
        for z in (3, 4):
            l.ponto(x, 1, z, lj("stone_bricks"))
    l.caixa(3, 2, 3, 4, 4, 4, "blue_concrete")
    l.ponto(3, 3, 3, "black_concrete")                    # boca da carta
    l.ponto(4, 3, 3, "white_concrete")                    # etiqueta
    for x in (3, 4):
        l.ponto(x, 2, 3, "light_blue_concrete")           # faixa clara embaixo
    for x in (3, 4):
        for z in (3, 4):
            l.ponto(x, 5, z, lj("smooth_stone"))
    arbusto(l, 6, 4, "azalea_leaves", 1, 0)


# ================================================================================================================= FURN_005
@estrutura("FURN_005", "Bebedouro de coluna", "Bebedouro", "INDIVIDUAL", (9, 8),
           desc="Coluna baixa de andesito polido sobre plinto de laje de tijolo de pedra, com uma bacia de ferro cheia d'água no topo, à altura do peito. "
                "Na frente, rente ao chão, uma segunda bacia pequena para bichos. Pavimento de pedra clara com meio-fio.",
           finalidade="Água para quem passa e para os bichos; ponto de pausa de praça.",
           sensacao="Verão calmo: o pequeno ruído de água que não se vê correr.",
           local="Praças, entrada de parque, junto de bancos e árvores.",
           placa=("Bebedouro", "Coluna de pedra", "Agua e bacia"))
def furn_005(l):
    l.placa_x = 1
    pedestal(l, "pedra", 1, 1, 7, 6, meio_fio="stone_bricks")
    for x in (3, 4, 5):
        for z in (3, 4, 5):
            l.ponto(x, 1, z, lj("stone_bricks"))
    l.ponto(4, 2, 4, "polished_andesite")                # coluna de 1 bloco sobre o plinto
    l.ponto(4, 3, 4, (M + "cauldron", {"cauldron_liquid": "water", "fill_level": 6}))
    l.ponto(4, 1, 2, (M + "cauldron", {"cauldron_liquid": "water", "fill_level": 3}))


# ================================================================================================================= FURN_006
@estrutura("FURN_006", "Lixeira dupla de calçada", "Lixeira", "INDIVIDUAL", (9, 7),
           desc="Duas lixeiras de calçada lado a lado, de ferro, com tampa de alçapão de ferro, encostadas em dois painéis de fundo: um cinza (comum) e um azul "
                "(reciclável). Fica ao lado de uma pequena touceira de arbustos.",
           finalidade="Peça de limpeza urbana que completa a calçada e o ponto de ônibus.",
           sensacao="Rua limpa de bairro: cuidado discreto, ninguém vê quem cuida.",
           local="Esquinas, praças, ao lado de bancos e pontos de ônibus.",
           placa=("Lixeira", "Comum e azul", "Tampa de ferro"))
def furn_006(l):
    l.placa_x = 1
    pedestal(l, "concreto", 1, 1, 7, 5, meio_fio="smooth_stone")
    for x in (3, 5):                                      # duas lixeiras: comum e reciclável
        l.ponto(x, 1, 3, (M + "cauldron", {"cauldron_liquid": "water", "fill_level": 0}))
        l.ponto(x, 2, 3, (M + "iron_trapdoor", {"direction": 0, "open_bit": False, "upside_down_bit": False}))
    for y in (1, 2):                                      # painéis de fundo
        l.ponto(3, y, 4, "gray_concrete")
        l.ponto(5, y, 4, "blue_concrete")
    arbusto(l, 7, 4, "azalea_leaves", 1, 0)
