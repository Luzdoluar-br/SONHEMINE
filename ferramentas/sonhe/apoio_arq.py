"""Apoio dos ELEMENTOS ARQUITETÔNICOS (ARCH_001 … ARCH_035): muros, portões, cercas, fachadas isoladas, telhados soltos, chaminés,
varandas, escadas externas, entradas, garagens e peças modulares.

Convenção do kit: x = leste, z = sul, y = cima; FRENTE = NORTE (z menor); y=0 é o terreno, a construção começa em y=1.
Quem olha a fachada do lado norte enxerga o LESTE à esquerda: texto legível de frente cresce para o OESTE (x diminui).
"""
import math

from . import paletas as PL
from . import telhados as TL
from .nucleo import M, L, O, S, N, esc, laj, tronco, lanterna, bloco_porta, cerca_nome, pal, B, folha, portao, VEC, CARD, OPOSTO

# ---------------------------------------------------------------------------------------------------------------- materiais
TELHA = PL.telhado


def p_tijolo(s=1):
    return pal([("brick_block", 7), ("red_terracotta", 2), ("granite", 1)], s)


def p_pedra(s=1):
    return pal([("stone_bricks", 5), ("mossy_stone_bricks", 1), ("cracked_stone_bricks", 1), ("andesite", 1)], s)


def p_rocha(s=1):
    return pal([("cobblestone", 4), ("mossy_cobblestone", 2), ("andesite", 2), ("stone", 2), ("tuff", 1)], s)


def p_reboco(s=1, tom="branco"):
    tons = {"branco": [("white_concrete", 5), ("calcite", 3), ("smooth_quartz", 1)],
            "rosa": [("pink_terracotta", 5), ("white_terracotta", 2), ("calcite", 1)],
            "creme": [("smooth_sandstone", 14), ("cut_sandstone", 3), ("calcite", 1)],
            "azul": [("light_blue_terracotta", 5), ("white_terracotta", 2), ("calcite", 2)],
            "amarelo": [("smooth_sandstone", 4), ("yellow_terracotta", 1), ("cut_sandstone", 3)],
            "verde": [("green_terracotta", 4), ("lime_terracotta", 1), ("white_terracotta", 2)],
            "cinza": [("light_gray_concrete", 5), ("smooth_stone", 2), ("white_concrete", 1)],
            "lilas": [("pink_terracotta", 2), ("white_terracotta", 4), ("calcite", 2), ("purple_terracotta", 1)]}[tom]
    return pal(tons, s)


def p_calcada(s=1):
    return pal(PL.CAL_CALCADA, s)


def p_tabua(s=1):
    return pal([("oak_planks", 3), ("birch_planks", 2), ("spruce_planks", 1)], s)


# ---------------------------------------------------------------------------------------------------------------- terreno
def calcada(l, z1=0, z2=1, x1=0, x2=None, meio_fio=True, semente=3):
    """Calçada de pedra clara ao longo da borda norte; meio-fio em z1 (a placa fica sobre ele)."""
    x2 = l.W - 1 if x2 is None else x2
    p = p_calcada(semente)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            l.ponto(x, 0, z, p)
        if meio_fio:
            l.ponto(x, 0, z1, M + "smooth_stone")


def piso(l, x1, z1, x2, z2, p, y=0):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if l.dentro(x, z):
                l.ponto(x, y, z, p)


def tufos(l, x1, z1, x2, z2, dens=0.2, flor=0.05, alta=0.0):
    """Grama alta, flores e samambaias esparsas sobre grama livre."""
    fl = ["dandelion", "white_tulip", "azure_bluet", "oxeye_daisy", "pink_tulip", "cornflower"]
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if not l.dentro(x, z) or l.n(x, 0, z) != "grass_block" or not l.vazio(x, 1, z):
                continue
            r = l.rnd.random()
            if r < flor:
                l.ponto(x, 1, z, M + l.rnd.choice(fl))
            elif r < flor + dens:
                l.ponto(x, 1, z, M + ("fern" if l.rnd.random() < alta else "short_grass"))


def arbusto_fofo(l, x, z, nome="azalea_leaves", r=1, h=1):
    """Moita de folhas persistentes (1-2 blocos de altura) sem invadir construção."""
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            if dx * dx + dz * dz <= r * r + 1 and l.dentro(x + dx, z + dz):
                for y in range(1, h + 1):
                    if l.vazio(x + dx, y, z + dz) and l.rnd.random() > 0.12:
                        l.ponto(x + dx, y, z + dz, folha(nome))


# ---------------------------------------------------------------------------------------------------------------- peças de parede
def reto(l, x1, x2, z, y1, y2, b):
    l.caixa(x1, y1, z, x2, y2, z, b)


def lateral(l, x, z1, z2, y1, y2, b):
    l.caixa(x, y1, z1, x, y2, z2, b)


CHEIO = {"brick": "brick_block", "stone": "stone", "smooth_stone": "smooth_stone", "cut_sandstone": "cut_sandstone", "quartz": "quartz_block"}


