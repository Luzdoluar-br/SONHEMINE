"""01 — RESIDÊNCIAS, parte B (HOUSE_024 … HOUSE_045).

024-031 modernas · 032-035 casas de esquina · 036-039 sobrados e geminadas · 040-042 casas pequenas · 043-045 estilos muito distintos.
Os helpers próprios ficam em `ferramentas/sonhe/apoio_residencias_b.py`.
"""
from ..registro import estrutura
from ..casas import montar_casa
from .. import casa as C
from .. import mobilia as MB
from .. import paletas as PL
from .. import telhados as TL
from ..nucleo import M, L, O, S, N, esc, laj, tronco, lanterna, bloco_porta, cerca_nome, pal, B, folha, portao, VEC, OPOSTO
from ..plantas import arvore, arbusto, canteiro, gramado, cerca_viva, flor
from ..apoio_residencias_b import *          # noqa: F401,F403  (helpers próprios)

TABUA = pal(PL.PISOS["tabua"], 5)


# ================================================================================================ 024
@estrutura("HOUSE_024", "Casa cubo branco com balanço sobre a entrada", "Residência moderna", "COMPLETA", (32, 34),
           desc="Casa moderna de dois volumes brancos: o térreo comprido (garagem para um carro, sala, cozinha e escritório) e uma caixa superior "
                "deslocada para leste que avança três blocos sobre a porta e sobre o terraço, apoiada em pilares finos. Concreto branco, ripado de madeira "
                "escura no portão da garagem e no painel da entrada, vidro do piso ao teto com montantes pretos e janela de canto no quarto principal. "
                "Telhado plano com platibanda e tampa de laje; jardim limpo com pedras de passo.",
           finalidade="Casa contemporânea do trecho novo do bairro: mostra que o Subúrbio também tem lotes de arquitetura moderna.",
           sensacao="Limpeza, silêncio e luz clara; um catálogo de revista de decoração que ninguém desarrumou.",
           local="Rua de lotes largos, em frente a casas de telhado tradicional (contraste).",
           placa=("Casa Cubo", "Balanco branco", "Garagem e deck"))
