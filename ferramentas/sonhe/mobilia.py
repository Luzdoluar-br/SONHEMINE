"""Mobiliário e ambientes internos. Peças se encostam às paredes de uma sala respeitando portas, escadas e o que já foi colocado.

Camas são SIMULADAS (travesseiro + colcha de lã), porque o bloco `bed` exige entidade de bloco e a orientação de `direction`
ainda não foi provada no jogo (ver DECISOES.md).
"""
from .nucleo import M, L, O, S, N, esc, laj, lanterna, maq, cerca_nome

PAREDES_SALA = ("N", "S", "L", "O")
FACE_BARRIL = {S: 3, N: 2, L: 5, O: 4}


class Sala:
    """Ambiente interno retangular: interior x1..x2, z1..z2 (livre), piso com o pé em y."""

    def __init__(self, nome, x1, z1, x2, z2, y, uso, reservados=()):
        self.nome, self.x1, self.z1, self.x2, self.z2, self.y, self.uso = nome, x1, z1, x2, z2, y, uso
        self.reservados = set(reservados)

    def celulas(self):
        return [(x, z) for x in range(self.x1, self.x2 + 1) for z in range(self.z1, self.z2 + 1)]

    def contem(self, x, z):
        return self.x1 <= x <= self.x2 and self.z1 <= z <= self.z2


def _mapa(sala, parede):
    """(n_ao_longo, T(a,b)->(x,z), dir_para_dentro, dir_para_a_parede). a corre ao longo da parede, b entra na sala."""
    if parede == "N":
        return sala.x2 - sala.x1 + 1, (lambda a, b: (sala.x1 + a, sala.z1 + b)), S, N
    if parede == "S":
        return sala.x2 - sala.x1 + 1, (lambda a, b: (sala.x1 + a, sala.z2 - b)), N, S
    if parede == "O":
        return sala.z2 - sala.z1 + 1, (lambda a, b: (sala.x1 + b, sala.z1 + a)), L, O
    return sala.z2 - sala.z1 + 1, (lambda a, b: (sala.x2 - b, sala.z1 + a)), O, L


def _folgas(l):
    if not hasattr(l, "folga"):
        l.folga = set()
    return l.folga


def _livre(l, sala, cels, y):
    folga = _folgas(l)
    extra = getattr(l, "reserva_extra", ())
    for c in cels:
        if not sala.contem(*c) or c in l.ocup or c in sala.reservados or c in folga or c in extra:
            return False
        if (c[0], y, c[1]) in l.blocos or (c[0], y + 1, c[1]) in l.blocos:
            return False
    return True


def encostar(l, sala, largura, prof, construir, folga=1, preferir_centro=False):
    """Encosta uma peça (largura x prof) numa parede da sala; deixa `folga` células livres à frente. Devolve True se coube."""
    rnd = l.rnd
    ordem = list(PAREDES_SALA)
    rnd.shuffle(ordem)
    for p in ordem:
        n, T, fdir, pdir = _mapa(sala, p)
        if n < largura:
            continue
        inicios = list(range(0, n - largura + 1))
        if preferir_centro:
            inicios.sort(key=lambda a: abs(a - (n - largura) / 2))
        else:
            rnd.shuffle(inicios)
        for a in inicios:
            cels = [T(a + i, j) for i in range(largura) for j in range(prof)]
            frente = [T(a + i, prof + k) for i in range(largura) for k in range(folga)]
            if not _livre(l, sala, cels, sala.y):
                continue
            if any(not sala.contem(*c) or c in sala.reservados for c in frente):
                continue
            construir(T, fdir, pdir, a)
            l.ocup.update(cels)
            _folgas(l).update(frente)
            return True
    return False


# --------------------------------------------------------------------------- peças
def sofa(l, sala, esc_nome="birch", largura=3):
    def fazer(T, fdir, pdir, a):
        for i in range(largura):
            x, z = T(a + i, 0)
            l.ponto(x, sala.y, z, esc(esc_nome, pdir))
    return encostar(l, sala, largura, 1, fazer, folga=2)


def tapete(l, sala, cor="white", cor2="light_blue", w=3, d=2):
    cx, cz = (sala.x1 + sala.x2) // 2, (sala.z1 + sala.z2) // 2
    xa, za = cx - w // 2, cz - d // 2
    for x in range(xa, xa + w):
        for z in range(za, za + d):
            if sala.contem(x, z) and (x, z) not in l.ocup and l.vazio(x, sala.y, z):
                borda = x in (xa, xa + w - 1) or z in (za, za + d - 1)
                l.ponto(x, sala.y, z, M + (cor2 if borda else cor) + "_carpet")
    return True


