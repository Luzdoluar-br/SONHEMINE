"""Apoio das ESTRUTURAS ESPECIAIS (SPEC_001 ... SPEC_030): envelhecimento suave, mato, hera, lençóis, cortinas de lã, portas, escadas,
fachadas e pequenos objetos que se repetem em várias peças. Nada aqui altera os arquivos compartilhados do kit.

Convenções do kit que valem aqui: piso do térreo em y=1 (pé em y=2), pé-direito de 3 (forro em y=5), frente = norte.
"""
import math

from . import casa as C
from . import paletas as PL
from . import telhados as TL
from .nucleo import (M, L, O, S, N, CARD, VEC, esc, laj, tronco, folha, lanterna, bloco_porta, cerca_nome, pal, B, portao, maq)
from .plantas import arvore, arbusto, canteiro, gramado, flor, grama_alta, FLORES_PASTEL

# ---------------------------------------------------------------------------------------------------------- tintas e listas
LENCOL = [("white_wool", 7), ("light_gray_wool", 1)]
CORTINA_CORES = ("pink", "light_blue", "white", "yellow", "lime")
SOLO_VIVO = ("grass_block", "moss_block", "dirt", "coarse_dirt", "podzol")


def pts(l, lista, b):
    """Põe o mesmo bloco em várias células (x, y, z)."""
    for (x, y, z) in lista:
        l.ponto(x, y, z, b)


def reta_x(l, x1, x2, y, z, b):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        l.ponto(x, y, z, b)


def reta_z(l, z1, z2, y, x, b):
    for z in range(min(z1, z2), max(z1, z2) + 1):
        l.ponto(x, y, z, b)


def coluna(l, x, y1, y2, z, b):
    for y in range(y1, y2 + 1):
        l.ponto(x, y, z, b)


def piso_xadrez(l, x1, z1, x2, z2, y, a, b):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            l.ponto(x, y, z, a if (x + z) % 2 == 0 else b)


# ---------------------------------------------------------------------------------------------------------- terreno
def calcada_norte(l, faixa=2, x1=0, x2=None):
    """Calçada de pedras claras ao longo da borda norte, com meio-fio liso em z=0."""
    x2 = l.W - 1 if x2 is None else x2
    for x in range(x1, x2 + 1):
        for z in range(faixa):
            l.ponto(x, 0, z, pal([("stone", 4), ("andesite", 2), ("polished_andesite", 2)], 11 + x))
        l.ponto(x, 0, 0, M + "smooth_stone")


