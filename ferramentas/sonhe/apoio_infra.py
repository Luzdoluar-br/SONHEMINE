"""Apoio das estruturas INFRA_xxx (ruas modulares, calçadas, cruzamentos, estacionamentos...) e utilidades de desenho em pixel.

PERFIL DA RUA (vale para TODAS as peças de rua do módulo INFRA; é o que faz as bordas casarem):
  Módulo de 16x16. Posição ao longo do eixo transversal i = 0..15:
     0 verge (grama)  1-2 calçada (laje elevada meia altura)  3 meio-fio  4 sarjeta  5..11 asfalto (8 = faixa central)  12 sarjeta  13 meio-fio  14-15 calçada
  Rua leste-oeste: atravessa as bordas oeste e leste em z = 4..12 (asfalto + sarjetas), faixa central em z = 8.
  Rua norte-sul: atravessa as bordas norte e sul em x = 4..12, faixa central em x = 8.
  Lotes 16x32 / 32x16 / 32x32 = vários módulos; o que sobra fora da faixa de rua é o interior da quadra.
O asfalto fica em y=0 (camada de terreno); calçada e meio-fio são lajes em y=1 (meia altura acima do asfalto).
"""
import math
import random

from .nucleo import M, L, O, S, N, B, pal, esc, laj, folha, tronco, lanterna, OPOSTO, VEC, CARD
from . import plantas as PL

# --------------------------------------------------------------------------------------------------------- materiais
ASFALTOS = {
    "comum": ([("gray_concrete", 14), ("black_concrete", 2), ("light_gray_concrete", 1)], "light_gray_concrete"),
    "gasto": ([("gray_concrete", 9), ("black_concrete", 3), ("light_gray_concrete", 3), ("stone", 1)], "light_gray_concrete"),
    "novo": ([("black_concrete", 3), ("gray_concrete", 13)], "light_gray_concrete"),
    "pedra": ([("cobblestone", 4), ("stone", 3), ("andesite", 3), ("mossy_cobblestone", 1), ("polished_andesite", 1)], "stone_bricks"),
    "terra": ([("coarse_dirt", 6), ("dirt", 3), ("grass_path", 2), ("gravel", 1)], "gravel"),
    "tijolo": ([("brick_block", 5), ("red_terracotta", 2), ("granite", 1)], "stone_bricks"),
}

# calçadas: (base, laje a, laje b, laje rara, padrão)
CALCADAS = {
    "cinza": ("stone", "polished_andesite", "smooth_stone", "andesite", "xadrez"),
    "tijolo": ("brick_block", "brick", "stone_brick", "brick", "tijolo"),
    "portuguesa": ("stone", "smooth_quartz", "polished_blackstone", "smooth_quartz", "ondas"),
    "pedra": ("stone_bricks", "stone_brick", "cobblestone", "mossy_cobblestone", "xadrez"),
    "areia": ("smooth_sandstone", "smooth_sandstone", "cut_sandstone", "sandstone", "xadrez"),
    "tuff": ("tuff_bricks", "tuff_brick", "polished_tuff", "tuff", "xadrez"),
    "grafite": ("polished_andesite", "polished_andesite", "andesite", "smooth_stone", "listra"),
}

FIOS = {"liso": "smooth_stone", "andesite": "andesite", "pedra": "stone_brick", "tijolo": "brick", "branco": "smooth_quartz",
        "calcario": "tuff_brick", "granito": "polished_granite", "escuro": "polished_blackstone"}

CORES_CARRO = ["light_blue", "pink", "yellow", "white", "lime", "cyan", "light_gray", "orange", "red", "blue", "magenta"]