def mesa_centro(l, sala):
    cx, cz = (sala.x1 + sala.x2) // 2, (sala.z1 + sala.z2) // 2
    if not sala.contem(cx, cz) or (cx, cz) in l.ocup or not l.vazio(cx, sala.y, cz):
        return False
    l.ponto(cx, sala.y, cz, laj("spruce"))
    l.ocup.add((cx, cz))
    return True


def estante(l, sala, altura=2, largura=1):
    def fazer(T, fdir, pdir, a):
        for i in range(largura):
            x, z = T(a + i, 0)
            for h in range(altura):
                l.ponto(x, sala.y + h, z, M + "bookshelf")
    return encostar(l, sala, largura, 1, fazer, folga=1)


def mesa_jantar(l, sala, madeira="spruce", comp=2):
    """Mesa comp x 1 (cerca + placa de pressão) com cadeiras (escadas) dos dois lados."""
    def fazer(T, fdir, pdir, a):
        placa = M + ("wooden_pressure_plate" if madeira == "oak" else madeira + "_pressure_plate")
        for i in range(comp):
            x, z = T(a + i, 1)
            l.ponto(x, sala.y, z, cerca_nome(madeira))
            l.ponto(x, sala.y + 1, z, placa)
            x, z = T(a + i, 0)
            l.ponto(x, sala.y, z, esc(madeira, pdir))
            x, z = T(a + i, 2)
            l.ponto(x, sala.y, z, esc(madeira, fdir))
    return encostar(l, sala, comp, 3, fazer, folga=0)


def cozinha_balcao(l, sala, comp=4):
    pecas = ["smoker", "cauldron", "barrel", "furnace", "crafting_table", "barrel"]

    def fazer(T, fdir, pdir, a):
        for i in range(comp):
            x, z = T(a + i, 0)
            n = pecas[i % len(pecas)]
            if n in ("smoker", "furnace"):
                l.ponto(x, sala.y, z, maq(n, fdir))
            elif n == "barrel":
                l.ponto(x, sala.y, z, (M + "barrel", {"facing_direction": FACE_BARRIL[fdir], "open_bit": False}))
            elif n == "cauldron":
                l.ponto(x, sala.y, z, (M + "cauldron", {"cauldron_liquid": "water", "fill_level": 6}))
            else:
                l.ponto(x, sala.y, z, M + n)
    return encostar(l, sala, comp, 1, fazer, folga=1)


def geladeira(l, sala):
    def fazer(T, fdir, pdir, a):
        x, z = T(a, 0)
        l.ponto(x, sala.y, z, M + "iron_block")
        l.ponto(x, sala.y + 1, z, M + "iron_block")
    return encostar(l, sala, 1, 1, fazer, folga=1)


def cama(l, sala, cor="red", dupla=False, travesseiro="white"):
    """Cama simulada de 2 de comprimento (cabeceira na parede) por 1 ou 2 de largura."""
    w = 2 if dupla else 1

    def fazer(T, fdir, pdir, a):
        for i in range(w):
            x, z = T(a + i, 0)
            l.ponto(x, sala.y, z, M + travesseiro + "_wool")
            x, z = T(a + i, 1)
            l.ponto(x, sala.y, z, M + cor + "_wool")
    return encostar(l, sala, w, 2, fazer, folga=1)


def criado_mudo(l, sala):
    def fazer(T, fdir, pdir, a):
        x, z = T(a, 0)
        l.ponto(x, sala.y, z, (M + "barrel", {"facing_direction": FACE_BARRIL[fdir], "open_bit": False}))
        l.ponto(x, sala.y + 1, z, M + "candle")
    return encostar(l, sala, 1, 1, fazer, folga=0)


def guarda_roupa(l, sala, largura=2):
    def fazer(T, fdir, pdir, a):
        for i in range(largura):
            x, z = T(a + i, 0)
            for h in range(2):
                l.ponto(x, sala.y + h, z, (M + "barrel", {"facing_direction": FACE_BARRIL[fdir], "open_bit": False}))
    return encostar(l, sala, largura, 1, fazer, folga=1)


def escrivaninha(l, sala, madeira="spruce"):
    def fazer(T, fdir, pdir, a):
        for i in range(2):
            x, z = T(a + i, 0)
            l.ponto(x, sala.y, z, cerca_nome(madeira))
            l.ponto(x, sala.y + 1, z, laj(madeira))
        x, z = T(a, 1)
        l.ponto(x, sala.y, z, esc(madeira, pdir))
    return encostar(l, sala, 2, 2, fazer, folga=0)


def vaso_sanitario(l, sala):
    def fazer(T, fdir, pdir, a):
        x, z = T(a, 0)
        l.ponto(x, sala.y, z, esc("quartz", pdir))
    return encostar(l, sala, 1, 1, fazer, folga=1)