def house_024(l):
    calcada(l, "N")
    conc = pal([("white_concrete", 6), ("calcite", 3), ("smooth_quartz", 1)], 24)
    cinza = pal([("light_gray_concrete", 5), ("smooth_stone", 2), ("polished_andesite", 1)], 25)
    madeira = pal([("spruce_planks", 3), ("dark_oak_planks", 2)], 26)
    interno = pal([("white_concrete", 3), ("calcite", 2), ("smooth_quartz", 1)], 27)
    # acesso de carros
    l.piso(4, 2, 10, 8, 0, pal([("light_gray_concrete", 4), ("gray_concrete", 1)], 26))
    # --- térreo G (3..24 x 9..24) e caixa superior U (12..28 x 6..19)
    l.caixas += [(3, 9, 24, 24), (12, 6, 28, 19)]
    casca(l, 3, 9, 24, 24, 1, conc, piso=TABUA, forro=cinza, rodape=None)
    casca(l, 12, 6, 28, 19, 5, conc, piso=cinza, forro=cinza)
    l.piso(13, 7, 27, 18, 5, pal(PL.PISOS["tabua"], 8))           # assoalho do andar de cima
    l.piso(4, 10, 10, 17, 1, pal([("light_gray_concrete", 4), ("gray_concrete", 1)], 28))      # piso da garagem
    # platibandas (térreo só onde não há a caixa de cima) e do telhado de cima
    for x in range(3, 25):
        for z in range(9, 25):
            if (x in (3, 24) or z in (9, 24)) and not (12 <= x <= 28 and 6 <= z <= 19):
                l.ponto(x, 6, z, conc)
                l.ponto(x, 7, z, laj("smooth_quartz"))
    for x in range(12, 29):
        for z in range(6, 20):
            if x in (12, 28) or z in (6, 19):
                l.ponto(x, 10, z, conc)
                l.ponto(x, 11, z, laj("smooth_quartz"))
    # pilares do balanço e deck leste
    for (x, z) in ((12, 6), (23, 6), (28, 6), (28, 13), (28, 19)):
        coluna(l, x, z, 1, 4, B("white_concrete"))
    deck(l, 25, 6, 30, 19, pal([("spruce_planks", 3), ("oak_planks", 2)], 29))
    # --- portão da garagem, vão x=5..9
    portao_garagem(l, 5, 9, 9, 2, 3, "dark_oak_planks", "spruce_planks")
    vaga_carro(l, 6, 11, "cyan", 1)
    # --- entrada: painel de madeira em x=14..21 (z=9), porta em x=18, vidro lateral em 20..21
    faixa(l, "x", 14, 21, 9, 2, 4, madeira)
    vidro(l, "x", 20, 21, 9, 2, 4, "glass")
    porta(l, 18, 9, "spruce", N, entrada=True)
    degraus(l, 17, 8, 1, N, "polished_andesite", "polished_andesite", larg=3)
    trilha(l, [(18, 2), (18, 7)], pal([("smooth_stone", 2), ("polished_andesite", 1)], 30))
    for x in (16, 20):
        l.ponto(x, 4, 8, lanterna(True))
    # --- vidros do térreo
    vidro(l, "z", 11, 17, 24, 2, 4, "glass", mont="black_concrete", cada=3)          # leste (deck)
    vidro(l, "x", 14, 20, 24, 2, 4, "glass", mont="black_concrete", cada=3)          # fundo da cozinha
    porta(l, 22, 24, "birch", S)
    vidro(l, "z", 20, 22, 3, 3, 4, "glass")                                          # escritório (oeste)
    vidro(l, "x", 5, 9, 24, 3, 4, "glass")                                           # escritório (fundo)
    # --- divisórias do térreo
    parede_int(l, "z", 11, 10, 23, 2, interno, porta_em=14, madeira="spruce")        # casa x garagem
    parede_int(l, "x", 18, 4, 10, 2, interno)                                        # garagem x escritório
    parede_int(l, "x", 17, 12, 23, 2, interno, porta_em=20, madeira="spruce")        # sala x cozinha
    C.porta_interna(l, 11, 21, "z", "spruce", 2)                                    # cozinha -> escritório
    # --- caixa superior: vidros
    vidro(l, "x", 14, 19, 6, 6, 8, "glass", mont="black_concrete", cada=3)
    canto_vidro(l, 28, 6, -1, 1, 4, 6, 8, "glass")
    faixa(l, "x", 21, 24, 6, 6, 8, madeira)
    faixa(l, "z", 10, 18, 28, 6, 8, madeira)
    vidro(l, "x", 14, 19, 19, 7, 8, "glass")                                         # quarto 2 (sul)
    vidro(l, "x", 23, 26, 19, 8, 8, "glass")                                         # banheiro
    vidro(l, "z", 8, 9, 12, 6, 8, "glass")                                           # estar (oeste)
    vidro(l, "z", 16, 17, 12, 7, 8, "glass")
    # --- divisórias do andar de cima
    parede_int(l, "z", 20, 7, 14, 6, interno, porta_em=11, madeira="spruce")         # estar x suíte
    parede_int(l, "x", 15, 13, 27, 6, interno, porta_em=16, madeira="spruce")        # norte x sul
    parede_int(l, "z", 21, 16, 18, 6, interno)                                       # quarto 2 x banheiro
    C.porta_interna(l, 24, 15, "x", "spruce", 6)                                     # suíte -> banheiro
    # --- escada (x=13, sobe para o sul a partir de z=10)
    res0 = escada_int(l, 13, 10, 1, S, "spruce")
    reservar(l, {(x, z) for (x, z) in res0} | {(14, z) for z in range(9, 15)})
    # --- salas e mobília
    salas = [
        sala("sala", 12, 10, 23, 16, 2, "sala", {(13, z) for z in range(10, 15)} | {(17, 10), (18, 10), (19, 10), (20, 17), (20, 16), (14, 14)}),
        sala("cozinha", 12, 18, 23, 23, 2, "cozinha", {(20, 18), (20, 17), (22, 23), (11, 21), (12, 21)}),
        sala("escritorio", 4, 19, 10, 23, 2, "escritorio", {(10, 21), (10, 20), (10, 22)}),
        sala("estar_1", 13, 7, 19, 14, 6, "estar", {(13, z) for z in range(9, 15)} | {(14, z) for z in range(9, 15)} | {(19, 11), (19, 10), (19, 12)}),
        sala("suite", 21, 7, 27, 14, 6, "quarto", {(21, 11), (22, 11), (21, 10), (21, 12), (24, 14)}),
        sala("quarto_2", 13, 16, 20, 18, 6, "quarto", {(16, 16), (16, 17)}),
        sala("banheiro_1", 22, 16, 27, 18, 6, "banheiro", {(24, 16), (24, 17)}),
    ]
    mobiliar_salas(l, salas, {"cor": "light_gray", "tapete": "gray", "sofa": "birch"})
    # garagem: luz e bancada
    l.ponto(7, 4, 17, lanterna(True))
    # --- jardim
    quintal(l, arvores=[(28, 28, "betula"), (4, 30, "carvalho"), (30, 3, "jovem"), (24, 3, "jovem")],
            arbustos=[(14, 4, "azalea_leaves"), (21, 4, "azalea_leaves")], canteiros=[(12, 3, 16, 5), (20, 3, 24, 5)])
    deck(l, 14, 25, 22, 27, pal([("spruce_planks", 3), ("oak_planks", 2)], 31))
    l.placa_x = 2