class Estilo:
    """Materiais de uma peça de rua. Desenha as 6 'células' do perfil: asfalto, sarjeta, meio-fio, calçada, verge e linhas."""

    def __init__(self, sem=1, calcada="cinza", fio="liso", asfalto="comum", linha="tracejada", cor_linha="yellow", verge="grama"):
        self.rnd = random.Random(sem * 31 + 7)
        pa, sar = ASFALTOS[asfalto]
        self.asfalto_nome = asfalto
        self.p_asf = pal(pa, sem)
        self.sarjeta = sar
        base, a, b, c, pad = CALCADAS[calcada]
        self.cal_base, self.cal_a, self.cal_b, self.cal_c, self.cal_pad = base, a, b, c, pad
        self.fio = FIOS[fio]
        self.linha_tipo = linha
        self.cor_linha = cor_linha + "_concrete"
        self.verge_tipo = verge

    # -- células
    def asfalto(self, l, x, z, sarjeta=False):
        l.ponto(x, 0, z, self.sarjeta if sarjeta else self.p_asf)

    def _laje_calcada(self, x, z):
        r = self.rnd.random()
        p = self.cal_pad
        if p == "xadrez":
            usar_a = ((x >> 1) + (z >> 1)) % 2 == 0
        elif p == "tijolo":
            usar_a = ((x + (z % 2) * 2) // 2 + z) % 2 == 0
        elif p == "ondas":
            usar_a = ((x + 2 * ((z // 2) % 2)) % 6) >= 2
        else:
            usar_a = (x + z) % 3 != 0
        if r < 0.1:
            return self.cal_c
        return self.cal_a if usar_a else self.cal_b

    def calcada(self, l, x, z):
        l.ponto(x, 0, z, self.cal_base)
        l.ponto(x, 1, z, laj(self._laje_calcada(x, z)))

    def meio_fio(self, l, x, z):
        l.ponto(x, 0, z, "stone")
        l.ponto(x, 1, z, laj(self.fio))

    def verge(self, l, x, z, enfeite=True):
        t = self.verge_tipo
        if t == "terra":
            l.ponto(x, 0, z, "coarse_dirt")
        elif t == "pedrisco":
            l.ponto(x, 0, z, "gravel")
        elif enfeite and l.vazio(x, 1, z):
            r = self.rnd.random()
            if r < 0.10:
                PL.flor(l, x, z)
            elif r < 0.30:
                PL.grama_alta(l, x, z)

    def linha(self, l, x, z, cor=None):
        l.ponto(x, 0, z, cor or self.cor_linha)


# --------------------------------------------------------------------------------------------------------- módulo de rua 16x16
def _mascara(bracos, raio, raio_ext):
    A = set()
    for u in range(16):
        for v in range(16):
            if (("W" in bracos and u <= 8) or ("E" in bracos and u >= 8)) and 4 <= v <= 12:
                A.add((u, v))
            if (("N" in bracos and v <= 8) or ("S" in bracos and v >= 8)) and 4 <= u <= 12:
                A.add((u, v))
    opostos = ("W" in bracos and "E" in bracos and len(bracos) == 2) or ("N" in bracos and "S" in bracos and len(bracos) == 2)
    if len(bracos) >= 2 and not opostos:
        for u in range(4, 13):
            for v in range(4, 13):
                A.add((u, v))
    # raio de esquina interno: cantos da quadra onde duas ruas se encontram
    cantos = {"NW": ("N", "W", (4 - raio, 4 - raio), range(0, 4), range(0, 4)),
              "NE": ("N", "E", (13 + raio, 4 - raio), range(13, 16), range(0, 4)),
              "SW": ("S", "W", (4 - raio, 13 + raio), range(0, 4), range(13, 16)),
              "SE": ("S", "E", (13 + raio, 13 + raio), range(13, 16), range(13, 16))}
    for k, (a, b, (cx, cz), us, vs) in cantos.items():
        if a in bracos and b in bracos:
            for u in us:
                for v in vs:
                    if math.hypot(u + 0.5 - cx, v + 0.5 - cz) > raio:
                        A.add((u, v))
    # arredondamento externo (curva em L): canto do quadrado central sem braço nos dois lados
    ext = {"NE": ("N", "E", (13 - raio_ext, 4 + raio_ext), (12, 4)), "NW": ("N", "W", (4 + raio_ext, 4 + raio_ext), (4, 4)),
           "SE": ("S", "E", (13 - raio_ext, 13 - raio_ext), (12, 12)), "SW": ("S", "W", (4 + raio_ext, 13 - raio_ext), (4, 12))}
    if len(bracos) >= 2 and not opostos:
        for k, (a, b, (cx, cz), (cu, cv)) in ext.items():
            if a not in bracos and b not in bracos:
                for u in range(4, 13):
                    for v in range(4, 13):
                        qu = (u < 8.5) == (cu < 8)
                        qv = (v < 8.5) == (cv < 8)
                        if qu and qv and math.hypot(u + 0.5 - cx, v + 0.5 - cz) > raio_ext + 0.5 and (u, v) in A:
                            A.discard((u, v))
    return A


def modulo(l, ox, oz, bracos, e, raio=3, raio_ext=3, zebra="", linhas=True, extra=(), remover=(), verges=True):
    """Desenha um módulo 16x16 de rua com os braços `bracos` (subconjunto de 'NESW') no canto (ox, oz).
    `zebra` = braços que levam faixa de pedestres (senão levam linha de retenção). `extra`/`remover` = células (u,v) de asfalto a mais/a menos."""
    A = _mascara(bracos, raio, raio_ext)
    A |= set(extra)
    A -= set(remover)
    juncao = (("N" in bracos or "S" in bracos) and ("W" in bracos or "E" in bracos))
    for u in range(16):
        for v in range(16):
            x, z = ox + u, oz + v
            if not l.dentro(x, z):
                continue
            if (u, v) in A:
                borda = any((u + dx, v + dz) not in A for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= u + dx < 16 and 0 <= v + dz < 16)
                e.asfalto(l, x, z, sarjeta=borda)
                continue
            vizinho = any((u + dx, v + dz) in A for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if vizinho:
                e.meio_fio(l, x, z)
                continue
            # perfil: verge só na linha 0 (lado norte) e na coluna 0 (lado oeste); a calçada do braço que cruza a borda tem prioridade
            verge = (v == 0 and "N" not in bracos) or (u == 0 and "W" not in bracos) or (u == 0 and v == 0)
            if verge and verges:
                e.verge(l, x, z)
            else:
                e.calcada(l, x, z)
    # ---- linhas centrais
    if linhas and e.linha_tipo != "nenhuma":
        def risco(x, z, i):
            if e.linha_tipo == "tracejada" and (i % 4) >= 2:
                return
            e.linha(l, x, z)

        def traco(arm, us, v, eixo_x):
            for t in us:
                x, z = (ox + t, oz + v) if eixo_x else (ox + v, oz + t)
                if not l.dentro(x, z):
                    continue
                if e.linha_tipo == "dupla":
                    for dv in (-1, 1):
                        xx, zz = (x, z + dv) if eixo_x else (x + dv, z)
                        if l.dentro(xx, zz):
                            e.linha(l, xx, zz)
                else:
                    risco(x, z, (ox + t) if eixo_x else (oz + t))
        reta_x = "W" in bracos and "E" in bracos and not juncao
        reta_y = "N" in bracos and "S" in bracos and not juncao
        if "W" in bracos:
            traco("W", range(0, 16 if reta_x else 3), 8, True)
        if "E" in bracos and not reta_x:
            traco("E", range(14, 16), 8, True)
        if "N" in bracos:
            traco("N", range(0, 16 if reta_y else 3), 8, False)
        if "S" in bracos and not reta_y:
            traco("S", range(14, 16), 8, False)
    # ---- retenção e faixas de pedestres
    br = "WENS" if zebra == "todas" else zebra
    for a in "WENS":
        if a not in bracos or (not juncao and a not in br):
            continue
        z_ = a in br
        if a == "W":
            cells = [(u, v) for v in range(4, 13, 2) for u in (2, 3)] if z_ else [(3, v) for v in range(9, 12)]
        elif a == "E":
            cells = [(u, v) for v in range(4, 13, 2) for u in (13, 14)] if z_ else [(13, v) for v in range(5, 8)]
        elif a == "N":
            cells = [(u, v) for u in range(4, 13, 2) for v in (2, 3)] if z_ else [(u, 3) for u in range(5, 8)]
        else:
            cells = [(u, v) for u in range(4, 13, 2) for v in (13, 14)] if z_ else [(u, 13) for u in range(9, 12)]
        for (u, v) in cells:
            if (u, v) in A and l.dentro(ox + u, oz + v):
                l.ponto(ox + u, 0, oz + v, "white_concrete")


def zebra(l, x, z, eixo, comp=3, larg=9, passo=2, cor="white_concrete", y=0):
    """Faixa de pedestres solta. eixo='x': a pista corre em x (listras compridas em x), a faixa cruza em z de `z` a z+larg-1."""
    for k in range(0, larg, passo):
        for t in range(comp):
            if eixo == "x":
                l.ponto(x + t, y, z + k, cor)
            else:
                l.ponto(x + k, y, z + t, cor)


# --------------------------------------------------------------------------------------------------------- objetos de rua
def poste(l, x, z, d=S, alt=5, mad="spruce", base="stone_brick_wall", luz="lantern", chao=None):
    """Poste de rua: pé de pedra, haste de cerca, capa de laje, braço de escada para o lado `d` e lanterna pendurada na ponta."""
    if chao:
        l.ponto(x, 0, z, chao)
    l.ponto(x, 1, z, base)
    for y in range(2, alt):
        l.ponto(x, y, z, M + mad + "_fence")
    l.ponto(x, alt, z, laj(mad, False))
    dx, dz = VEC[d]
    l.ponto(x + dx, alt, z + dz, esc(mad, d))
    l.ponto(x + dx, alt - 1, z + dz, lanterna(True))


def tampa(l, x, z, tipo="bueiro"):
    """Tampa de bueiro redonda (relevo de blackstone esculpido) ou ralo de sarjeta (grade de ferro sobre fundo preto)."""
    if tipo == "bueiro":
        l.ponto(x, 0, z, "chiseled_polished_blackstone")
    else:
        l.ponto(x, 0, z, "black_concrete")
        l.ponto(x, 1, z, ("minecraft:iron_trapdoor", {"direction": 0, "open_bit": False, "upside_down_bit": False}))


def hidrante(l, x, z, cor="red"):
    l.ponto(x, 1, z, M + cor + "_concrete")
    l.ponto(x, 2, z, laj("red_nether_brick" if cor == "red" else "brick"))


def pare(l, x, z):
    """Placa de PARE sem texto: haste de pedra e ferro, bloco vermelho com tampa branca."""
    l.ponto(x, 1, z, M + "stone_brick_wall")
    l.ponto(x, 2, z, M + "iron_bars")
    l.ponto(x, 3, z, M + "red_concrete")
    l.ponto(x, 4, z, laj("smooth_quartz"))


def semaforo(l, x, z, aceso="green", d=S, alt=4):
    """Semáforo de poste: 3 lâmpadas empilhadas (vermelho, amarelo, verde). Só a cor `aceso` é viva; as outras ficam em terracota apagada."""
    l.ponto(x, 1, z, M + "stone_brick_wall")
    for y in range(2, alt):
        l.ponto(x, y, z, M + "polished_blackstone_wall")
    cores = {"red": ("red_concrete", "red_terracotta"), "yellow": ("yellow_concrete", "yellow_terracotta"), "green": ("lime_concrete", "green_terracotta")}
    l.ponto(x, alt, z, M + "black_concrete")
    for k, c in enumerate(("red", "yellow", "green")):
        l.ponto(x, alt + 1 + k, z, M + cores[c][0 if c == aceso else 1])
    l.ponto(x, alt + 4, z, M + "black_concrete")


def carro(l, x, z, eixo="z", sentido=-1, cor="light_blue", y=0, comp=6):
    """Sedã 3 x comp x 3. eixo 'z': corre ao longo de z (frente para o NORTE se sentido=-1, SUL se +1); eixo 'x': OESTE (-1) / LESTE (+1).
    (x, z) é o canto mínimo da pegada. `y` = camada do chão (as rodas ficam em y+1)."""
    corpo = M + cor + "_concrete"
    cab = range(2, comp - 2)

    def P(a, b, h, bl):                                 # a = ao longo do carro (0 = frente), b = 0..2 transversal
        k = a if sentido < 0 else comp - 1 - a
        if eixo == "z":
            l.ponto(x + b, y + h, z + k, bl)
        else:
            l.ponto(x + k, y + h, z + b, bl)
    for a in range(comp):
        for b in range(3):
            roda = (b in (0, 2)) and a in (1, comp - 2)
            P(a, b, 1, M + "black_concrete" if roda else corpo)
            if a in cab:
                P(a, b, 2, M + "light_gray_stained_glass")
                P(a, b, 3, corpo)
    for b in (0, 2):
        P(0, b, 1, M + "yellow_stained_glass")
        P(comp - 1, b, 1, M + "red_concrete")


def arvore_calcada(l, x, z, esp="jovem", altura=None):
    """Árvore em canteiro de calçada: tira a laje do pé, planta em terra e põe uma borda baixa de pedra."""
    l.ponto(x, 0, z, "coarse_dirt")
    l.blocos.pop((x, 1, z), None)
    PL.arvore(l, x, z, esp, altura=altura, raiz=False)


def canteiro_calcada(l, x, z, flores=("azure_bluet", "white_tulip")):
    """Cova de árvore sem árvore ou floreira de meio bloco: terra com flor e laje de borda dos lados."""
    l.ponto(x, 0, z, "coarse_dirt")
    l.blocos.pop((x, 1, z), None)
    l.ponto(x, 1, z, M + l.rnd.choice(flores))


# --------------------------------------------------------------------------------------------------------- letras 3x5
FONTE = {
    "A": "010101111101101", "B": "110101110101110", "C": "011100100100011", "D": "110101101101110", "E": "111100110100111",
    "F": "111100110100100", "G": "011100101101011", "H": "101101111101101", "I": "111010010010111", "J": "001001001101010",
    "K": "101101110101101", "L": "100100100100111", "M": "101111111101101", "N": "110101101101101", "O": "010101101101010",
    "P": "110101110100100", "Q": "010101101111011", "R": "110101110101101", "S": "011100010001110", "T": "111010010010010",
    "U": "101101101101111", "V": "101101101101010", "W": "101101111111101", "X": "101101010101101", "Y": "101101010010010",
    "Z": "111001010100111", " ": "000000000000000", "-": "000000111000000", ".": "000000000000010", "1": "010110010010111",
    "2": "110001010100111", "3": "110001010001110", "4": "101101111001001", "5": "111100110001110", "0": "010101101101010",
}


def largura_texto(txt, esp=1):
    return len(txt) * 3 + (len(txt) - 1) * esp


def letras(l, xi, y, z, txt, bloco, olhando=N, esp=1, escala=1):
    """Escreve `txt` com blocos num plano vertical (z fixo). `olhando` = lado de onde o texto se lê (N = visto do norte: a 1ª letra fica a
    LESTE). `xi` = coluna da 1ª letra (borda de onde começa). `y` = linha de baixo. Cada pixel vira escala x escala."""
    col = 0
    for ch in txt:
        g = FONTE.get(ch, FONTE[" "])
        for r in range(5):
            for c in range(3):
                if g[r * 3 + c] == "1":
                    for sx in range(escala):
                        for sy in range(escala):
                            k = (col + c) * escala + sx
                            xx = xi - k if olhando == N else xi + k
                            l.ponto(xx, y + (4 - r) * escala + sy, z, bloco)
        col += 3 + esp


# --------------------------------------------------------------------------------------------------------- geometria utilitária
def disco(l, cx, cz, r, y, bl, borda=None, cond=None):
    """Preenche um disco de raio r em y; `borda` pinta só o anel externo."""
    for x in range(int(cx - r) - 1, int(cx + r) + 2):
        for z in range(int(cz - r) - 1, int(cz + r) + 2):
            d = math.hypot(x - cx, z - cz)
            if d <= r + 0.3 and l.dentro(x, z) and (cond is None or cond(x, z)):
                l.ponto(x, y, z, borda if (borda and d > r - 0.7) else bl)


def rampa_x(l, x1, x2, z1, z2, y0, y1, bl_cheio, bl_laje):
    """Rampa entre x1 e x2 subindo de y0 a y1 (em degraus de meio bloco: laje, cheio, laje...)."""
    n = abs(x2 - x1)
    for i in range(n + 1):
        x = x1 + (1 if x2 > x1 else -1) * i
        h = y0 + (y1 - y0) * i / max(1, n)
        for z in range(z1, z2 + 1):
            ybase = int(h)
            for yy in range(0, ybase):
                l.ponto(x, yy, z, bl_cheio)
            l.ponto(x, ybase, z, bl_cheio if h - ybase >= 0.75 else laj(bl_laje))
