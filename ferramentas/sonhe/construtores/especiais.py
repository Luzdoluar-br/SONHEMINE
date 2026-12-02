"""11 — ESTRUTURAS ESPECIAIS (SPEC_001 … SPEC_030): a alma estranha do Subúrbio de SONHE.

Familiar, nostálgico, tranquilo e ligeiramente estranho. Nada de sangue, caveiras, mobs ou violência: a estranheza nasce da
composição, da escala, da repetição e da ausência. Helpers em `..apoio_especiais`.
"""
from ..registro import estrutura
from ..casas import montar_casa
from .. import casa as C
from .. import telhados as TL
from .. import paletas as PL
from .. import mobilia as MB
from ..nucleo import (M, L, O, S, N, esc, laj, tronco, folha, lanterna, bloco_porta, cerca_nome, pal, B, portao, maq, CARD, VEC)
from ..plantas import arvore, arbusto, canteiro, gramado, flor, grama_alta, cerca_viva, FLORES_PASTEL
from .. import apoio_especiais as AE


# ======================================================================================================================
# CASAS ABANDONADAS (001-004): esvaziadas e desbotadas pelo tempo; mato, janelas sem vidro, cortinas de lã, lençóis, luz acesa
# ======================================================================================================================
@estrutura("SPEC_001", "Sobrado abandonado de luz acesa", "Casa abandonada", "COMPLETA", (30, 30),
           desc="Sobrado de arenito cor de creme com telhado de duas águas em telha de barro suave, esvaziado pelo tempo: a maior parte das janelas está sem vidro e "
                "mostra cortinas de lã rosa e azul-clara; dentro, sofás, mesas e camas dormem sob lençóis de lã branca. O capim cresce na altura do joelho, "
                "a hera sobe a empena e um carvalho de outono ocupa o canto do quintal. A porta está entreaberta e as lanternas lá dentro continuam acesas, "
                "como se alguém tivesse acabado de esquecer de desligar.",
           finalidade="Casa sem moradores que preenche a rua com memória: lugar para explorar sem perigo, achar o interior intacto e imaginar quem morou ali.",
           sensacao="Saudade calma, silêncio de domingo à tarde; nada ameaça, só falta gente.",
           local="Rua residencial antiga, perto do fim do quarteirão.",
           placa=("Casa 41", "Sem moradores", "luz acesa"), estranheza=1)
def spec_001(l):
    c, pa, tl = montar_casa(l, parede="creme", telhado="tijolo", forma="suave_x", andares=2, cw=14, cd=12, z0=9, jardim=False, cerca=None,
                            caixa_correio=False, porta_dx=0)
    vazias = AE.quebrar_janelas(l, c, 0.8, manter=[1, 5])
    AE.cortinas(l, c, vazias, ("pink", "light_blue", "white"), evitar=AE.zona_escada(c, "O"))
    AE.lampada_na_janela(l, c, vazias, 3)
    AE.cobrir_moveis(l, c, AE.zona_escada(c, "O"))
    AE.abrir_porta_frente(l, c, pa["madeira"])
    AE.hera_parede(l, c.x0, c.z0, c.x1, c.z1, 9, dens=0.22, lados=("N", "L", "O"), alt=(3, 7))
    arvore(l, 25, 16, "outono")
    arvore(l, 4, 24, "carvalho")
    AE.cerca_velha(l, 0, l.W - 1, 3, pa["madeira"], lacunas={11, 12, 13, 14, 20, 21, 5})
    AE.mato(l, 0, 3, l.W - 1, l.D - 1, dens=0.6, alto=0.2, flores=0.05, musgo=0.06)
    l.placa_x = 4


@estrutura("SPEC_002", "Casa de varanda esquecida", "Casa abandonada", "COMPLETA", (30, 28),
           desc="Casa térrea azul-pálido com varanda coberta de colunas de tronco e telhado de quatro águas em ardósia, abandonada com ordem: a varanda tem a cadeira "
                "de balanço e o banco cobertos por lençóis de lã, as janelas estão abertas sem vidro e as cortinas amarelas ainda balançam no vão. O gramado "
                "virou capim alto e samambaias, com manchas de musgo no chão; o portão pende aberto. Lanternas ainda acesas atrás das cortinas contam que "
                "foi uma saída sem despedida.",
           finalidade="Cenário de varanda para ler a história do lugar de longe, antes de entrar; serve de abrigo noturno e de ponto de referência no bairro.",
           sensacao="Tarde parada, cheiro de grama alta, a casa de uma avó que não está lá.",
           local="Esquina de rua tranquila, lote de frente larga.",
           placa=("Casa Varanda", "Fechada desde", "o verao"), estranheza=1)
def spec_002(l):
    c, pa, tl = montar_casa(l, parede="azul_palido", telhado="ardosia", forma="quatro", andares=1, cw=16, cd=11, z0=10, jardim=False, cerca=None,
                            caixa_correio=False, varanda=dict(prof=3, x1=9, x2=21), chamine="L")
    vazias = AE.quebrar_janelas(l, c, 0.85, manter=[2])
    AE.cortinas(l, c, vazias, ("yellow", "white", "pink"))
    AE.lampada_na_janela(l, c, vazias, 3)
    AE.cobrir_moveis(l, c, set())
    AE.abrir_porta_frente(l, c, pa["madeira"])
    # cadeira de balanço e banco cobertos na varanda
    px = c.portas["frente"][0]
    zv = c.z0 - 2
    for x, w in ((px - 4, 1), (px + 4, 1)):
        l.ponto(x, 2, zv, M + "white_wool")
        l.ponto(x, 3, zv, M + "white_carpet")
    for x in (px + 5, px + 6):
        l.ponto(x, 2, zv + 1, M + "white_wool")
    AE.hera_parede(l, c.x0, c.z0, c.x1, c.z1, 6, dens=0.18, lados=("L", "O", "S"), alt=(2, 4))
    AE.cerca_velha(l, 0, l.W - 1, 3, pa["madeira"], lacunas=set(range(10, 18)) | {4, 24, 25})
    l.ponto(px, 1, 3, portao(pa["madeira"], N, True))
    AE.mato(l, 0, 3, l.W - 1, l.D - 1, dens=0.7, alto=0.3, flores=0.04, musgo=0.09)
    arvore(l, 4, 18, "betula")
    arvore(l, 26, 22, "carvalho")
    l.placa_x = 3


