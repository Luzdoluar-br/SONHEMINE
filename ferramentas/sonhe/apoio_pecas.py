"""Apoio das PEÇAS PEQUENAS (iluminação/sinalização, mobiliário urbano, complementares de quintal).

Convenção (a mesma do kit): x leste, z sul, y cima; FRENTE = NORTE (z menor); y=0 é o terreno, tudo nasce em y>=1.
Atenção à leitura de placas feitas de blocos: quem olha uma placa virada para o NORTE está ao norte dela, olhando para o sul, e
portanto o LESTE (x maior) fica à ESQUERDA. As funções `arte_n/arte_l/arte_o` já cuidam disso: o desenho em texto sai exatamente como
é visto de frente (a 1ª linha é o topo; a coluna 0 é a esquerda de quem olha).
"""
from .nucleo import M, L, O, S, N, esc, laj, tronco, lanterna, bloco_porta, cerca_nome, pal, B, folha, CARD, VEC, portao, alcapao  # noqa: F401
from .plantas import arvore, arbusto, canteiro, gramado, flor, cerca_viva, vaso_planta  # noqa: F401

_ALIAS_LAJE = {"brick_block": "brick", "quartz_block": "quartz", "stone_bricks": "stone_brick", "mud_bricks": "mud_brick", "tuff_bricks": "tuff_brick",
               "deepslate_bricks": "deepslate_brick", "deepslate_tiles": "deepslate_tile", "polished_blackstone_bricks": "polished_blackstone_brick",
               "mossy_stone_bricks": "mossy_stone_brick", "end_bricks": "end_stone_brick", "smooth_stone": "smooth_stone", "stone": "normal_stone"}


def _alias(n):
    n = _ALIAS_LAJE.get(n, n)
    return n[:-len("_planks")] if n.endswith("_planks") else n


def lj(nome, topo=False):
    """Laje a partir do nome do bloco cheio ('oak_planks', 'stone_bricks', 'brick_block'...)."""
    return laj(_alias(nome), topo)


def es(nome, d, inv=False):
    """Escada a partir do nome do bloco cheio (d = lado para onde SOBE: L, O, S, N)."""
    return esc(_alias(nome), d, inv)


# ---------------------------------------------------------------------------------------------------------------- chão / pedestal
PISOS = {
    "pedra": [("stone", 4), ("polished_andesite", 3), ("andesite", 1)],
    "lajota": [("smooth_stone", 4), ("stone_bricks", 2), ("polished_andesite", 1)],
    "tijolo": [("brick_block", 6), ("red_terracotta", 1), ("granite", 1)],
    "concreto": [("light_gray_concrete", 5), ("polished_andesite", 2), ("smooth_stone", 1)],
    "asfalto": [("gray_concrete", 6), ("black_concrete", 1)],
    "pedrisco": [("gravel", 4), ("cobblestone", 1), ("andesite", 1)],
    "terra": [("coarse_dirt", 3), ("grass_path", 2), ("dirt", 1)],
    "arenito": [("smooth_sandstone", 4), ("cut_sandstone", 2), ("sandstone", 1)],
    "quartzo": [("smooth_quartz", 3), ("calcite", 2), ("polished_diorite", 2)],
    "tuff": [("polished_tuff", 4), ("tuff_bricks", 2), ("tuff", 1)],
    "ardosia": [("polished_deepslate", 3), ("deepslate_tiles", 2), ("cobbled_deepslate", 1)],
}


def chao(l, x1, z1, x2, z2, estilo="pedra", semente=3):
    """Pavimenta (y=0) o retângulo x1..x2, z1..z2 com uma mistura de blocos."""
    p = pal(PISOS[estilo] if isinstance(estilo, str) else estilo, semente)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if l.dentro(x, z):
                l.ponto(x, 0, z, p)


