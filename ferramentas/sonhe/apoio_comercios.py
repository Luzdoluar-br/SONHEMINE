"""Apoio dos COMÉRCIOS (SHOP): calçada, corpo do prédio com fachada em vitrine, toldo listrado, letreiros em pixel-art, coberturas
(platibanda, caixa d'água, antena) e mobília de loja (balcões, gôndolas, mesas, caixa, vitrines).

Convenção (igual ao kit): x = leste, z = sul, y = cima; frente = NORTE; piso do térreo em y=1 (pé em y=2).
Uma fachada é descrita por `face` ("N","S","L","O") + `ref` (a coordenada fixa da parede) e um plano em texto, ex.: "P1 V5 P1 D P1 V5 P1".
"""
import math

from . import casa as C
from . import paletas as PL
from . import telhados as TL
from .nucleo import M, L, O, S, N, esc, laj, pal, B, folha, cerca_nome, portao, lanterna, tronco, bloco_porta, maq, CARD, VEC, OPOSTO
from .plantas import arvore, arbusto, canteiro, gramado, flor, FLORES_PASTEL

# ------------------------------------------------------------------------------------------------ paletas extras
EXTRA = {
    "azulejo": ([("white_terracotta", 5), ("smooth_quartz", 2), ("calcite", 2), ("light_gray_terracotta", 1)], "stripped_birch_log",
                [("stone_bricks", 3), ("polished_andesite", 2)], "smooth_quartz", "birch", "red_terracotta"),
    "vinho": ([("red_nether_brick", 5), ("brick_block", 3), ("red_terracotta", 1)], "stripped_dark_oak_log",
              [("polished_blackstone", 3), ("stone_bricks", 1)], "dark_oak_planks", "dark_oak", "dark_oak_planks"),
    "manteiga": ([("yellow_terracotta", 3), ("smooth_sandstone", 4), ("cut_sandstone", 2), ("white_terracotta", 1)], "stripped_birch_log",
                 [("stone_bricks", 3), ("sandstone", 1)], "birch_planks", "birch", "orange_terracotta"),
    "salmao": ([("pink_terracotta", 3), ("orange_terracotta", 2), ("white_terracotta", 2), ("smooth_sandstone", 1)], "stripped_birch_log",
               [("stone_bricks", 3), ("brick_block", 1)], "white_concrete", "birch", "red_terracotta"),
    "ciano": ([("cyan_terracotta", 3), ("light_blue_terracotta", 3), ("white_terracotta", 2)], "stripped_spruce_log",
              [("stone_bricks", 3), ("cobblestone", 1)], "white_concrete", "spruce", "yellow_terracotta"),
    "lima": ([("lime_terracotta", 3), ("smooth_sandstone", 3), ("white_terracotta", 2), ("calcite", 1)], "stripped_birch_log",
             [("stone_bricks", 3), ("andesite", 1)], "birch_planks", "birch", "green_terracotta"),
    "cacau": ([("brown_terracotta", 4), ("terracotta", 3), ("smooth_sandstone", 1)], "stripped_dark_oak_log",
              [("polished_andesite", 2), ("stone_bricks", 2)], "birch_planks", "dark_oak", "yellow_terracotta"),
    "magenta": ([("magenta_terracotta", 3), ("pink_terracotta", 2), ("white_terracotta", 2)], "stripped_cherry_log",
                [("diorite", 2), ("polished_diorite", 2)], "white_concrete", "cherry", "purple_terracotta"),
}


def paleta(nome, semente):
    """Paleta de parede por nome: usa o kit (paletas.PAREDES) ou a coleção EXTRA daqui. Mesmo formato do kit."""
    if nome in PL.PAREDES:
        return PL.paleta_parede(nome, semente)
    p, canto, rodape, trim, madeira, acento = EXTRA[nome]
    return {"parede": pal(p, semente), "canto": canto, "rodape": pal(rodape, semente + 1), "trim": trim, "madeira": madeira,
            "acento": acento, "nome": nome}


ESCADA_DE = {"birch_planks": "birch", "oak_planks": "oak", "spruce_planks": "spruce", "dark_oak_planks": "dark_oak", "cherry_planks": "cherry",
             "acacia_planks": "acacia", "pale_oak_planks": "pale_oak", "smooth_quartz": "smooth_quartz", "stone_bricks": "stone_brick",
             "brick_block": "brick", "white_concrete": "stone_brick", "white_terracotta": "stone_brick", "light_gray_concrete": "stone_brick",
             "smooth_sandstone": "smooth_sandstone", "polished_andesite": "polished_andesite", "cobblestone": "stone", "mud_bricks": "mud_brick",
             "mangrove_planks": "mangrove", "jungle_planks": "jungle"}
LAJE_DE = {"stone_brick": "stone_brick", "brick": "brick", "quartz": "quartz", "smooth_quartz": "smooth_quartz", "normal_stone": "smooth_stone"}


def esc_de(trim):
    return ESCADA_DE.get(trim, "stone_brick")


def laj_de(trim):
    base = ESCADA_DE.get(trim, "stone_brick")
    return base


# ------------------------------------------------------------------------------------------------ terreno
CALCADAS = {
    "cinza": [("stone", 4), ("polished_andesite", 3), ("andesite", 1)],
    "claro": [("polished_andesite", 3), ("calcite", 1), ("stone", 2)],
    "tijolinho": [("brick_block", 4), ("red_terracotta", 2), ("granite", 1)],
    "lajota": [("light_gray_concrete", 3), ("stone", 2), ("polished_andesite", 2)],
    "bege": [("smooth_sandstone", 4), ("cut_sandstone", 2), ("sandstone", 1)],
}