@estrutura("SPEC_003", "Chalé de madeira sob lençóis", "Casa abandonada", "COMPLETA", (28, 28),
           desc="Chalé de tábuas claras de bétula com empena frontal alta em abeto, chaminé de tijolo e janelas sem vidro com cortinas de lã verde-limão. "
                "Toda a mobília ficou coberta por lençóis de lã branca, formando silhuetas macias dentro da sala; a hera sobe o canto e o musgo "
                "cobre o chão ao redor. Uma lanterna acesa sobre o peitoril é a única coisa que ninguém desligou.",
           finalidade="Casa de campo esvaziada que mostra como o Subúrbio guarda seus objetos: por baixo de panos, à espera.",
           sensacao="Quietude de casa de férias fora de temporada, madeira clara, luz âmbar e um cheiro imaginário de lenha.",
           local="Borda do bairro, junto à mata e aos lotes vazios.",
           placa=("Chale do Lago", "Cobertos pelo", "tempo"), estranheza=1)
def spec_003(l):
    c, pa, tl = montar_casa(l, parede="madeira_clara", telhado="abeto", forma="z", andares=1, cw=12, cd=13, z0=9, jardim=False, cerca=None,
                            caixa_correio=False, chamine="L", empena="birch_planks")
    vazias = AE.quebrar_janelas(l, c, 0.8, manter=[0])
    AE.cortinas(l, c, vazias, ("lime", "white", "yellow"))
    AE.lampada_na_janela(l, c, vazias, 2)
    AE.cobrir_moveis(l, c, set())
    AE.abrir_porta_frente(l, c, pa["madeira"])
    AE.hera_parede(l, c.x0, c.z0, c.x1, c.z1, 6, dens=0.25, lados=("N", "L", "O"), alt=(2, 5))
    AE.mato(l, 0, 3, l.W - 1, l.D - 1, dens=0.55, alto=0.15, flores=0.03, musgo=0.2)
    arvore(l, 3, 20, "pinheiro")
    arvore(l, 23, 6, "pinheiro")
    arvore(l, 24, 21, "betula")
    l.placa_x = 4


@estrutura("SPEC_004", "Bangalô rosa e o carro sob o lençol", "Casa abandonada", "COMPLETA", (34, 28),
           desc="Bangalô modernista de paredes rosa-antigo com laje plana e platibanda clara, janelas largas sem vidro e garagem lateral. Dentro da garagem o carro "
                "continua estacionado, inteiro sob um lençol de lã branca, e a sala guarda móveis cobertos e cortinas azuis. Hera e capim já chegaram à calçada "
                "mas a luz da sala continua acesa; tudo está limpo demais para uma casa tão parada.",
           finalidade="Casa de décadas passadas que sugere uma partida organizada: o carro coberto é o ponto focal e a pista de que alguém voltaria.",
           sensacao="Nostalgia dos anos 70, silêncio de garagem, tempo suspenso sem tristeza.",
           local="Rua de casas térreas modernistas, lote largo.",
           placa=("Bangalo Rosa", "O carro ficou", "na garagem"), estranheza=2)
def spec_004(l):
    c, pa, tl = montar_casa(l, parede="rosa_antigo", telhado="cobre_oxidado", forma="plano", andares=1, cw=14, cd=12, z0=9, jardim=False, cerca=None,
                            caixa_correio=False, garagem="L", garagem_larg=8, tampa="smooth_stone", janela_w=3, estilo_janela="anel")
    g = l.caixas[1]
    for x in range(g[0] + 1, g[2]):
        for z in range(g[1] + 1, g[3]):
            for y in range(2, 5):
                nm = l.n(x, y, z)
                if nm in ("light_blue_concrete", "black_concrete", "yellow_stained_glass", "light_gray_stained_glass"):
                    l.ponto(x, y, z, pal([("white_wool", 5), ("light_gray_wool", 1)], x + z))
    vazias = AE.quebrar_janelas(l, c, 0.85, manter=[3])
    AE.cortinas(l, c, vazias, ("light_blue", "white", "light_blue"))
    AE.lampada_na_janela(l, c, vazias, 3)
    AE.cobrir_moveis(l, c, set())
    AE.abrir_porta_frente(l, c, pa["madeira"])
    AE.hera_parede(l, c.x0, c.z0, c.x1, c.z1, 5, dens=0.3, lados=("N", "O", "S"), alt=(2, 4))
    AE.mato(l, 0, 3, l.W - 1, l.D - 1, dens=0.55, alto=0.12, flores=0.07, musgo=0.05)
    arbusto(l, 3, 8, "azalea_leaves", 2, 1)
    arvore(l, 4, 19, "cerejeira")
    l.placa_x = 6