def asfalto(l, x1, z1, x2, z2, faixa_central=True, eixo="x"):
    """Rua de concreto cinza (com tracejado central se pedido) em y=0."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            l.ponto(x, 0, z, pal([("gray_concrete", 7), ("light_gray_concrete", 1)], 5 + x * 3 + z))
    if faixa_central:
        if eixo == "x":
            zc = (z1 + z2) // 2
            for x in range(x1, x2 + 1):
                if (x // 3) % 2 == 0:
                    l.ponto(x, 0, zc, M + "white_concrete")
        else:
            xc = (x1 + x2) // 2
            for z in range(z1, z2 + 1):
                if (z // 3) % 2 == 0:
                    l.ponto(xc, 0, z, M + "white_concrete")


def mato(l, x1, z1, x2, z2, dens=0.55, alto=0.16, flores=0.05, musgo=0.07, evitar=None, flor_lista=None):
    """Mato entrando: capim, samambaia, tufos altos, flores pastel e manchas de musgo sobre o terreno livre."""
    rnd = l.rnd
    flor_lista = flor_lista or FLORES_PASTEL
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if not l.dentro(x, z) or (evitar and (x, z) in evitar):
                continue
            if l.n(x, 0, z) not in SOLO_VIVO or not l.vazio(x, 1, z):
                continue
            r = rnd.random()
            if r < musgo:
                l.ponto(x, 0, z, M + "moss_block")
            r = rnd.random()
            if r < flores:
                l.ponto(x, 1, z, M + rnd.choice(flor_lista))
            elif r < flores + dens:
                if rnd.random() < alto and l.vazio(x, 2, z):
                    nm = rnd.choice(("tall_grass", "tall_grass", "large_fern"))
                    l.ponto(x, 1, z, (M + nm, {"upper_block_bit": False}))
                    l.ponto(x, 2, z, (M + nm, {"upper_block_bit": True}))
                else:
                    l.ponto(x, 1, z, M + rnd.choice(("short_grass", "short_grass", "short_grass", "fern")))


def hera(l, x, y, z, face):
    """Trepadeira em (x,y,z) colada na parede que está no lado `face` (N/S/L/O)."""
    bit = {S: 1, O: 2, N: 4, L: 8}[face]
    l.ponto(x, y, z, (M + "vine", {"vine_direction_bits": bit}))


def hera_parede(l, x1, z1, x2, z2, y_topo, dens=0.2, lados=("N", "L", "O", "S"), y0=2, alt=(2, 6)):
    """Colunas de hera subindo pelas paredes do prédio (x1..x2, z1..z2 = caixa das paredes)."""
    rnd = l.rnd
    mapa = {"N": [(x, z1, 0, -1, S) for x in range(x1 + 1, x2)], "S": [(x, z2, 0, 1, N) for x in range(x1 + 1, x2)],
            "O": [(x1, z, -1, 0, L) for z in range(z1 + 1, z2)], "L": [(x2, z, 1, 0, O) for z in range(z1 + 1, z2)]}
    for lado in lados:
        for (wx, wz, dx, dz, face) in mapa[lado]:
            if rnd.random() > dens:
                continue
            h = rnd.randint(*alt)
            for y in range(y0, min(y0 + h, y_topo) + 1):
                if l.cheio(wx, y, wz) and l.vazio(wx + dx, y, wz + dz):
                    hera(l, wx + dx, y, wz + dz, face)


def poste_luz(l, x, z, h=5, madeira="spruce", braco=None):
    """Poste de rua: base de muro de pedra, haste de cerca e lanterna acesa no alto (braço de 1 bloco opcional: L/O/S/N)."""
    l.ponto(x, 1, z, M + "stone_brick_wall")
    for y in range(2, h):
        l.ponto(x, y, z, cerca_nome(madeira))
    if braco is None:
        l.ponto(x, h, z, lanterna(False))
    else:
        dx, dz = VEC[braco]
        l.ponto(x, h, z, cerca_nome(madeira))
        l.ponto(x + dx, h, z + dz, cerca_nome(madeira))
        l.ponto(x + dx, h - 1, z + dz, lanterna(True))


# ---------------------------------------------------------------------------------------------------------- portas e aberturas
def porta(l, x, y, z, fora, madeira="oak", aberta=False, hinge=False):
    """Porta de 2 blocos com o pé em (x,y,z); `fora` = lado para onde a porta 'olha' (N/S/L/O)."""
    l.ponto(x, y, z, bloco_porta(madeira, fora, False, hinge, aberta))
    l.ponto(x, y + 1, z, bloco_porta(madeira, fora, True, hinge, aberta))


def vao(l, x1, y1, z1, x2, y2, z2):
    l.ar(x1, y1, z1, x2, y2, z2)


def vidraca_em(l, x, y, z, nome="glass_pane"):
    l.ponto(x, y, z, M + nome)


def escada_sobe(l, x, z, y_piso, d, n, mat, largura=1, lado=None):
    """Lance reto de `n` degraus partindo do piso y_piso, subindo para a direção d (N/S/L/O). O primeiro degrau fica em y_piso+1.
    Devolve a lista das células (x, z) usadas. `lado` = eixo da largura (padrão: perpendicular a d)."""
    dx, dz = VEC[d]
    px, pz = (0, 1) if dx else (1, 0)
    cels = []
    for i in range(n):
        for w in range(largura):
            xx, zz = x + dx * i + px * w, z + dz * i + pz * w
            l.ponto(xx, y_piso + 1 + i, zz, esc(mat, d))
            cels.append((xx, zz))
    return cels


# ---------------------------------------------------------------------------------------------------------- envelhecimento suave
def janelas_da_casa(c):
    """Lista de (parede, y_base, a, w) das janelas registradas no corpo `c`."""
    out = []
    for parede, lst in c.janelas.items():
        for (yb, a, w) in lst:
            out.append((parede, yb, a, w))
    return out


def _cel_janela(c, parede, a, u, y):
    if parede == "N":
        return (a + u, y, c.z0)
    if parede == "S":
        return (a + u, y, c.z1)
    if parede == "O":
        return (c.x0, y, a + u)
    return (c.x1, y, a + u)


def _dentro_janela(c, parede, a, u, y):
    x, yy, z = _cel_janela(c, parede, a, u, y)
    if parede == "N":
        return (x, yy, z + 1)
    if parede == "S":
        return (x, yy, z - 1)
    if parede == "O":
        return (x + 1, yy, z)
    return (x - 1, yy, z)


def quebrar_janelas(l, c, prob=0.75, altura=2, manter=()):
    """Tira o vidro de uma parte das janelas (a moldura fica). `manter` = lista de índices de janela que ficam intactas."""
    rnd = l.rnd
    vazias = []
    for i, (parede, yb, a, w) in enumerate(janelas_da_casa(c)):
        if i in manter or rnd.random() > prob:
            continue
        for u in range(w):
            for h in range(altura):
                x, y, z = _cel_janela(c, parede, a, u, yb + h)
                if "pane" in l.n(x, y, z):
                    l.ponto(x, y, z, "air")
        vazias.append((parede, yb, a, w))
    return vazias


def cortinas(l, c, janelas, cores=CORTINA_CORES, altura=2, evitar=()):
    """Cortinas de lã nas laterais internas das janelas (2 de altura, coladas na parede). `evitar` = células (x, z) que ficam livres."""
    rnd = l.rnd
    for (parede, yb, a, w) in janelas:
        cor = rnd.choice(cores)
        us = [0, w - 1] if w >= 2 else [0]
        for u in us:
            for h in range(altura):
                x, y, z = _dentro_janela(c, parede, a, u, yb + h)
                if l.vazio(x, y, z) and (x, z) not in evitar:
                    l.ponto(x, y, z, M + cor + "_wool")


def lampada_na_janela(l, c, janelas, quantas=2):
    """Lanterna acesa no peitoril interno de algumas janelas: a luz de dentro que ficou ligada."""
    feitas = 0
    for (parede, yb, a, w) in janelas:
        x, y, z = _dentro_janela(c, parede, a, w // 2, yb)
        if l.vazio(x, y, z) and l.n(x, y - 1, z) not in ("air",):
            l.ponto(x, y, z, lanterna(False))
            feitas += 1
            if feitas >= quantas:
                break
    return feitas


def cobrir_moveis(l, c, protege=(), cor_cama=True):
    """Troca a mobília do interior (sofás, mesas, armários, camas) por lençóis de lã branca e tapete branco.
    `protege` = células (x, z) a ignorar (escada). Só mexe no interior do corpo (não nas paredes)."""
    n_cobertos = 0
    ys = range(2, 2 + 4 * c.andares)
    for x in range(c.x0 + 1, c.x1):
        for z in range(c.z0 + 1, c.z1):
            if (x, z) in protege:
                continue
            for y in ys:
                b = l.blocos.get((x, y, z))
                if b is None:
                    continue
                nm = l.n(x, y, z)
                if (nm.endswith("_stairs") and "stone" not in nm and "quartz" not in nm and "brick" not in nm):
                    l.ponto(x, y, z, pal(LENCOL, x * 7 + z * 3 + y))
                    n_cobertos += 1
                elif nm.endswith("_fence"):
                    l.ponto(x, y, z, pal(LENCOL, x * 5 + z))
                    n_cobertos += 1
                elif nm.endswith("pressure_plate"):
                    l.ponto(x, y, z, M + "white_carpet")
                elif nm == "barrel":
                    l.ponto(x, y, z, pal(LENCOL, x + z * 11 + y))
                    n_cobertos += 1
                elif nm.endswith("_slab") and "stone" not in nm and "brick" not in nm and not nm.startswith(("cut", "oxidized")):
                    l.ponto(x, y, z, M + "white_carpet")
                elif cor_cama and nm.endswith("_wool") and nm != "white_wool" and y == 2 + 4 * ((y - 2) // 4):
                    l.ponto(x, y, z, M + "white_wool")
                    n_cobertos += 1
    return n_cobertos


def abrir_porta_frente(l, c, madeira, entreaberta=True):
    """Deixa a porta de frente entreaberta (ela permanece um bloco de porta completo, com batentes)."""
    px, pz = c.portas["frente"]
    l.ponto(px, 2, pz, bloco_porta(madeira, N, False, False, entreaberta))
    l.ponto(px, 3, pz, bloco_porta(madeira, N, True, False, entreaberta))


def buracos_no_telhado(l, y_min, centros, raio=1):
    """Retira poucas telhas (escadas/lajes) acima de y_min ao redor de `centros` [(x, z)]: o céu aparece por uma fresta pequena."""
    for (cx, cz) in centros:
        for (x, y, z), b in list(l.blocos.items()):
            if y >= y_min and abs(x - cx) <= raio and abs(z - cz) <= raio and (l.n(x, y, z).endswith("_stairs") or l.n(x, y, z).endswith("_slab")):
                l.ponto(x, y, z, "air")


def cerca_velha(l, x1, x2, z, madeira, lacunas=(), y=1):
    """Cerca de frente com falhas (lacunas = x onde falta ripa)."""
    for x in range(x1, x2 + 1):
        if x in lacunas:
            continue
        l.ponto(x, y, z, cerca_nome(madeira))


# ---------------------------------------------------------------------------------------------------------- casa-miolo (sem jardim)
def casa_miolo(l, x0, z0, cw, cd, andares=1, parede="creme", telhado="tijolo", forma="x", porta_dx=0, escada="O", beiral=1, ponta=0,
               vidro="glass_pane", estilo_janela="barras", janela_w=2, estilo_mob=None, mobilia=True, empena=None, parapeito=1, tampa=None,
               chamine=None, reservar=(), janelas=True, porta_frente=True, y_janela=None, semente=None):
    """Casa completa (corpo, porta, janelas, interior mobiliado, telhado) sem jardim/cerca/calçada. Devolve (corpo, paleta, telhado)."""
    pa = PL.paleta_parede(parede, semente or l.semente)
    tl = PL.telhado(telhado)
    c = C.Corpo(x0, z0, cw, cd, andares)
    l.caixas.append((c.x0, c.z0, c.x1, c.z1))
    C.levantar(l, c, pa)
    px = x0 + cw // 2 + porta_dx
    if porta_frente:
        C.porta_frente(l, c, pa, px)
    if mobilia:
        salas = C.planejar_interior(l, c, pa, {"escada": escada, "reservar": tuple(reservar)}, estilo_mob or {})
    if janelas:
        for k in range(andares):
            yb = 1 + 4 * k + 2
            for p in ("N", "S", "L", "O"):
                C.janelas_parede(l, c, pa, p, yb, vidro, janela_w, 2, estilo_janela)
        import_reservar(l, c)
    if mobilia:
        estilo = {"madeira": pa["madeira"], "cor": "red", "tapete": "light_blue", "sofa": "birch"}
        estilo.update(estilo_mob or {})
        C.mobiliar_tudo(l, salas, estilo)
    cume = C.cobrir(l, c, pa, tl, forma, beiral=beiral, ponta=ponta, empena=empena, parapeito=parapeito, tampa=tampa)
    if chamine:
        if forma in ("x", "suave_x"):
            cx = c.x0 + 2 if chamine == "O" else c.x1 - 3
            C.chamine(l, cx, (c.z0 + c.z1) // 2, c.topo + 1, cume + 2, "brick_block")
        elif forma in ("z", "suave_z"):
            C.chamine(l, (c.x0 + c.x1) // 2, c.z1 - 3, c.topo + 1, cume + 2, "brick_block")
        else:
            C.chamine(l, c.x0 + 2 if chamine == "O" else c.x1 - 3, c.z0 + 2, c.topo + 1, cume + 1, "brick_block")
    return c, pa, tl


def import_reservar(l, c):
    """Reserva as células logo atrás das janelas (para a mobília não tapar o vidro), como faz `casas.reservar_janelas`."""
    ex = set()
    for parede, lst in c.janelas.items():
        for (yb, a, w) in lst:
            for u in range(w):
                if parede == "N":
                    ex.add((a + u, c.z0 + 1))
                elif parede == "S":
                    ex.add((a + u, c.z1 - 1))
                elif parede == "O":
                    ex.add((c.x0 + 1, a + u))
                else:
                    ex.add((c.x1 - 1, a + u))
    l.reserva_extra = getattr(l, "reserva_extra", set()) | ex


def zona_escada(c, lado="O"):
    """Células (x, z) da escada interna padrão do kit (para não cobrir de lençol)."""
    xe = c.x0 + 1 if lado == "O" else c.x1 - 1
    xs = (xe, xe + (1 if lado == "O" else -1))
    return {(x, z) for x in xs for z in range(c.z0 + 1, c.z0 + 7)}