# ================================================================================================ 025
@estrutura("HOUSE_025", "Casa-pátio de concreto e madeira clara", "Residência moderna", "COMPLETA", (36, 34),
           desc="Casa térrea fechada em anel em volta de um pátio central a céu aberto, com uma cerejeira no meio. Fachada cega de concreto cinza com ripado de "
                "madeira em frente à janela da sala e porta dupla de bétula; todas as salas abrem para o pátio por vidro e portas. Lajes planas com beiral de "
                "um bloco, carport lateral para um carro. No telhado plano da ala oeste há uma espreguiçadeira e um guarda-sol, sem escada que leve até lá.",
           finalidade="Casa de lote largo para quem quer privacidade da rua: tudo acontece voltado para dentro.",
           sensacao="Recolhimento e silêncio; uma casa que parece guardar um segredo agradável no miolo.",
           local="Lote largo e plano; combina com rua de muros baixos e árvores altas.",
           placa=("Casa-patio", "Concreto e", "madeira clara"), estranheza=1)
def house_025(l):
    calcada(l, "N")
    cim = pal([("light_gray_concrete", 6), ("smooth_stone", 2), ("stone", 1)], 41)
    mad = pal([("birch_planks", 4), ("oak_planks", 1)], 42)
    laje_beiral = pal([("polished_andesite", 3), ("smooth_stone", 2)], 43)
    interno = pal([("white_concrete", 3), ("calcite", 1), ("smooth_quartz", 2)], 44)
    # --- chão do pátio: pedra e cascalho (a grama é decoração; o jogador anda sobre pedra)
    l.piso(13, 15, 20, 22, 0, pal([("gravel", 3), ("andesite", 2), ("polished_andesite", 1)], 45))
    l.caixas += [(4, 8, 29, 14), (4, 23, 29, 29), (4, 15, 12, 22), (21, 15, 29, 22), (31, 9, 34, 18)]
    # --- casca externa e paredes internas
    casca(l, 4, 8, 29, 29, 1, cim, piso=TABUA, forro=cim)
    for (eixo, pos, a1, a2) in (("x", 14, 4, 29), ("x", 23, 4, 29), ("z", 12, 14, 23), ("z", 21, 14, 23)):
        faixa(l, eixo, a1, a2, pos, 2, 5, cim)
    l.ar(13, 1, 15, 20, 5, 22)                                          # abre o pátio (piso, paredes e laje)
    # laje com beiral de um bloco: em volta e para dentro do pátio
    for x in range(3, 31):
        for z in range(7, 31):
            if x in (3, 30) or z in (7, 30):
                l.ponto(x, 5, z, laje_beiral)
                l.ponto(x, 6, z, laj("polished_andesite"))
    for x in range(13, 21):
        for z in range(15, 23):
            if x in (13, 20) or z in (15, 22):
                l.ponto(x, 5, z, laje_beiral)
    # --- fachada norte: ripado, vidro, entrada
    vidro(l, "x", 6, 12, 8, 3, 4, "glass")
    for x in range(6, 13, 2):
        for y in range(1, 5):
            l.ponto(x, y, 7, cerca_nome("birch"))
    faixa(l, "x", 15, 19, 8, 2, 4, mad)
    porta(l, 17, 8, "birch", N, entrada=True)
    porta(l, 18, 8, "birch", N, hinge=True)
    vidro(l, "x", 23, 23, 8, 2, 4, "glass")
    vidro(l, "x", 26, 26, 8, 2, 4, "glass")
    degraus(l, 17, 7, 1, N, "polished_andesite", "polished_andesite", larg=2)
    trilha(l, [(17, 2), (17, 6)], pal([("smooth_stone", 2), ("polished_andesite", 1)], 46), largura=2)
    for x in (16, 19):
        l.ponto(x, 4, 7, lanterna(True))
    # --- lados e fundos
    vidro(l, "z", 16, 18, 4, 3, 4, "glass")                              # quarto 1 (oeste)
    vidro(l, "z", 16, 18, 29, 3, 4, "glass")                             # quarto 2 (leste)
    vidro(l, "x", 6, 10, 29, 3, 4, "glass")                              # quarto 3 (sul)
    vidro(l, "x", 22, 27, 29, 3, 4, "glass")                             # cozinha (sul)
    # --- vidros e portas para o pátio
    vidro(l, "x", 13, 14, 14, 2, 4, "glass", mont="black_concrete", cada=2)         # sala -> pátio
    porta(l, 17, 14, "birch", S)
    porta(l, 18, 14, "birch", S, hinge=True)
    faixa(l, "x", 15, 16, 14, 2, 4, mad)
    faixa(l, "x", 19, 19, 14, 2, 4, mad)
    vidro(l, "x", 20, 20, 14, 2, 4, "glass")
    vidro(l, "z", 15, 16, 12, 2, 4, "glass")                                        # ala oeste
    faixa(l, "z", 17, 17, 12, 2, 4, mad)
    porta(l, 12, 18, "birch", L)
    faixa(l, "z", 19, 19, 12, 2, 4, mad)
    vidro(l, "z", 20, 22, 12, 2, 4, "glass")
    vidro(l, "z", 15, 16, 21, 2, 4, "glass")                                        # ala leste
    faixa(l, "z", 17, 17, 21, 2, 4, mad)
    porta(l, 21, 18, "birch", O)
    faixa(l, "z", 19, 19, 21, 2, 4, mad)
    vidro(l, "z", 20, 22, 21, 2, 4, "glass")
    vidro(l, "x", 13, 15, 23, 2, 4, "glass")                                         # jantar
    porta(l, 17, 23, "birch", N)
    vidro(l, "x", 19, 20, 23, 2, 4, "glass")
    faixa(l, "x", 16, 16, 23, 2, 4, mad)
    faixa(l, "x", 18, 18, 23, 2, 4, mad)
    # degraus (um bloco) do lado do pátio de cada porta
    l.ponto(13, 1, 18, esc("polished_andesite", O))
    l.ponto(20, 1, 18, esc("polished_andesite", L))
    l.ponto(17, 1, 22, esc("polished_andesite", S))
    for x in (17, 18):
        l.ponto(x, 1, 15, esc("polished_andesite", S))
    # --- divisórias internas
    parede_int(l, "z", 14, 9, 13, 2, interno, porta_em=11, madeira="birch")        # sala | hall
    parede_int(l, "z", 20, 9, 13, 2, interno, porta_em=11, madeira="birch")        # hall | escritório
    C.porta_interna(l, 8, 14, "x", "birch", 2)                                      # sala -> quarto 1
    C.porta_interna(l, 25, 14, "x", "birch", 2)                                     # escritório -> quarto 2
    parede_int(l, "x", 20, 22, 28, 2, interno, porta_em=25, madeira="birch")        # quarto 2 | banheiro
    parede_int(l, "z", 13, 24, 28, 2, interno, porta_em=26, madeira="birch")        # quarto 3 | jantar
    parede_int(l, "z", 21, 24, 28, 2, interno, porta_em=26, madeira="birch")        # jantar | cozinha
    # --- salas
    salas = [
        sala("sala", 5, 9, 13, 13, 2, "sala", {(8, 13), (13, 11), (12, 11), (13, 13), (13, 9)}),
        sala("hall", 15, 9, 19, 13, 2, "hall", {(17, 9), (18, 9), (17, 10), (14, 11), (15, 11), (20, 11), (19, 11), (17, 13), (18, 13), (17, 12), (18, 12)}),
        sala("escritorio", 21, 9, 28, 13, 2, "escritorio", {(21, 11), (22, 11), (25, 13), (25, 12)}),
        sala("quarto_1", 5, 15, 11, 22, 2, "quarto", {(8, 15), (8, 16), (11, 18), (11, 17), (11, 19)}),
        sala("quarto_2", 22, 15, 28, 19, 2, "quarto", {(25, 15), (25, 16), (22, 18), (22, 17), (22, 19)}),
        sala("banheiro", 22, 21, 28, 22, 2, "banheiro", {(25, 21), (25, 22)}),
        sala("quarto_3", 5, 24, 12, 28, 2, "quarto", {(12, 26), (12, 25), (12, 27)}),
        sala("jantar", 14, 24, 20, 28, 2, "jantar", {(17, 24), (17, 25), (14, 26), (13, 26), (20, 26), (21, 26)}),
        sala("cozinha", 22, 24, 28, 28, 2, "cozinha", {(22, 26), (21, 26), (22, 25), (22, 27)}),
    ]
    mobiliar_salas(l, salas, {"cor": "light_blue", "tapete": "gray", "sofa": "birch", "madeira": "birch"})
    # --- pátio: cerejeira num canteiro, bancos, luz
    l.piso(15, 17, 18, 20, 0, "grass_block")
    arvore(l, 17, 19, "cerejeira")
    l.ponto(14, 1, 16, esc("birch", L))
    l.ponto(19, 1, 21, esc("birch", O))
    for (x, z) in ((14, 15), (19, 15), (14, 22), (19, 22)):
        l.ponto(x, 4, z, lanterna(True))
    # --- espreguiçadeira e guarda-sol no telhado da ala oeste (estranheza 1)
    l.ponto(8, 6, 17, esc("quartz", N))
    for y in range(6, 9):
        l.ponto(9, y, 20, cerca_nome("birch"))
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            l.ponto(9 + dx, 9, 20 + dz, "white_wool" if (dx + dz) % 2 == 0 else "red_wool")
    # --- carport
    for x in range(31, 35):
        for z in range(9, 19):
            l.ponto(x, 5, z, laje_beiral)
    for (x, z) in ((34, 9), (34, 18), (31, 18)):
        coluna(l, x, z, 1, 4, B("light_gray_concrete"))
    l.piso(31, 9, 34, 18, 0, pal([("gravel", 2), ("light_gray_concrete", 1)], 47))
    vaga_carro(l, 31, 11, "orange", 0)
    l.ponto(33, 4, 9, lanterna(True))
    # --- jardim
    quintal(l, arvores=[(27, 4, "betula"), (7, 4, "carvalho"), (31, 28, "palida"), (3, 22, "betula")],
            arbustos=[(14, 3, "azalea_leaves"), (21, 3, "azalea_leaves")], canteiros=[(11, 3, 15, 5), (19, 3, 23, 5)])
    l.placa_x = 2
