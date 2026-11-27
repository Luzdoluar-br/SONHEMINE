"""Vegetação: árvores (várias espécies), arbustos, canteiros, cercas vivas, gramado e flores. Tudo nasce sobre o terreno (y=0)."""
import math

from .nucleo import M, L, O, S, N, B, folha, tronco, pal, CARD

FLORES = ["poppy", "dandelion", "red_tulip", "orange_tulip", "white_tulip", "pink_tulip", "azure_bluet", "oxeye_daisy", "cornflower",
          "allium", "lily_of_the_valley"]
FLORES_PASTEL = ["white_tulip", "pink_tulip", "azure_bluet", "oxeye_daisy", "cornflower", "lily_of_the_valley", "dandelion"]


def _folhas(l, pontos, nome, rnd, solto=0.0):
    for (x, y, z) in pontos:
        if not l.dentro(x, z) or y < 1 or l.em_caixa(x, z):
            continue
        if (x, y, z) in l.blocos and not l.n(x, y, z).endswith("leaves") and l.n(x, y, z) != "air":
            continue
        if solto and rnd.random() < solto:
            continue
        l.ponto(x, y, z, folha(nome))


def _elipse(cx, cy, cz, rx, ry, rz, rnd, ruido=0.12):
    pts = []
    for x in range(int(cx - rx - 1), int(cx + rx + 2)):
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for z in range(int(cz - rz - 1), int(cz + rz + 2)):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2
                if d <= 1.0 + rnd.uniform(-ruido, ruido):
                    pts.append((x, y, z))
    return pts


def arvore(l, x, z, especie="carvalho", altura=None, raiz=True):
    """Planta uma árvore com o pé em (x, 1, z). Espécies: carvalho, bétula, pinheiro, cerejeira, ipê, mangueira, pálida, palmeira, jovem."""
    if not l.dentro(x, z) or l.em_caixa(x, z, 1):
        return False
    rnd = l.rnd
    if l.n(x, 0, z) in ("air",):
        return False
    esp = {
        "carvalho": ("oak_log", "oak_leaves", 6, 3.2),
        "betula": ("birch_log", "birch_leaves", 8, 2.4),
        "pinheiro": ("spruce_log", "spruce_leaves", 10, 3.0),
        "cerejeira": ("cherry_log", "cherry_leaves", 6, 3.6),
        "ipe": ("jungle_log", "yellow_poplar_leaves", 7, 3.2),
        "ipe_rosa": ("cherry_log", "cherry_leaves", 7, 3.4),
        "mangueira": ("jungle_log", "jungle_leaves", 7, 3.8),
        "palida": ("pale_oak_log", "pale_oak_leaves", 7, 3.4),
        "palmeira": ("jungle_log", "jungle_leaves", 8, 2.5),
        "jovem": ("oak_log", "oak_leaves", 3, 1.6),
        "outono": ("oak_log", "orange_poplar_leaves", 6, 3.2),
        "acacia": ("acacia_log", "acacia_leaves", 6, 3.4),
    }[especie]
    log, lf, h0, r = esp
    h = altura or h0
    if raiz and especie not in ("jovem", "palmeira", "pinheiro") and log in RAIZ:
        for d in (L, O, S, N):
            dx, dz = {L: (1, 0), O: (-1, 0), S: (0, 1), N: (0, -1)}[d]
            if l.dentro(x + dx, z + dz) and rnd.random() < 0.45 and l.n(x + dx, 1, z + dz) == "air":
                l.ponto(x + dx, 1, z + dz, (M + RAIZ[log], {"weirdo_direction": OPOSTO_D[d], "upside_down_bit": False}))
    for y in range(1, h + 1):
        l.ponto(x, y, z, tronco(log, "y"))
    if especie == "pinheiro":
        topo = h + 2
        for y in range(3, topo + 1):
            rr = max(0, (topo - y) * 0.42 + 0.6)
            rr = min(rr, 3.2)
            pts = [(xx, y, zz) for xx in range(int(x - 4), int(x + 5)) for zz in range(int(z - 4), int(z + 5))
                   if (xx - x) ** 2 + (zz - z) ** 2 <= rr * rr + 0.4]
            _folhas(l, pts, lf, rnd)
        l.ponto(x, topo + 1, z, folha(lf))
    elif especie == "palmeira":
        for d in (L, O, S, N):
            dx, dz = {L: (1, 0), O: (-1, 0), S: (0, 1), N: (0, -1)}[d]
            _folhas(l, [(x + dx, h + 1, z + dz), (x + dx * 2, h + 1, z + dz * 2), (x + dx * 3, h, z + dz * 3), (x + dx * 4, h - 1, z + dz * 4)], lf, rnd)
        for dx, dz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            _folhas(l, [(x + dx, h, z + dz), (x + dx * 2, h - 1, z + dz * 2)], lf, rnd)
        _folhas(l, [(x, h + 1, z), (x, h + 2, z)], lf, rnd)
    elif especie == "betula":
        _folhas(l, _elipse(x, h, z, r, 2.6, r, rnd), lf, rnd)
        _folhas(l, _elipse(x, h + 2, z, r - 0.8, 1.6, r - 0.8, rnd), lf, rnd)
    else:
        cy = h + 0.5
        _folhas(l, _elipse(x, cy, z, r, r * 0.78, r, rnd), lf, rnd, 0.04)
        if r >= 3.2:
            for _ in range(2):
                ox, oz = rnd.choice((-2, -1, 1, 2)), rnd.choice((-2, -1, 1, 2))
                _folhas(l, _elipse(x + ox, cy - 1, z + oz, r - 1.2, (r - 1.2) * 0.8, r - 1.2, rnd), lf, rnd, 0.06)
        # galhos
        for d, (dx, dz) in {L: (1, 0), O: (-1, 0), S: (0, 1), N: (0, -1)}.items():
            if rnd.random() < 0.5 and h >= 5:
                l.ponto(x + dx, h - 1, z + dz, tronco(log, "x" if dx else "z"))
    return True


