"""02 — COMÉRCIOS (SHOP_001 … SHOP_025)."""
from ..registro import estrutura
from ..nucleo import M, L, O, S, N, esc, laj, pal, B, folha, cerca_nome, portao, lanterna, tronco, bloco_porta, maq
from ..plantas import arvore, arbusto, canteiro, gramado, flor
from .. import apoio_comercios as A


@estrutura("SHOP_001", "Mercadinho do Seu Zé", "Mercadinho", "COMPLETA", (30, 26),
           desc="Mercadinho térreo em tijolo aparente com cantos de tronco claro e platibanda alta que carrega o letreiro SEU ZE em letras de bloco. "
                "Toldo de lã listrado verde e branco cobre a calçada, com vitrines cheias de cartazes coloridos; dentro há gôndolas de latas, caixotes de fruta, "
                "freezers, caixa registradora e prateleiras no fundo. Caixa d'água branca e antena de TV no teto, quintal de terra com mangueira.",
           finalidade="O comércio de todo dia do quarteirão: pão, leite, fiado no caderninho e fofoca.",
           sensacao="Cheiro de café e fruta madura, rádio baixo ao fundo; tarde sem pressa.",
           local="Meio de quarteirão residencial, com calçada ampla.",
           placa=("Mercadinho", "Seu Ze", "Fiado nao"))
def shop_001(l):
    pa = A.paleta("tijolo", l.semente)
    A.calcada(l, 3, "cinza")
    for x in range(0, 30):
        l.ponto(x, 0, 3, M + "polished_andesite")
    A.quintal(l, 0, 20, 29, 25, piso="terra")
    P = A.corpo(l, 2, 4, 26, 16, (3,), pa, piso=pal([("white_terracotta", 3), ("light_gray_concrete", 2)], 4),
                forro=pal([("birch_planks", 2), ("oak_planks", 1)], 9))
    A.fachada(l, "N", 4, 3, "V4 P1 V5 P1 D P1 V5 P1 V5", 1, 3, pa, "glass_pane", emb=1, principal=True, peitoril=True)
    for u, c in ((5, "yellow_wool"), (8, "red_wool"), (18, "lime_wool"), (23, "orange_wool")):
        A.cartaz_vitrine(l, "N", 4, u, 3, c)
    A.fachada(l, "S", 19, 23, "D", 1, 3, pa, "glass_pane", degrau=False)
    A.toldo(l, "N", 4, 3, 26, 5, 3, ("green_wool", "white_wool"), queda=1)
    A.platibanda(l, P, 1, frente_h=7)
    A.faixa_texto(l, "N", 4, 14, 6, "SEU ZE", "white_concrete", "green_concrete", moldura=B("dark_oak_planks"), cantos=B("lime_concrete"), folga=1)
    A.telhado_chato(l, P)
    A.caixa_dagua(l, 22, 14, P.topo + 2)
    A.antena_tv(l, 6, P.topo + 2, 8)
    # ---- interior
    y = 2
    A.balcao(l, 17, 7, 22, 7, y, B("spruce_planks"))
    A.caixa_registradora(l, 19, y + 1, 7)
    A.prateleira(l, 18, 5, 21, 5, y, 2)
    for xg in (6, 9, 18, 21):
        A.gondola(l, xg, 10, xg, 16, y, semente=xg)
    A.prateleira(l, 3, 18, 11, 18, y, 2)
    for x in range(14, 23):
        l.ponto(x, y, 18, M + "iron_block")
        l.ponto(x, y + 1, 18, M + "white_stained_glass")
    for z in range(9, 17):
        l.ponto(3, y, z, M + "oak_planks")
        l.ponto(3, y + 1, z, M + ("red_wool", "orange_wool", "lime_wool", "yellow_wool", "purple_wool")[z % 5])
        l.ponto(26, y, z, M + "iron_block")
        l.ponto(26, y + 1, z, M + "white_stained_glass")
    l.placa_x = 1
    A.sala_luz(l, P, "loja", 3, 5, 26, 18)
    # ---- quintal
    arvore(l, 5, 22, "mangueira")
    for x in (9, 10):
        A.barril(l, x, 1, 21, 1)
        A.barril(l, x, 1, 22, 1)
    A.muro(l, 0, 25, 29, 25)
    A.muro(l, 0, 20, 0, 24)
    A.muro(l, 29, 20, 29, 24)