def pilar(l, x, z, h, corpo, larg=1, base=None, capa="stone_brick", lampada=False, y0=1):
    """Pilar quadrado `larg` x `larg`: pé (`base`, 1 bloco), corpo até y=h, capitel (anel de lajes + bloco central + laje) e lanterna opcional."""
    for dx in range(larg):
        for dz in range(larg):
            for y in range(y0, h + 1):
                l.ponto(x + dx, y, z + dz, base if (base and y == y0) else corpo)
    if capa:
        for dx in range(-1, larg + 1):
            for dz in range(-1, larg + 1):
                if not l.dentro(x + dx, z + dz):
                    continue
                miolo = 0 <= dx < larg and 0 <= dz < larg
                l.ponto(x + dx, h + 1, z + dz, B(CHEIO.get(capa, capa + "s")) if miolo else laj(capa))
        for dx in range(larg):
            for dz in range(larg):
                l.ponto(x + dx, h + 2, z + dz, laj(capa))
    if lampada:
        l.ponto(x, h + (3 if capa else 1), z, lanterna(False))


def arco_x(l, cx, y_mola, z, meia, mat, esp=1, y_base=1, abertura=True, dz_extra=0):
    """Vão em arco de meio círculo num muro que corre ao longo de x (plano x-y em z..z+esp-1).
    cx = centro, meia = meia-largura do vão, y_mola = nível de onde o arco começa a curvar. Abre o vão e põe a moldura `mat` em volta.
    Devolve a altura livre (y) do centro."""
    topos = {}
    for dx in range(-meia, meia + 1):
        k = math.sqrt(max(0.0, (meia + 0.25) ** 2 - dx * dx))
        topos[cx + dx] = y_mola + int(round(k)) - 1 if abertura else y_mola
    for x, t in topos.items():
        for e in range(esp):
            for y in range(y_base, t + 1):
                l.ponto(x, y, z + e, "air")
    # moldura: um bloco acima de cada coluna + preenchimento lateral
    for x, t in topos.items():
        viz = [topos.get(x - 1, t), topos.get(x + 1, t)]
        for e in range(esp):
            for y in range(t + 1, max(viz + [t]) + 2):
                if y <= t + 1 or y <= max(viz):
                    l.ponto(x, y, z + e, mat)
    for e in range(esp):
        for ya in range(y_base, y_mola + 1):
            l.ponto(cx - meia - 1, ya, z + e, mat)
            l.ponto(cx + meia + 1, ya, z + e, mat)
    return topos[cx]


def contraforte(l, x, z0, prof, h, corpo, stair=None, larg=1, sentido_fora=S, base_y=1):
    """Contraforte atrás de uma fachada isolada: coluna que desce em degraus da altura h (junto à fachada em z0) até 1 bloco (z0+prof-1).
    `stair` = nome da escada (ex.: 'stone_brick'); a escada fica no topo de cada degrau, subindo para a fachada."""
    for k in range(prof):
        z = z0 + k
        alt = max(1, h - (2 * k if k < prof - 1 else h))
        alt = max(1, h - int(round(k * (h - 1) / max(1, prof - 1))))
        for dx in range(larg):
            for y in range(base_y, base_y + alt - 1):
                l.ponto(x + dx, y, z, corpo)
            if stair:
                l.ponto(x + dx, base_y + alt - 1, z, esc(stair, N))
            else:
                l.ponto(x + dx, base_y + alt - 1, z, corpo)


def janela_n(l, x, y, z, w, h, vidro="glass_pane", moldura=None, peitoril=None, verga=None):
    """Janela num plano z (fachada norte): vidro w x h em (x..x+w-1, y..y+h-1) com moldura de 1 bloco, peitoril de laje e verga."""
    for dx in range(w):
        for dy in range(h):
            l.ponto(x + dx, y + dy, z, vidro)
    if moldura:
        for dy in range(h):
            l.ponto(x - 1, y + dy, z, moldura)
            l.ponto(x + w, y + dy, z, moldura)
        for dx in range(-1, w + 1):
            l.ponto(x + dx, y + h, z, verga or moldura)
            l.ponto(x + dx, y - 1, z, peitoril or moldura)


def porta_n(l, x, y, z, madeira="spruce", aberta=False, hinge=False):
    """Porta voltada para o norte (fora = norte) em (x, y..y+1, z)."""
    l.ponto(x, y, z, bloco_porta(madeira, N, False, hinge, aberta))
    l.ponto(x, y + 1, z, bloco_porta(madeira, N, True, hinge, aberta))


def toldo(l, x1, x2, z, y, largura_z, cores=("red_wool", "white_wool"), tipo="degrau"):
    """Toldo listrado inclinado (carpets/blocos de lã) saindo da fachada (z) para o norte, descendo `largura_z` blocos."""
    for x in range(x1, x2 + 1):
        c = cores[(x - x1) % len(cores)]
        for k in range(largura_z):
            l.ponto(x, y - k, z - 1 - k, M + c)