def calcada(l, z_fim, estilo="cinza", x1=0, x2=None, z_ini=0, meio_fio=True, portuguesa=False):
    """Calçada em z_ini..z_fim-1 (y=0) com meio-fio na linha z=0. `portuguesa`: mosaico ondulado branco e preto."""
    x2 = l.W - 1 if x2 is None else x2
    for x in range(x1, x2 + 1):
        for z in range(z_ini, z_fim):
            if portuguesa:
                onda = int(round(1.3 * math.sin(x * 0.85)))
                b = "calcite" if (z + onda) % 2 == 0 else "polished_blackstone"
            else:
                b = pal(CALCADAS[estilo], 11 + x * 3 + z)
            l.ponto(x, 0, z, b)
        if meio_fio and z_ini == 0:
            l.ponto(x, 0, 0, M + "smooth_stone")


def piso_area(l, x1, z1, x2, z2, y, itens, semente=3):
    l.piso(x1, z1, x2, z2, y, pal(itens, semente))


def xadrez(l, x1, z1, x2, z2, y, b1, b2):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            l.ponto(x, y, z, b1 if (x + z) % 2 == 0 else b2)


def listrado_piso(l, x1, z1, x2, z2, y, b1, b2, eixo="x"):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            l.ponto(x, y, z, b1 if ((x if eixo == "x" else z) % 2 == 0) else b2)


def poste_luz(l, x, z, altura=4, madeira="spruce", lado=None):
    """Poste simples de cerca com lanterna pendurada num braço (lado = direção do braço: L/O/S/N)."""
    for y in range(1, altura):
        l.ponto(x, y, z, cerca_nome(madeira))
    d = lado if lado is not None else S
    dx, dz = VEC[d]
    l.ponto(x, altura, z, M + madeira + "_planks")
    l.ponto(x + dx, altura, z + dz, M + madeira + "_planks")
    l.ponto(x + dx, altura - 1, z + dz, lanterna(True))


def arvore_calcada(l, x, z, especie="jovem", pit=True):
    """Árvore na calçada com canteirinho de terra ao redor (y=0)."""
    if pit:
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if l.dentro(x + dx, z + dz):
                    l.ponto(x + dx, 0, z + dz, "coarse_dirt" if (dx or dz) else "dirt")
    arvore(l, x, z, especie)


def quintal(l, x1, z1, x2, z2, y0=0, piso="grama"):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if not l.dentro(x, z):
                continue
            if piso == "cimento":
                l.ponto(x, y0, z, pal([("light_gray_concrete", 3), ("stone", 2), ("polished_andesite", 1)], 7 + x + z))
            elif piso == "terra":
                l.ponto(x, y0, z, pal([("coarse_dirt", 3), ("dirt", 2), ("grass_path", 1)], 9 + x * 2 + z))
            elif piso == "tijolo":
                l.ponto(x, y0, z, pal([("brick_block", 3), ("red_terracotta", 1)], 13 + x + z))


def muro(l, x1, z1, x2, z2, y1=1, y2=2, bloco=None, tampa="stone_brick_slab"):
    bloco = bloco or pal([("stone_bricks", 3), ("cobblestone", 1), ("andesite", 1)], 17)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            for y in range(y1, y2 + 1):
                l.ponto(x, y, z, bloco)
            if tampa:
                l.ponto(x, y2 + 1, z, laj(tampa))


# ------------------------------------------------------------------------------------------------ corpo do prédio
class Predio:
    """Geometria de um prédio comercial. Níveis: piso de cada andar em `ys[k]` (pé em ys[k]+1); forro final em `topo`."""

    def __init__(self):
        self.pontos = {}

    def interior(self, k=0):
        return [(x, z) for (x, z) in self.cel if (x, z) not in self.anel]

    def sala(self, l, nome, x1, z1, x2, z2, k=0):
        l.salas.append((nome, x1, z1, x2, z2, self.ys[k] + 1))

    def pe(self, k=0):
        return self.ys[k] + 1