def pia(l, sala):
    def fazer(T, fdir, pdir, a):
        x, z = T(a, 0)
        l.ponto(x, sala.y, z, (M + "cauldron", {"cauldron_liquid": "water", "fill_level": 6}))
    return encostar(l, sala, 1, 1, fazer, folga=1)


def planta(l, sala):
    def fazer(T, fdir, pdir, a):
        x, z = T(a, 0)
        l.ponto(x, sala.y, z, (M + "barrel", {"facing_direction": 1, "open_bit": False}))
        l.ponto(x, sala.y + 1, z, (M + "azalea_leaves_flowered", {"persistent_bit": True, "update_bit": False}))
    return encostar(l, sala, 1, 1, fazer, folga=0)


def lareira(l, sala, pedra="stone_bricks"):
    """Lareira embutida na parede: moldura de pedra e fogueira acesa (3 de largura, 2 de fundo)."""
    def fazer(T, fdir, pdir, a):
        for i in (0, 2):
            x, z = T(a + i, 0)
            for h in range(3):
                l.ponto(x, sala.y + h, z, M + pedra)
        x, z = T(a + 1, 0)
        l.ponto(x, sala.y, z, (M + "campfire", {"extinguished": False, "minecraft:cardinal_direction": {S: "south", N: "north", L: "east", O: "west"}[fdir]}))
        l.ponto(x, sala.y + 2, z, M + pedra)
        for i in range(3):
            x, z = T(a + i, 1)
            l.ponto(x, sala.y, z, laj("stone_brick"))
    return encostar(l, sala, 3, 2, fazer, folga=1, preferir_centro=True)


def luminaria_teto(l, sala, qtd=1, alma=False):
    """Lanterna pendurada sob o forro (forro em y+3, lanterna em y+2). Células afastadas de portas e escadas."""
    extra = getattr(l, "reserva_extra", ())
    cels = [c for c in sala.celulas() if c not in sala.reservados and c not in extra and l.vazio(c[0], sala.y + 2, c[1]) and (c[0], sala.y + 3, c[1]) in l.blocos]
    cels.sort(key=lambda c: (c[0] - (sala.x1 + sala.x2) / 2) ** 2 + (c[1] - (sala.z1 + sala.z2) / 2) ** 2)
    usados = []
    for (x, z) in cels:
        if all(abs(x - a) + abs(z - b) >= 4 for a, b in usados):
            l.ponto(x, sala.y + 2, z, lanterna(True, alma))
            usados.append((x, z))
            if len(usados) >= qtd:
                break
    return len(usados)


# --------------------------------------------------------------------------- conjuntos por tipo de sala
def mobiliar(l, sala, estilo=None):
    estilo = estilo or {}
    madeira = estilo.get("madeira", "spruce")
    cor = estilo.get("cor", "red")
    u = sala.uso
    area = (sala.x2 - sala.x1 + 1) * (sala.z2 - sala.z1 + 1)
    if u == "sala":
        sofa(l, sala, estilo.get("sofa", "birch"))
        if l.rnd.random() < estilo.get("lareira", 0.5):
            lareira(l, sala)
        estante(l, sala)
        planta(l, sala)
        mesa_centro(l, sala)
        tapete(l, sala, "white", estilo.get("tapete", "light_blue"))
    elif u == "cozinha":
        cozinha_balcao(l, sala, 4 if max(sala.x2 - sala.x1, sala.z2 - sala.z1) >= 4 else 3)
        mesa_jantar(l, sala, madeira)
        geladeira(l, sala)
    elif u == "jantar":
        mesa_jantar(l, sala, madeira, comp=3)
        estante(l, sala, 2, 2)
        planta(l, sala)
    elif u == "quarto":
        cama(l, sala, cor, dupla=(sala.x2 - sala.x1 >= 3 and sala.z2 - sala.z1 >= 3))
        criado_mudo(l, sala)
        guarda_roupa(l, sala)
        if sala.x2 - sala.x1 >= 3 and sala.z2 - sala.z1 >= 3:
            tapete(l, sala, "white", estilo.get("tapete", "pink"), 3, 2)
    elif u == "banheiro":
        vaso_sanitario(l, sala)
        pia(l, sala)
    elif u == "escritorio":
        escrivaninha(l, sala, madeira)
        estante(l, sala, 2, 2)
        planta(l, sala)
    elif u == "hall":
        planta(l, sala)
    elif u == "estar":
        sofa(l, sala, estilo.get("sofa", "birch"), 2)
        mesa_centro(l, sala)
        estante(l, sala)
    luminaria_teto(l, sala, 1 + area // 28)