def aro(l, x1, z1, x2, z2, bloco, y=0):
    """Moldura de 1 bloco (meio-fio) em volta do retângulo, na camada y."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if (x in (x1, x2) or z in (z1, z2)) and l.dentro(x, z):
                l.ponto(x, y, z, bloco)


def pedestal(l, estilo="pedra", x1=1, z1=1, x2=None, z2=None, meio_fio=None, semente=3):
    """Calçada num retângulo do lote (por padrão com 1 bloco de grama em volta) e meio-fio opcional (bloco da moldura)."""
    x2 = l.W - 2 if x2 is None else x2
    z2 = l.D - 2 if z2 is None else z2
    chao(l, x1, z1, x2, z2, estilo, semente)
    if meio_fio:
        aro(l, x1, z1, x2, z2, meio_fio)


def sobre(l, x, y, z, nome):
    l.ponto(x, y, z, nome)


def col(l, x, z, y1, y2, bloco):
    """Coluna vertical de blocos em (x,z) de y1 a y2."""
    for y in range(y1, y2 + 1):
        l.ponto(x, y, z, bloco)


def lajes(l, x1, z1, x2, z2, y, nome, topo=False):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            l.ponto(x, y, z, laj(nome, topo))


def tampo(l, x1, z1, x2, z2, y, bloco):
    l.caixa(x1, y, z1, x2, y, z2, bloco)


def cor_lote(l, x, z, bloco, y=0):
    l.ponto(x, y, z, bloco)


def corrente_h(l, x1, x2, y, z, eixo="x", nome="iron_chain"):
    """Corrente deitada (pillar_axis x|z): fios, varais, cabos."""
    if eixo == "x":
        for x in range(min(x1, x2), max(x1, x2) + 1):
            l.ponto(x, y, z, (M + nome, {"pillar_axis": "x"}))
    else:
        for zz in range(min(x1, x2), max(x1, x2) + 1):
            l.ponto(z, y, zz, (M + nome, {"pillar_axis": "z"}))


def corrente_v(l, x, z, y1, y2, nome="iron_chain"):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        l.ponto(x, y, z, (M + nome, {"pillar_axis": "y"}))


def lamp_pend(l, x, y, z, alma=False):
    l.ponto(x, y, z, lanterna(True, alma))


def lamp_chao(l, x, y, z, alma=False):
    l.ponto(x, y, z, lanterna(False, alma))


# ---------------------------------------------------------------------------------------------------------------- arte em pixels (placas de blocos)
def arte_n(l, x_esq, y_topo, z, linhas, leg):
    """Desenha numa face virada para o NORTE (plano x-y em `z`). `linhas[0]` = topo (y_topo); coluna c -> x = x_esq - c
    (x_esq é o x do pixel que quem olha vê mais à esquerda, ou seja, o x MAIOR). `leg` mapeia letra -> bloco; ' ' e '.' = vazio."""
    for r, linha in enumerate(linhas):
        for c, ch in enumerate(linha):
            if ch in " .":
                continue
            l.ponto(x_esq - c, y_topo - r, z, leg[ch])


def arte_l(l, z_esq, y_topo, x, linhas, leg):
    """Face virada para o LESTE (plano z-y em `x`); quem olha está a leste olhando para oeste; coluna c -> z = z_esq - c."""
    for r, linha in enumerate(linhas):
        for c, ch in enumerate(linha):
            if ch in " .":
                continue
            l.ponto(x, y_topo - r, z_esq - c, leg[ch])


def arte_o(l, z_esq, y_topo, x, linhas, leg):
    """Face virada para o OESTE; coluna c -> z = z_esq + c (z_esq é o z MENOR)."""
    for r, linha in enumerate(linhas):
        for c, ch in enumerate(linha):
            if ch in " .":
                continue
            l.ponto(x, y_topo - r, z_esq + c, leg[ch])


def arte_s(l, x_esq, y_topo, z, linhas, leg):
    """Face virada para o SUL (quem olha está ao sul, olhando para o norte): coluna c -> x = x_esq + c (x_esq = x MENOR)."""
    for r, linha in enumerate(linhas):
        for c, ch in enumerate(linha):
            if ch in " .":
                continue
            l.ponto(x_esq + c, y_topo - r, z, leg[ch])


def arte_piso(l, x_esq, z_topo, y, linhas, leg):
    """Desenho no chão visto de CIMA com o norte para cima: linha 0 = z menor, coluna c -> x = x_esq + c."""
    for r, linha in enumerate(linhas):
        for c, ch in enumerate(linha):
            if ch in " .":
                continue
            l.ponto(x_esq + c, y, z_topo + r, leg[ch])


FONTE = {
    "A": (".#.", "#.#", "###", "#.#", "#.#"), "B": ("##.", "#.#", "##.", "#.#", "##."), "C": (".##", "#..", "#..", "#..", ".##"),
    "D": ("##.", "#.#", "#.#", "#.#", "##."), "E": ("###", "#..", "##.", "#..", "###"), "F": ("###", "#..", "##.", "#..", "#.."),
    "G": (".##", "#..", "#.#", "#.#", ".##"), "H": ("#.#", "#.#", "###", "#.#", "#.#"), "I": ("###", ".#.", ".#.", ".#.", "###"),
    "J": ("..#", "..#", "..#", "#.#", ".#."), "K": ("#.#", "#.#", "##.", "#.#", "#.#"), "L": ("#..", "#..", "#..", "#..", "###"),
    "M": ("#.#", "###", "###", "#.#", "#.#"), "N": ("##.", "#.#", "#.#", "#.#", "#.#"), "O": (".#.", "#.#", "#.#", "#.#", ".#."),
    "P": ("##.", "#.#", "##.", "#..", "#.."), "R": ("##.", "#.#", "##.", "#.#", "#.#"), "S": (".##", "#..", ".#.", "..#", "##."),
    "T": ("###", ".#.", ".#.", ".#.", ".#."), "U": ("#.#", "#.#", "#.#", "#.#", "###"), "V": ("#.#", "#.#", "#.#", "#.#", ".#."),
    "W": ("#.#", "#.#", "###", "###", "#.#"), "X": ("#.#", "#.#", ".#.", "#.#", "#.#"), "Y": ("#.#", "#.#", ".#.", ".#.", ".#."),
    "Z": ("###", "..#", ".#.", "#..", "###"),
    "0": ("###", "#.#", "#.#", "#.#", "###"), "1": (".#.", "##.", ".#.", ".#.", "###"), "2": ("##.", "..#", ".#.", "#..", "###"),
    "3": ("##.", "..#", ".##", "..#", "##."), "4": ("#.#", "#.#", "###", "..#", "..#"), "5": ("###", "#..", "##.", "..#", "##."),
    "6": (".##", "#..", "###", "#.#", "###"), "7": ("###", "..#", "..#", ".#.", ".#."), "8": ("###", "#.#", "###", "#.#", "###"),
    "9": ("###", "#.#", "###", "..#", "##."),
    "-": ("...", "...", "###", "...", "..."), ".": (".", ".", ".", ".", "#"), "+": ("...", ".#.", "###", ".#.", "..."), "!": (".#.", ".#.", ".#.", "...", ".#."),
    " ": ("..", "..", "..", "..", ".."), ":": ("...", ".#.", "...", ".#.", "..."), "/": ("..#", "..#", ".#.", "#..", "#.."),
}


def texto_linhas(txt, espaco=1, ch="#"):
    """Converte um texto em 5 linhas de arte ('#' = pixel) usando a fonte 3x5."""
    rows = ["", "", "", "", ""]
    for i, c in enumerate(txt.upper()):
        g = FONTE.get(c, FONTE[" "])
        for r in range(5):
            rows[r] += g[r] + ("." * espaco if i < len(txt) - 1 else "")
    return [r.replace("#", ch) for r in rows]


def largura_texto(txt, espaco=1):
    return len(texto_linhas(txt, espaco)[0])


def texto_n(l, x_esq, y_topo, z, txt, bloco, espaco=1):
    """Texto 3x5 numa face virada para o norte. Devolve a largura (em blocos)."""
    ln = texto_linhas(txt, espaco)
    arte_n(l, x_esq, y_topo, z, ln, {"#": bloco})
    return len(ln[0])


def texto_l(l, z_esq, y_topo, x, txt, bloco, espaco=1):
    ln = texto_linhas(txt, espaco)
    arte_l(l, z_esq, y_topo, x, ln, {"#": bloco})
    return len(ln[0])


def texto_o(l, z_esq, y_topo, x, txt, bloco, espaco=1):
    ln = texto_linhas(txt, espaco)
    arte_o(l, z_esq, y_topo, x, ln, {"#": bloco})
    return len(ln[0])


def texto_s(l, x_esq, y_topo, z, txt, bloco, espaco=1):
    ln = texto_linhas(txt, espaco)
    arte_s(l, x_esq, y_topo, z, ln, {"#": bloco})
    return len(ln[0])


def texto_piso(l, x_esq, z_topo, y, txt, bloco, espaco=1):
    ln = texto_linhas(txt, espaco)
    arte_piso(l, x_esq, z_topo, y, ln, {"#": bloco})
    return len(ln[0])


def placa_n(l, x1, y1, x2, y2, z, fundo, borda=None):
    """Retângulo cheio (placa) no plano x-y em z, com borda opcional de 1 bloco."""
    l.caixa(x1, y1, z, x2, y2, z, fundo)
    if borda:
        for x in range(min(x1, x2), max(x1, x2) + 1):
            l.ponto(x, y1, z, borda)
            l.ponto(x, y2, z, borda)
        for y in range(min(y1, y2), max(y1, y2) + 1):
            l.ponto(x1, y, z, borda)
            l.ponto(x2, y, z, borda)


def forma_n(l, cx, y_topo, z, mascara, fundo, borda=None, centro=None):
    """Desenha numa face norte uma forma dada por `mascara` (linhas de '#' e '.'), centrada em x=cx, com o topo em y_topo.
    Se houver `borda`, os pixels que tocam o vazio viram borda."""
    h = len(mascara)
    w = len(mascara[0])
    x_esq = cx + w // 2
    for r in range(h):
        for c in range(w):
            if mascara[r][c] != "#":
                continue
            x, y = x_esq - c, y_topo - r
            livre = False
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                rr, cc = r + dr, c + dc
                if not (0 <= rr < h and 0 <= cc < w) or mascara[rr][cc] != "#":
                    livre = True
            l.ponto(x, y, z, borda if (borda and livre) else fundo)


def disco(raio, estreito=0.0):
    """Máscara circular de lado 2*raio+1 ('#' dentro). `estreito` > 0 afina o círculo."""
    n = 2 * raio + 1
    m = []
    for r in range(n):
        s = ""
        for c in range(n):
            d = ((r - raio) ** 2 + (c - raio) ** 2) ** 0.5
            s += "#" if d <= raio + 0.35 - estreito else "."
        m.append(s)
    return m


def octogono(lado, k=None):
    n = lado
    k = max(1, n // 4) if k is None else k
    m = []
    for r in range(n):
        s = ""
        for c in range(n):
            ok = (min(r, n - 1 - r) + min(c, n - 1 - c)) >= k
            s += "#" if ok else "."
        m.append(s)
    return m


def losango(raio):
    n = 2 * raio + 1
    return ["".join("#" if abs(r - raio) + abs(c - raio) <= raio else "." for c in range(n)) for r in range(n)]


# ---------------------------------------------------------------------------------------------------------------- peças de uso geral
def pilar_lanterna(l, x, z, y_base, altura, haste="spruce_fence", chama=True):
    col(l, x, z, y_base, y_base + altura - 1, M + haste)
    if chama:
        l.ponto(x, y_base + altura, z, lanterna(False))


def cesta_flores(l, x, y, z, flores=None):
    flores = flores or ["pink_tulip", "white_tulip", "azure_bluet", "dandelion", "cornflower", "oxeye_daisy", "poppy"]
    if l.vazio(x, y, z):
        l.ponto(x, y, z, M + l.rnd.choice(flores))