def _cantos(cel):
    out = set()
    for (x, z) in cel:
        e, w, s, n = [(x + dx, z + dz) in cel for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        if (not e or not w) and (not s or not n):
            out.add((x, z))
        elif e and w and s and n and any((x + dx, z + dz) not in cel for dx, dz in ((1, 1), (1, -1), (-1, 1), (-1, -1))):
            out.add((x, z))
    return out


def corpo(l, x0, z0, w, d, niveis=(3,), pa=None, cortes=(), piso="tabua", forro=None, cantos=True, cornija=True, rodape=True, registrar=True):
    """Fundação, paredes de cada nível (pé-direito = niveis[k]), cornija, forros. Recortes retangulares (`cortes`) viram recuos/chanfros.
    `pa` = dict de paleta (paleta())."""
    P = Predio()
    P.x0, P.z0, P.x1, P.z1 = x0, z0, x0 + w - 1, z0 + d - 1
    cel = {(x, z) for x in range(P.x0, P.x1 + 1) for z in range(P.z0, P.z1 + 1)}
    for (xa, za, xb, zb) in cortes:
        cel -= {(x, z) for x in range(xa, xb + 1) for z in range(za, zb + 1)}
    P.cel = cel
    P.anel = {c for c in cel if any((c[0] + dx, c[1] + dz) not in cel for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    P.pa = pa
    P.cantos = _cantos(cel) if cantos else set()
    P.ys, P.phs = [], list(niveis)
    pisos = PL.PISOS.get(piso, piso) if isinstance(piso, str) else piso
    y = 1
    for k, ph in enumerate(niveis):
        P.ys.append(y)
        if k == 0:
            for (x, z) in cel:
                l.ponto(x, y, z, pal(pisos, 3 + x + z) if isinstance(pisos, list) else pisos)
        for (x, z) in P.anel:
            for yy in range(y + 1, y + ph + 2):
                l.ponto(x, yy, z, pa["parede"])
            if rodape and k == 0:
                l.ponto(x, y + 1, z, pa["rodape"])
            if cornija:
                l.ponto(x, y + ph + 1, z, B(pa["trim"]))
        for (x, z) in P.cantos:
            for yy in range(y + 1, y + ph + 2):
                l.ponto(x, yy, z, tronco(pa["canto"], "y"))
        # forro/piso do nível de cima
        yf = y + ph + 1
        mat = forro if forro is not None else pal(PL.PISOS["tabua" if k % 2 == 0 else "tabua_escura"], 7 + k)
        for (x, z) in cel:
            if (x, z) not in P.anel:
                l.ponto(x, yf, z, mat)
        y = yf
    P.topo = y
    if registrar:
        l.caixas.append((P.x0, P.z0, P.x1, P.z1))
    return P


# ------------------------------------------------------------------------------------------------ fachada em plano de texto
def mapa(face, ref):
    """(P(u,y)->(x,y,z), fora). `u` corre ao longo da parede; `ref` é a coordenada fixa."""
    if face == "N":
        return (lambda u, y: (u, y, ref)), N
    if face == "S":
        return (lambda u, y: (u, y, ref)), S
    if face == "O":
        return (lambda u, y: (ref, y, u)), O
    return (lambda u, y: (ref, y, u)), L


def _segs(plano):
    out = []
    if isinstance(plano, str):
        plano = plano.split()
    for it in plano:
        if isinstance(it, str):
            t, w = it[0], (int(it[1:]) if len(it) > 1 else 1)
            out.append((t, w, {}))
        else:
            t, w = it[0], it[1]
            out.append((t, w, it[2] if len(it) > 2 else {}))
    return out


def degrau_entrada(l, face, ref, u, y_piso, trim, larg=1, fora_k=1):
    P, fora = mapa(face, ref)
    vx, vz = VEC[fora]
    for du in range(-(larg // 2), larg - larg // 2):
        x, y, z = P(u + du, y_piso)
        l.ponto(x + vx * fora_k, y, z + vz * fora_k, esc(esc_de(trim), OPOSTO[fora]))


def fachada(l, face, ref, u0, plano, y_piso, ph, pa, vidro="glass_pane", emb=1, madeira=None, peitoril=False, principal=False, bandeira=None,
            degrau=True, mullion=0, porta_vidro=None):
    """Compõe uma parede segundo `plano`. Tipos: P parede · T pilar de tronco · V vitrine · J janela (como V) · Q arco (vitrine com cantos chanfrados) ·
    D porta simples (batentes de trim automáticos) · X porta dupla · A vão aberto · G grade de ferro + vidro.
    Cada item: 'V5' ou ('V', 5, {opções}); opções: emb, vidro, bandeira (cor da vidraça da última fileira), peitoril, mullion.
    Devolve {'portas': [u...]}."""
    P, fora = mapa(face, ref)
    r0, rt = y_piso + 1, y_piso + ph
    madeira = madeira or pa["madeira"]
    trim = pa["trim"]
    vx, vz = VEC[fora]
    esq = O if face in ("N", "S") else N          # direção de u decrescente
    dire = L if face in ("N", "S") else S
    res = {"portas": []}
    u = u0
    segs = _segs(plano)

    def poe(uu, y, b):
        x, yy, z = P(uu, y)
        l.ponto(x, yy, z, b)

    def trim_col(uu):
        for y in range(r0, r0 + 3):
            poe(uu, y, B(trim))

    for i, (t, w, op) in enumerate(segs):
        e = op.get("emb", emb)
        vd = op.get("vidro", vidro)
        ban = op.get("bandeira", bandeira)
        pt = op.get("peitoril", peitoril)
        mu = op.get("mullion", mullion)
        if t == "P":
            for uu in range(u, u + w):
                for y in range(r0, rt + 1):
                    poe(uu, y, pa["parede"] if y > r0 or True else pa["rodape"])
                poe(uu, r0, pa["rodape"])
        elif t == "T":
            for uu in range(u, u + w):
                for y in range(r0, rt + 1):
                    poe(uu, y, tronco(pa["canto"], "y"))
        elif t in ("V", "J", "Q", "G"):
            for k, uu in enumerate(range(u, u + w)):
                for y in range(r0, rt + 1):
                    if y - r0 < e:
                        poe(uu, y, pa["rodape"])
                    else:
                        v = vd
                        if t == "G":
                            v = "iron_bars"
                        if ban and y == rt:
                            v = ban
                        if mu and k % mu == mu - 1 and k != w - 1 and t != "G":
                            v = B(trim)
                        poe(uu, y, v)
                if pt:
                    x, yy, z = P(uu, r0 + e)
                    l.ponto(x + vx, yy, z + vz, laj(esc_de(trim)))
            if t == "Q" and w >= 3:
                for uu, d in ((u, esq), (u + w - 1, dire)):
                    poe(uu, rt, (B(esc_de(trim) + "_stairs"), {"weirdo_direction": d, "upside_down_bit": True}))
        elif t in ("D", "X"):
            nd = 1 if t == "D" else 2
            for k in range(nd):
                uu = u + k
                hinge = (k == 1)
                poe(uu, r0, bloco_porta(madeira, fora, False, hinge))
                poe(uu, r0 + 1, bloco_porta(madeira, fora, True, hinge))
                for y in range(r0 + 2, rt + 1):
                    poe(uu, y, B(trim) if (y == r0 + 2 and ph <= 3) or y == rt and ph > 3 else (vd if ph > 3 else B(trim)))
                res["portas"].append(uu)
            for uu in (u - 1, u + nd):
                trim_col(uu)
            if degrau:
                degrau_entrada(l, face, ref, u + (nd - 1) // 2, y_piso, trim, larg=nd + 2 if nd == 2 else 3)
            if principal and not res.get("principal"):
                x, yy, z = P(u, r0)
                l.pontos["entrada"] = (x, r0, z)
                res["principal"] = (x, z)
        elif t == "A":
            for uu in range(u, u + w):
                for y in range(r0, rt + 1):
                    poe(uu, y, "air")
        u += w
    return res


# ------------------------------------------------------------------------------------------------ toldos, marquises, beirais
def toldo(l, face, ref, u1, u2, y_topo, prof, cores=("red_wool", "white_wool"), queda=1, listra=1, apoios=True, luz=True, madeira="spruce",
          y_apoio=1):
    """Toldo listrado de lã: sobe encostado na parede em y_topo e cai `queda` blocos até a borda externa; listras correm no sentido da profundidade."""
    P, fora = mapa(face, ref)
    vx, vz = VEC[fora]
    ys = []
    for k in range(prof):
        y = y_topo - (k * (queda + 1)) // prof
        ys.append(y)
        for u in range(u1, u2 + 1):
            x, _, z = P(u, 0)
            c = cores[((u - u1) // listra) % len(cores)]
            l.ponto(x + vx * (k + 1), y, z + vz * (k + 1), c)
    # beiral frontal: borda de carpete na linha externa (cai na frente, sobre a lã)
    if apoios:
        for u in {u1, u2}:
            x, _, z = P(u, 0)
            xx, zz = x + vx * prof, z + vz * prof
            for y in range(y_apoio, ys[-1]):
                l.ponto(xx, y, zz, cerca_nome(madeira))
    if luz:
        for u in range(u1 + 1, u2, 4 if u2 - u1 > 6 else 3):
            x, _, z = P(u, 0)
            l.ponto(x + vx, y_topo - 1, z + vz, lanterna(True))
    return ys


def marquise(l, face, ref, u1, u2, y, prof, bloco="smooth_stone", borda="stone_brick_slab", luz=True):
    """Marquise de concreto: laje projetada com borda de lajes e lanternas por baixo."""
    P, fora = mapa(face, ref)
    vx, vz = VEC[fora]
    for k in range(1, prof + 1):
        for u in range(u1, u2 + 1):
            x, _, z = P(u, 0)
            if k < prof:
                l.ponto(x + vx * k, y, z + vz * k, bloco)
            else:
                l.ponto(x + vx * k, y, z + vz * k, laj(borda, True))
    if luz:
        for u in range(u1 + 1, u2, 4):
            x, _, z = P(u, 0)
            l.ponto(x + vx * (prof - 1), y - 1, z + vz * (prof - 1), lanterna(True))


def beiral_cornija(l, face, ref, u1, u2, y, trim, saliencia=1):
    """Cornija saliente: fiada de escada invertida logo abaixo do topo da parede (profundidade extra)."""
    P, fora = mapa(face, ref)
    vx, vz = VEC[fora]
    for u in range(u1, u2 + 1):
        x, _, z = P(u, 0)
        l.ponto(x + vx * saliencia, y, z + vz * saliencia, (B(esc_de(trim) + "_stairs"), {"weirdo_direction": OPOSTO[fora], "upside_down_bit": True}))


# ------------------------------------------------------------------------------------------------ pixel-art e letreiros
def pintar(l, face, ref, uc, y_topo, bmp, cores):
    """Pixel-art vertical numa fachada; `bmp` = lista de linhas (topo -> base); ' ' e '.' não pintam; `cores` = {letra: bloco}.
    Lida como se estivesse vista da rua (o esquerdo-direito já está corrigido por face)."""
    P, fora = mapa(face, ref)
    w = len(bmp[0])
    inverte = face in ("N", "L")
    for j, linha in enumerate(bmp):
        for i, ch in enumerate(linha):
            if ch in " .":
                continue
            u = (uc + (w - 1) // 2 - i) if inverte else (uc - w // 2 + i)
            x, y, z = P(u, y_topo - j)
            l.ponto(x, y, z, cores[ch])


def placa_fundo(l, face, ref, u1, u2, y1, y2, fundo, moldura=None, cantos=None):
    """Retângulo vertical liso (fundo) com moldura de 1 bloco e cantos opcionais (os 'fechos' da placa)."""
    P, fora = mapa(face, ref)
    for u in range(u1, u2 + 1):
        for y in range(y1, y2 + 1):
            x, yy, z = P(u, y)
            borda = moldura and (u in (u1, u2) or y in (y1, y2))
            l.ponto(x, yy, z, moldura if borda else fundo)
    if cantos:
        for (u, y) in ((u1, y1), (u1, y2), (u2, y1), (u2, y2)):
            x, yy, z = P(u, y)
            l.ponto(x, yy, z, cantos)


def letreiro(l, face, ref, u1, u2, y1, y2, fundo, moldura=None, cantos=None, icone=None, cores=None, lanternas=True, uc=None, salto=0):
    """Letreiro retangular com moldura, 'fechos' nos cantos, ícone em pixel-art centralizado e lanternas apontadas."""
    P, fora = mapa(face, ref)
    vx, vz = VEC[fora]
    placa_fundo(l, face, ref, u1, u2, y1, y2, fundo, moldura, cantos)
    if icone:
        bmp = icone
        h = len(bmp)
        yt = y2 - ((y2 - y1 + 1 - h) // 2) if not moldura else y2 - 1 - ((y2 - y1 - 1 - h) // 2)
        pintar(l, face, ref, uc if uc is not None else (u1 + u2) // 2, yt, bmp, cores)
    if lanternas:
        for u in (u1 + 1, u2 - 1):
            x, _, z = P(u, 0)
            l.ponto(x + vx, y2 + 1, z + vz, "air")
    return True


def luzes_letreiro(l, face, ref, us, y, trim="smooth_stone"):
    """Lanterna sobre um braço de laje, apontando para o letreiro: laje saliente em y com lanterna em cima."""
    P, fora = mapa(face, ref)
    vx, vz = VEC[fora]
    for u in us:
        x, _, z = P(u, 0)
        l.ponto(x + vx, y, z + vz, laj(trim, False))
        l.ponto(x + vx, y + 1, z + vz, lanterna(False))


def placa_balanco(l, face, ref, u, y, comprimento=2, cor="spruce", fundo="white_wool", moldura="dark_oak_planks", alt=2):
    """Placa de bandeira: braço de cerca saindo da parede e prancha pendurada (perpendicular à fachada)."""
    P, fora = mapa(face, ref)
    vx, vz = VEC[fora]
    x, _, z = P(u, 0)
    for k in range(1, comprimento + 1):
        l.ponto(x + vx * k, y + alt, z + vz * k, cerca_nome(cor))
    for k in range(1, comprimento + 1):
        for h in range(alt):
            l.ponto(x + vx * k, y + h, z + vz * k, fundo if (k < comprimento or True) else moldura)
    l.ponto(x + vx * comprimento, y + alt, z + vz * comprimento, cerca_nome(cor))


ICONES = {}


def _ic(nome, bmp, cores):
    ICONES[nome] = (bmp, cores)


_ic("cruz", ["..GG..", "..GG..", "GGGGGG", "GGGGGG", "..GG..", "..GG.."], {"G": "lime_concrete"})
_ic("pao", [".OOOOOO.", "OYOYOYOO", "OOOOOOOO", ".OOOOOO."], {"O": "orange_terracotta", "Y": "yellow_terracotta"})
_ic("xicara", ["W.W.W...", "BBBBBB..", "BBBBBBBB", "BBBBBB.B", ".BBBB.BB", "WWWWWW.."], {"W": "white_concrete", "B": "brown_concrete"})
_ic("sorvete", [".PP.", "PPPP", "WWWW", ".OO.", ".OO.", "..O."], {"P": "pink_wool", "W": "white_wool", "O": "orange_terracotta"})
_ic("tesoura", ["R..R", ".RR.", "..R.", ".RR.", "R..R", "R..R"], {"R": "red_concrete"})
_ic("chave", ["..SSS.", ".S..S.", ".S.SS.", "..SS..", "..S...", ".S....", "S....."], {"S": "light_gray_concrete"})
_ic("camisa", ["BB.BB.BB", "BBBBBBBB", ".BBBBBB.", ".BBBBBB.", ".BBBBBB."], {"B": "light_blue_wool"})
_ic("flor", [".R.", "RYR", ".R.", ".G.", "GG.", ".G."], {"R": "pink_wool", "Y": "yellow_wool", "G": "lime_wool"})
_ic("carrinho", ["R.....", ".RRRRR", "..RRRR", "..RRRR", "...RR.", "..K..K"], {"R": "red_concrete", "K": "black_concrete"})
_ic("dados", ["RRR.YY", "RWR.YY", "RRR...", "..BBB.", "..BWB.", "..BBB."], {"R": "red_wool", "W": "white_wool", "Y": "yellow_wool", "B": "blue_wool"})
_ic("fita", ["KKKKKKKK", "KWKKKKWK", "KKKKKKKK", "KKGGGGKK"], {"K": "black_concrete", "W": "white_concrete", "G": "gray_concrete"})
_ic("bolhas", ["..WW..", ".WBBW.", "WBBBBW", "WBBBBW", ".WBBW.", "..WW.."], {"W": "white_concrete", "B": "light_blue_concrete"})
_ic("lapis", ["Y.....", "YY....", ".YYYYY", "..YYYY", "...PPP"], {"Y": "yellow_concrete", "P": "pink_wool"})
_ic("livro", ["BBBBBB", "BWWWWB", "BWWWWB", "BWWWWB", "BBBBBB"], {"B": "brown_terracotta", "W": "white_wool"})
_ic("osso", ["WW..WW", "WWWWWW", "WW..WW"], {"W": "white_concrete"})
_ic("coracao", [".RR.RR.", "RRRRRRR", "RRRRRRR", ".RRRRR.", "..RRR..", "...R..."], {"R": "red_concrete"})
_ic("pizza", ["YYYYYYY", ".YRYRY.", "..YYY..", "...R..."], {"Y": "yellow_terracotta", "R": "red_concrete"})
_ic("garfo", ["S.S.S", "SSSSS", ".SSS.", "..S..", "..S..", "..S.."], {"S": "light_gray_concrete"})
_ic("hamburguer", [".OOOOO.", "GGGGGGG", "RRRRRRR", "BBBBBBB", ".OOOOO."], {"O": "orange_terracotta", "G": "lime_wool", "R": "red_wool", "B": "brown_wool"})
_ic("gota", ["..B..", ".BBB.", "BBBBB", "BBBBB", ".BBB."], {"B": "light_blue_concrete"})
_ic("martelo", ["SSSS..", "SSSSS.", "SSSS.W", "..W.W.", "...W..", "..W..."], {"S": "light_gray_concrete", "W": "brown_terracotta"})
_ic("mais", ["..R..", "..R..", "RRRRR", "..R..", "..R.."], {"R": "red_concrete"})
_ic("pneu", [".KKKK.", "KKGGKK", "KGGGGK", "KGGGGK", "KKGGKK", ".KKKK."], {"K": "black_concrete", "G": "light_gray_concrete"})
_ic("jornal", ["WWWWWWW", "WKKWKKW", "WKKWWWW", "WWWWKKW", "WKKWKKW"], {"W": "white_concrete", "K": "gray_concrete"})
_ic("urso", ["BB.BB", "BBBBB", "BKBKB", "BBTBB", ".BBB."], {"B": "brown_wool", "K": "black_wool", "T": "orange_wool"})
_ic("relogio", [".WWW.", "WKWWW", "WKKKW", "WWWWW", ".WWW."], {"W": "white_concrete", "K": "black_concrete"})
_ic("chave_porta", [".YYY..", "Y..Y..", "Y..YYYY", ".YYY.Y.", "....YYY"], {"Y": "yellow_concrete"})


def icone(nome):
    return ICONES[nome]


# ------------------------------------------------------------------------------------------------ coberturas
def platibanda(l, P, altura=1, bloco=None, tampa=None, frente_h=None, ceu=0):
    """Parapeito sobre o anel do prédio (rótulo: telhado plano). `frente_h` = altura extra só na fileira norte (fachada falsa de letreiro)."""
    pa = P.pa
    bloco = bloco if bloco is not None else B(pa["trim"])
    for (x, z) in P.anel:
        h = altura
        if frente_h and z == P.z0:
            h = frente_h
        for k in range(1, h + 1):
            l.ponto(x, P.topo + k, z, bloco)
        if tampa and h == altura:
            l.ponto(x, P.topo + h + 1, z, laj(tampa))
    return P.topo + altura


def telhado_chato(l, P, ys=None):
    """Cobertura plana: impermeabilização cinza escura sobre o forro (varia o chão do terraço)."""
    y = P.topo + 1
    for (x, z) in P.cel:
        if (x, z) not in P.anel:
            l.ponto(x, y, z, pal([("gray_concrete", 3), ("light_gray_concrete", 1), ("polished_andesite", 1)], 41 + x))


def caixa_dagua(l, cx, cz, y0, altura=3, raio=1.6, cor="white_concrete", pe="light_gray_concrete"):
    """Caixa d'água cilíndrica sobre quatro pés, com tampa."""
    for (dx, dz) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        l.ponto(cx + dx, y0, cz + dz, M + pe)
    for x in range(cx - 2, cx + 3):
        for z in range(cz - 2, cz + 3):
            if abs(x - cx) <= 1 and abs(z - cz) <= 1 or True:
                pass
    # base
    l.cilindro(cx, y0 + 1, cz, raio, 1, M + "light_gray_concrete")
    l.cilindro(cx, y0 + 2, cz, raio, altura, M + cor)
    l.cilindro(cx, y0 + 2 + altura, cz, raio - 0.7, 1, M + "light_blue_concrete")


def antena_tv(l, x, y, z, altura=5):
    """Antena de TV de varetas de ferro: mastro com 3 garfos cruzados."""
    for k in range(altura):
        l.ponto(x, y + k, z, M + "iron_bars")
    for h, (a, b) in zip((altura - 1, altura - 3, altura - 5), ((1, 1), (1, 1), (1, 1))):
        if h < 1:
            continue
        for d in (-1, 1):
            l.ponto(x + d, y + h, z, M + "iron_bars")


def tampa_telhado_placa(l, x, y, z):
    l.ponto(x, y, z, M + "iron_bars")


# ------------------------------------------------------------------------------------------------ mobília de loja
FACE_BARRIL = {S: 3, N: 2, L: 5, O: 4}


def barril(l, x, y, z, frente=1):
    """Barril (frente = face: 1=cima). Use frente=N/S/L/O (direção da abertura) com FACE_BARRIL; ou inteiro direto."""
    f = FACE_BARRIL.get(frente, frente) if frente in FACE_BARRIL else frente
    l.ponto(x, y, z, (M + "barrel", {"facing_direction": f, "open_bit": False}))


def vela(l, x, y, z, cor="white", n=3):
    l.ponto(x, y, z, (M + cor + "_candle", {"candles": n - 1, "lit": False}))


def luz_teto(l, x, z, y_forro, alma=False):
    """Lanterna pendurada sob o forro em y_forro (a lanterna fica em y_forro-1)."""
    l.ponto(x, y_forro - 1, z, lanterna(True, alma))


def mesa(l, x, z, y, madeira="spruce", cadeiras="NSLO", almofada=None, tampo=True):
    """Mesa de 1 bloco (cerca + laje) com cadeiras de escada nos lados pedidos (as costas ficam longe da mesa)."""
    l.ponto(x, y, z, cerca_nome(madeira))
    if tampo:
        l.ponto(x, y + 1, z, laj(madeira))
    dd = {"N": (N, 0, -1), "S": (S, 0, 1), "L": (L, 1, 0), "O": (O, -1, 0)}
    for c in cadeiras:
        d, dx, dz = dd[c]
        if l.vazio(x + dx, y, z + dz):
            l.ponto(x + dx, y, z + dz, esc(madeira, d))
            if almofada:
                pass


def banqueta(l, x, y, z, madeira="spruce", cor="red"):
    l.ponto(x, y, z, cerca_nome(madeira))
    l.ponto(x, y + 1, z, M + cor + "_carpet")


def guarda_sol(l, x, z, y, cor1="red_wool", cor2="white_wool", altura=3, cadeiras="NSLO", madeira="spruce"):
    """Mesa de calçada com cadeiras e guarda-sol de lã listrado 3x3."""
    l.ponto(x, y, z, cerca_nome(madeira))
    l.ponto(x, y + 1, z, laj(madeira))
    for k in range(2, altura + 1):
        l.ponto(x, y + k, z, cerca_nome(madeira))
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            if abs(dx) + abs(dz) == 2:
                continue
            l.ponto(x + dx, y + altura + 1, z + dz, cor1 if (dx + dz) % 2 == 0 else cor2)
    l.ponto(x, y + altura + 2, z, laj("spruce"))
    dd = {"N": (N, 0, -2), "S": (S, 0, 2), "L": (L, 2, 0), "O": (O, -2, 0)}
    for c in cadeiras:
        d, dx, dz = dd[c]
        l.ponto(x + dx // 2, y, z + dz // 2, esc(madeira, d))


def balcao(l, x1, z1, x2, z2, y, base, topo=None, alt=1):
    """Balcão reto (x1,z1)-(x2,z2): `base` (bloco/paleta) e, se `topo`, uma laje no tampo (balcão 1,5 de altura)."""
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            for h in range(alt):
                l.ponto(x, y + h, z, base)
            if topo:
                l.ponto(x, y + alt, z, laj(topo))


def caixa_registradora(l, x, y, z):
    l.ponto(x, y, z, M + "daylight_detector")


def prateleira(l, x1, z1, x2, z2, y, alt=2, bloco="bookshelf"):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            for h in range(alt):
                l.ponto(x, y + h, z, M + bloco)


def gondola(l, x1, z1, x2, z2, y, base="spruce_planks", produtos=None, semente=5):
    """Gôndola: base de madeira e produtos coloridos (velas de várias cores) em cima; 1 bloco de largura."""
    cores = produtos or ("red", "yellow", "white", "orange", "lime", "light_blue", "pink")
    i = 0
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            l.ponto(x, y, z, M + base)
            vela(l, x, y + 1, z, cores[(i * 3 + semente) % len(cores)], 1 + (i % 3))
            i += 1


def lambri(l, x1, z1, x2, z2, y1, y2, bloco):
    """Revestimento de parede interna: colunas (x1..x2, z1..z2) preenchidas de y1 a y2 (use sobre a linha interna da parede)."""
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            for y in range(y1, y2 + 1):
                l.ponto(x, y, z, bloco)


def tapete_retang(l, x1, z1, x2, z2, y, cor, cor2=None):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            borda = x in (x1, x2) or z in (z1, z2)
            if l.vazio(x, y, z):
                l.ponto(x, y, z, M + (cor2 if (borda and cor2) else cor) + "_carpet")


def mostruario(l, x, y, z, cor_blocos, h=1):
    for i, c in enumerate(cor_blocos):
        l.ponto(x, y + i, z, c)


def manequim(l, x, y, z, cor="red", base="smooth_stone_slab"):
    """Manequim de loja: base de laje, perna de grade, tronco de lã e cabeça branca (3 de altura)."""
    l.ponto(x, y, z, M + base) if base else None
    l.ponto(x, y + 1, z, M + "iron_bars")
    l.ponto(x, y + 2, z, M + cor + "_wool")
    l.ponto(x, y + 3, z, M + "white_concrete")


def caixote(l, x, y, z, fruta="red_wool", madeira="oak_planks"):
    l.ponto(x, y, z, M + madeira)
    l.ponto(x, y + 1, z, M + fruta)


def cartaz_vitrine(l, face, ref, u, y, cor="yellow_wool"):
    """Cartaz de promoção na vitrine: um bloco de lã colorido trocado por vidro (pequeno detalhe que cria vida na fachada)."""
    P, fora = mapa(face, ref)
    x, yy, z = P(u, y)
    l.ponto(x, yy, z, M + cor)


def sala_luz(l, P, nome, x1, z1, x2, z2, k=0, passo=4, alma=False):
    """Registra a sala e põe lanternas pendentes de passo em passo sob o forro do nível k."""
    P.sala(l, nome, x1, z1, x2, z2, k)
    yf = P.ys[k] + P.phs[k] + 1
    for x in range(x1 + 1, x2 + 1, passo):
        for z in range(z1 + 1, z2 + 1, passo):
            if l.vazio(x, yf - 1, z) and (x, yf, z) in l.blocos:
                luz_teto(l, x, z, yf, alma)


def escada_interna(l, P, x, z_ini, k=0, madeira="spruce"):
    """Lance reto de 4 degraus subindo para o sul, do nível k para k+1 (abre o forro). Devolve as células ocupadas."""
    y_piso = P.ys[k]
    cels = C.escada_lance(l, x, z_ini, y_piso, S, madeira, S)
    return cels


def guarda_corpo_vao(l, P, x, z_ini, k_acima, madeira="spruce"):
    """Cerca nos lados do vão da escada no andar de cima."""
    yb = P.ys[k_acima] + 1
    for dz in range(1, 3):
        for dx in (-1, 1):
            if l.vazio(x + dx, yb, z_ini + dz):
                l.ponto(x + dx, yb, z_ini + dz, cerca_nome(madeira))


# ------------------------------------------------------------------------------------------------ letras em pixel (3x5)
FONTE = {
    "A": [".#.", "#.#", "###", "#.#", "#.#"], "B": ["##.", "#.#", "##.", "#.#", "##."], "C": [".##", "#..", "#..", "#..", ".##"],
    "D": ["##.", "#.#", "#.#", "#.#", "##."], "E": ["###", "#..", "##.", "#..", "###"], "F": ["###", "#..", "##.", "#..", "#.."],
    "G": [".##", "#..", "#.#", "#.#", ".##"], "H": ["#.#", "#.#", "###", "#.#", "#.#"], "I": ["###", ".#.", ".#.", ".#.", "###"],
    "J": ["..#", "..#", "..#", "#.#", ".#."], "K": ["#.#", "#.#", "##.", "#.#", "#.#"], "L": ["#..", "#..", "#..", "#..", "###"],
    "M": ["#...#", "##.##", "#.#.#", "#...#", "#...#"], "N": ["#..#", "##.#", "#.##", "#..#", "#..#"], "O": ["###", "#.#", "#.#", "#.#", "###"],
    "P": ["###", "#.#", "###", "#..", "#.."], "Q": ["###", "#.#", "#.#", "###", "..#"], "R": ["##.", "#.#", "##.", "#.#", "#.#"],
    "S": [".##", "#..", ".#.", "..#", "##."], "T": ["###", ".#.", ".#.", ".#.", ".#."], "U": ["#.#", "#.#", "#.#", "#.#", "###"],
    "V": ["#.#", "#.#", "#.#", "#.#", ".#."], "W": ["#...#", "#...#", "#.#.#", "##.##", "#...#"], "X": ["#.#", "#.#", ".#.", "#.#", "#.#"],
    "Y": ["#.#", "#.#", ".#.", ".#.", ".#."], "Z": ["###", "..#", ".#.", "#..", "###"],
    "0": ["###", "#.#", "#.#", "#.#", "###"], "1": [".#.", "##.", ".#.", ".#.", "###"], "2": ["###", "..#", "###", "#..", "###"],
    "3": ["###", "..#", "###", "..#", "###"], "4": ["#.#", "#.#", "###", "..#", "..#"], "5": ["###", "#..", "###", "..#", "###"],
    "6": ["###", "#..", "###", "#.#", "###"], "7": ["###", "..#", "..#", "..#", "..#"], "8": ["###", "#.#", "###", "#.#", "###"],
    "9": ["###", "#.#", "###", "..#", "###"], "-": ["...", "...", "###", "...", "..."], ".": [".", ".", ".", ".", "#"], "&": [".#.#", "#.#.", ".##.", "#.#.", ".#.#"],
    " ": ["..", "..", "..", "..", ".."],
}


def largura_texto(txt, esp=1):
    return sum(len(FONTE[c][0]) for c in txt) + esp * (len(txt) - 1)


def bmp_texto(txt, esp=1):
    """Converte o texto (maiúsculas, sem acento) em bitmap de 5 linhas; '#' = traço."""
    linhas = ["" for _ in range(5)]
    for i, c in enumerate(txt.upper()):
        g = FONTE[c]
        for r in range(5):
            linhas[r] += g[r] + ("." * esp if i < len(txt) - 1 else "")
    return linhas


def texto(l, face, ref, uc, y_topo, txt, bloco, esp=1):
    """Escreve `txt` em letras de bloco (3x5) centralizado em uc, linha de cima em y_topo."""
    bmp = bmp_texto(txt, esp)
    pintar(l, face, ref, uc, y_topo, [r.replace("#", "X") for r in bmp], {"X": bloco})
    return len(bmp[0])


def faixa_texto(l, face, ref, uc, y_base, txt, fundo, letra, moldura=None, cantos=None, esp=1, folga=2, alt=7):
    """Placa retangular com o nome da loja em letras de bloco. Devolve (u1,u2,y1,y2). `y_base` = fileira de baixo da placa."""
    w = largura_texto(txt, esp) + 2 * folga + (2 if moldura else 0)
    u1 = uc - w // 2
    u2 = u1 + w - 1
    y1, y2 = y_base, y_base + alt - 1
    placa_fundo(l, face, ref, u1, u2, y1, y2, fundo, moldura, cantos)
    texto(l, face, ref, uc, y2 - 1, txt, letra, esp)
    return u1, u2, y1, y2