# ---------------------------------------------------------------------------------------------------------------- letreiro em pixels
_G = {
    "A": ["010", "101", "111", "101", "101"], "B": ["110", "101", "110", "101", "110"], "C": ["011", "100", "100", "100", "011"],
    "D": ["110", "101", "101", "101", "110"], "E": ["111", "100", "110", "100", "111"], "F": ["111", "100", "110", "100", "100"],
    "G": ["011", "100", "101", "101", "011"], "H": ["101", "101", "111", "101", "101"], "I": ["111", "010", "010", "010", "111"],
    "J": ["001", "001", "001", "101", "010"], "K": ["101", "101", "110", "101", "101"], "L": ["100", "100", "100", "100", "111"],
    "M": ["10001", "11011", "10101", "10001", "10001"], "N": ["110", "101", "101", "101", "101"], "O": ["010", "101", "101", "101", "010"],
    "P": ["110", "101", "110", "100", "100"], "Q": ["010", "101", "101", "110", "011"], "R": ["110", "101", "110", "101", "101"],
    "S": ["011", "100", "010", "001", "110"], "T": ["111", "010", "010", "010", "010"], "U": ["101", "101", "101", "101", "111"],
    "V": ["101", "101", "101", "101", "010"], "W": ["10001", "10001", "10101", "11011", "10001"], "X": ["101", "101", "010", "101", "101"],
    "Y": ["101", "101", "010", "010", "010"], "Z": ["111", "001", "010", "100", "111"],
    "0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"], "2": ["110", "001", "010", "100", "111"],
    "3": ["110", "001", "010", "001", "110"], "4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "110", "001", "110"],
    "6": ["011", "100", "111", "101", "111"], "7": ["111", "001", "010", "010", "010"], "8": ["111", "101", "111", "101", "111"],
    "9": ["111", "101", "111", "001", "110"], " ": ["00", "00", "00", "00", "00"], "-": ["000", "000", "111", "000", "000"],
}


def largura_texto(txt):
    return sum(len(_G[c][0]) for c in txt) + (len(txt) - 1)


def texto(l, xc, y, z, txt, b):
    """Letras de 3x5 blocos no plano z, legíveis de quem olha do NORTE, centradas em xc. `y` = linha de baixo."""
    txt = txt.upper()
    w = largura_texto(txt)
    x_oeste_dir = xc + w // 2             # a 1ª letra fica à esquerda de quem olha do norte = lado LESTE
    x = x_oeste_dir
    for ch in txt:
        g = _G[ch]
        gw = len(g[0])
        for r, linha in enumerate(g):
            for c, px in enumerate(linha):
                if px == "1":
                    l.ponto(x - c, y + 4 - r, z, b)
        x -= gw + 1


# ---------------------------------------------------------------------------------------------------------------- telhados soltos
def vigas_e_pilares(l, x1, z1, x2, z2, y_topo, poste, viga, passo_x=None, passo_z=None):
    """Postes nos cantos (e a cada `passo`) de y=1 até y_topo; vigas horizontais em y_topo ligando os postes. `viga` é tronco(...) ou bloco."""
    xs = sorted({x1, x2} | set(range(x1 + passo_x, x2, passo_x) if passo_x else []))
    zs = sorted({z1, z2} | set(range(z1 + passo_z, z2, passo_z) if passo_z else []))
    for x in xs:
        for z in (z1, z2):
            for y in range(1, y_topo + 1):
                l.ponto(x, y, z, poste)
    for z in zs:
        for x in (x1, x2):
            for y in range(1, y_topo + 1):
                l.ponto(x, y, z, poste)
    for x in range(x1, x2 + 1):
        for z in (z1, z2):
            l.ponto(x, y_topo, z, viga("x") if callable(viga) else viga)
    for z in range(z1, z2 + 1):
        for x in (x1, x2):
            l.ponto(x, y_topo, z, viga("z") if callable(viga) else viga)


def lanterna_pend(l, x, y, z):
    l.ponto(x, y, z, lanterna(True))


def floreira(l, x1, z1, x2, z2, y=1, borda="stone_brick_slab", terra="dirt", flores=None, dens=0.8):
    flores = flores or ["pink_tulip", "white_tulip", "azure_bluet", "oxeye_daisy", "red_tulip"]
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            l.ponto(x, y - 1 if y > 0 else 0, z, "coarse_dirt")
            borda_ = x in (x1, x2) or z in (z1, z2)
            if borda_:
                l.ponto(x, y, z, laj(borda) if borda.endswith("slab") else B(borda))
            elif l.rnd.random() < dens:
                l.ponto(x, y, z, M + l.rnd.choice(flores))


def trepadeira(l, x, y, z, lado, comprimento=2):
    """Vinha pendurada: `lado` = direção (L,O,S,N) do bloco ao qual ela se agarra."""
    bit = {S: 1, O: 2, N: 4, L: 8}[lado]
    for k in range(comprimento):
        if l.vazio(x, y - k, z):
            l.ponto(x, y - k, z, (M + "vine", {"vine_direction_bits": bit}))