OPOSTO_D = {L: O, O: L, S: N, N: S}
RAIZ = {"oak_log": "oak_stairs", "birch_log": "birch_stairs", "spruce_log": "spruce_stairs", "cherry_log": "cherry_stairs",
        "jungle_log": "jungle_stairs", "dark_oak_log": "dark_oak_stairs", "acacia_log": "acacia_stairs", "pale_oak_log": "pale_oak_stairs"}


def arbusto(l, x, z, nome="azalea_leaves", altura=1, raio=1, flores=None):
    if not l.dentro(x, z):
        return
    pts = []
    for dx in range(-raio, raio + 1):
        for dz in range(-raio, raio + 1):
            if dx * dx + dz * dz <= raio * raio + 0.5:
                for y in range(1, altura + 1):
                    pts.append((x + dx, y, z + dz))
    _folhas(l, pts, nome, l.rnd, 0.1)
    if flores:
        for (xx, yy, zz) in pts:
            if yy == altura and l.rnd.random() < 0.18 and l.n(xx, yy + 1, zz) == "air":
                l.ponto(xx, yy + 1, zz, B(l.rnd.choice(flores)))


def flor(l, x, z, nome=None, alta=False):
    if not l.dentro(x, z) or l.n(x, 0, z) not in ("grass_block", "dirt", "coarse_dirt", "podzol", "moss_block") or not l.vazio(x, 1, z):
        return
    n = nome or l.rnd.choice(FLORES_PASTEL)
    if alta:
        l.ponto(x, 1, z, (M + n, {"upper_block_bit": False}))
        l.ponto(x, 2, z, (M + n, {"upper_block_bit": True}))
    else:
        l.ponto(x, 1, z, M + n)


def grama_alta(l, x, z):
    if l.dentro(x, z) and l.n(x, 0, z) == "grass_block" and l.vazio(x, 1, z):
        l.ponto(x, 1, z, M + "short_grass")


def canteiro(l, x1, z1, x2, z2, flores=None, borda="stone_brick_slab", densidade=0.8, terra="coarse_dirt"):
    """Canteiro com borda baixa e flores variadas."""
    flores = flores or FLORES_PASTEL
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if not l.dentro(x, z):
                continue
            l.ponto(x, 0, z, terra if x not in (x1, x2) and z not in (z1, z2) else "grass_block")
    for x in range(x1 + 1, x2):
        for z in range(z1 + 1, z2):
            if l.dentro(x, z) and l.vazio(x, 1, z) and l.rnd.random() < densidade:
                l.ponto(x, 1, z, M + l.rnd.choice(flores))
    if borda:
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                if (x in (x1, x2) or z in (z1, z2)) and l.dentro(x, z) and l.vazio(x, 1, z):
                    l.ponto(x, 1, z, (B(borda), {"minecraft:vertical_half": "bottom"}) if borda.endswith("slab") else B(borda))


def gramado(l, x1, z1, x2, z2, densidade=0.12, flores=0.03):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if not l.dentro(x, z) or not l.vazio(x, 1, z) or l.n(x, 0, z) != "grass_block":
                continue
            r = l.rnd.random()
            if r < flores:
                flor(l, x, z)
            elif r < flores + densidade:
                grama_alta(l, x, z)


def cerca_viva(l, x1, z1, x2, z2, nome="oak_leaves", altura=2, lacunas=()):
    """Linha reta de sebe (folhas persistentes) com bloco de tronco a cada 5 colunas para parecer podada."""
    n = max(abs(x2 - x1), abs(z2 - z1))
    for i in range(n + 1):
        x = x1 + (x2 - x1) * i // max(1, n)
        z = z1 + (z2 - z1) * i // max(1, n)
        if (x, z) in lacunas or not l.dentro(x, z):
            continue
        for y in range(1, altura + 1):
            if l.vazio(x, y, z):
                l.ponto(x, y, z, folha(nome))


def vaso_planta(l, x, y, z, planta="azalea"):
    """Planta em vaso simples: barril com folhagem por cima (não depende de entidade)."""
    l.ponto(x, y, z, (M + "barrel", {"facing_direction": 1, "open_bit": False}))
    l.ponto(x, y + 1, z, folha("azalea_leaves"))
