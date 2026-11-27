"""Núcleo do gerador SONHE: `Lote` (uma estrutura em coordenadas locais) e as primitivas arquitetônicas básicas.

CONVENÇÃO OFICIAL (vale para as 300 estruturas):
  * x cresce para LESTE, z cresce para SUL, y para cima. Origem (0,0,0) = canto NOROESTE, camada de terreno.
  * FRENTE = NORTE (menor z). A placa de identificação fica sempre na borda norte (z = 0), virada para o norte.
  * y = 0 é a camada de TERRENO (superfície do lote); a construção começa em y = 1.
  * Nenhuma estrutura é girada: carregar sempre com 0_degrees.
"""
from __future__ import annotations

import math
import pathlib
import random
import sys

FERR = pathlib.Path(__file__).resolve().parent.parent
if str(FERR) not in sys.path:
    sys.path.insert(0, str(FERR))

from construcao.cena import Cena, Paleta  # noqa: E402
from construcao.exportar import Byte, Int  # noqa: E402

M = "minecraft:"
L, O, S, N = 0, 1, 2, 3                     # leste, oeste, sul, norte (weirdo_direction das escadas: lado para onde a escada SOBE)
CARD = {L: "east", O: "west", S: "south", N: "north"}
VEC = {L: (1, 0), O: (-1, 0), S: (0, 1), N: (0, -1)}
OPOSTO = {L: O, O: L, S: N, N: S}
DIRS = (N, L, S, O)


def B(n):
    """Aceita 'oak_planks' ou 'minecraft:oak_planks' ou tupla (nome, estados)."""
    if isinstance(n, tuple):
        return (B(n[0]), n[1])
    if isinstance(n, Paleta):
        return n
    return n if ":" in n else M + n


def pal(itens, semente=1):
    """Paleta ponderada: [(nome, peso), ...] ou lista de nomes (peso 1)."""
    its = []
    for i in itens:
        if isinstance(i, str) or (isinstance(i, tuple) and isinstance(i[1], dict)):
            its.append((i, 1))          # bloco puro (nome ou nome+estados): peso 1
        else:
            its.append(i)               # (bloco, peso)
    return Paleta([(B(n), p) for n, p in its], semente)


def esc(nome, d, inv=False):
    n = B(nome if isinstance(nome, str) and nome.endswith("_stairs") else nome + "_stairs")
    return (n, {"weirdo_direction": d, "upside_down_bit": bool(inv)})


def laj(nome, topo=False):
    n = B(nome if nome.endswith("_slab") else nome + "_slab")
    return (n, {"minecraft:vertical_half": "top" if topo else "bottom"})


def tronco(nome, eixo="y"):
    return (B(nome), {"pillar_axis": eixo})


def folha(nome="oak_leaves"):
    return (B(nome), {"persistent_bit": True, "update_bit": False})


def lanterna(pendurada=True, alma=False):
    return (M + ("soul_lantern" if alma else "lantern"), {"hanging": bool(pendurada)})


def tocha(lado="top"):
    return (M + "torch", {"torch_facing_direction": lado})


def luz(n=12):
    return M + "light_block_%d" % n


def vidraca(nome="glass_pane"):
    return B(nome)


NOME_PORTA = {"oak": "wooden_door"}
NOME_ALCAPAO = {"oak": "trapdoor"}
NOME_PORTAO = {"oak": "fence_gate"}


def bloco_porta(madeira, fora, superior, hinge=False, aberta=False):
    n = NOME_PORTA.get(madeira, madeira + "_door")
    return (M + n, {"door_hinge_bit": bool(hinge), "minecraft:cardinal_direction": CARD[fora], "open_bit": bool(aberta),
                    "upper_block_bit": bool(superior)})


def alcapao(madeira="oak", aberto=False, topo=False, d=0):
    n = NOME_ALCAPAO.get(madeira, madeira + "_trapdoor")
    return (M + n, {"direction": d, "open_bit": bool(aberto), "upside_down_bit": bool(topo)})


def portao(madeira, d, aberto=False):
    n = NOME_PORTAO.get(madeira, madeira + "_fence_gate")
    return (M + n, {"minecraft:cardinal_direction": CARD[d], "open_bit": bool(aberto), "in_wall_bit": False})


def cerca_nome(madeira):
    return M + madeira + "_fence"


def maq(nome, frente):
    """Forno, defumador, atril, baú...: a FRENTE olha para `frente`."""
    return (B(nome), {"minecraft:cardinal_direction": CARD[frente]})


FAMILIA_CONEXAO = ("fence", "glass_pane", "iron_bars", "stained_glass_pane", "_wall")


def _n(b):
    return "air" if b is None else (b if isinstance(b, str) else b[0]).replace("minecraft:", "")


def _e(b):
    return {} if b is None or isinstance(b, str) else b[1]


NAO_SOLIDOS = ("air", "grass", "fern", "tulip", "poppy", "cornflower", "bluet", "daisy", "dandelion", "allium", "lilac", "rose", "peony",
               "carpet", "lantern", "torch", "sign", "door", "trapdoor", "pane", "bars", "fence", "stairs", "slab", "ladder", "vine",
               "candle", "button", "plate", "rail", "bush", "flower", "petals", "litter", "wildflowers", "leaves", "sapling", "bed",
               "water", "light_block", "pot", "chain", "rod", "frame", "bell", "azalea", "berry", "snow_layer", "orchid", "lily",
               "wall", "banner", "cobweb", "web", "moss_carpet", "tripwire", "lever", "cake", "head", "skull", "eyeblossom")


def solido_cheio(n):
    return not any(k in n for k in NAO_SOLIDOS)


class Lote(Cena):
    """Uma estrutura: footprint W (x) por D (z), camada de terreno em y=0. Veja o cabeçalho do módulo para a convenção."""

    def __init__(self, ident, W, D, semente=1, terreno="grass_block"):
        super().__init__(ident, semente)
        self.id = ident
        self.semente = semente
        self.W, self.D = W, D
        self.ents = {}
        self.pontos = {}          # pontos nomeados (entrada, placa, ...) em coordenadas locais
        self.ocup = set()         # células ocupadas por mobília (para não sobrepor)
        self.salas = []           # [(nome, x1, z1, x2, z2, y)] ambientes internos (para conferir acessibilidade e luz)
        self.rnd = random.Random(semente)
        self.altura_extra = 0
        self.caixas = []          # volumes construídos (x1,z1,x2,z2): a vegetação não invade
        for x in range(W):
            for z in range(D):
                self.ponto(x, 0, z, terreno)

    # ----------------------------------------------------------------------- básicos
    def ponto(self, x, y, z, b):
        if isinstance(b, Paleta):
            b = b.sortear()
        b = B(b)
        nome = b if isinstance(b, str) else b[0]
        if nome == M + "air":
            self.blocos.pop((x, y, z), None)
        else:
            self.blocos[(x, y, z)] = b

    p = ponto

    def em_caixa(self, x, z, m=0):
        return any(a - m <= x <= c + m and b - m <= z <= d + m for (a, b, c, d) in self.caixas)

    def dentro(self, x, z):
        return 0 <= x < self.W and 0 <= z < self.D

    def n(self, x, y, z):
        return _n(self.blocos.get((x, y, z)))

    def vazio(self, x, y, z):
        return (x, y, z) not in self.blocos

    def cheio(self, x, y, z):
        return solido_cheio(self.n(x, y, z))

    def caixa(self, x1, y1, z1, x2, y2, z2, b):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            for y in range(min(y1, y2), max(y1, y2) + 1):
                for z in range(min(z1, z2), max(z1, z2) + 1):
                    self.ponto(x, y, z, b)

    def piso(self, x1, z1, x2, z2, y, b):
        self.caixa(x1, y, z1, x2, y, z2, b)

    def ar(self, x1, y1, z1, x2, y2, z2):
        self.caixa(x1, y1, z1, x2, y2, z2, "air")

    def parede(self, x1, z1, x2, z2, y1, y2, b):
        """Anel retangular de paredes (só o contorno)."""
        for x in range(x1, x2 + 1):
            for y in range(y1, y2 + 1):
                self.ponto(x, y, z1, b)
                self.ponto(x, y, z2, b)
        for z in range(z1, z2 + 1):
            for y in range(y1, y2 + 1):
                self.ponto(x1, y, z, b)
                self.ponto(x2, y, z, b)

    def entidade(self, x, y, z, dados):
        self.ents[(x, y, z)] = dados

    # ----------------------------------------------------------------------- identificação
    def placa(self, x, linhas, z=0, madeira="standing_sign"):
        """Placa de identificação: sempre na borda norte, virada para o norte, sobre o terreno."""
        assert len(linhas) <= 4
        texto = "\n".join(linhas)
        self.ponto(x, 1, z, (M + madeira, {"ground_sign_direction": 8}))
        frente = {"HideGlowOutline": Byte(0), "IgnoreLighting": Byte(0), "PersistFormatting": Byte(1),
                  "SignTextColor": Int(-16777216), "Text": texto, "TextOwner": ""}
        verso = {**frente, "Text": ""}
        self.entidade(x, 1, z, {"id": "Sign", "isMovable": Byte(1), "IsWaxed": Byte(0), "FrontText": frente, "BackText": verso})
        self.pontos["placa"] = (x, 1, z)
        self.texto_placa = linhas

    # ----------------------------------------------------------------------- conexões (cercas, vidraças, muros)
    def _conecta(self, nome, nb_pos, d):
        nn = _n(self.blocos.get(nb_pos))
        if nn == "air":
            return False
        firme = solido_cheio(nn) and "leaves" not in nn
        if "fence_gate" in nn:
            return "fence" in nome
        if "fence" in nome:
            return ("fence" in nn and ("nether" in nn) == ("nether" in nome)) or firme
        if "pane" in nome or "bars" in nome:
            return "pane" in nn or "bars" in nn or "_wall" in nn or firme
        if "_wall" in nome:
            return "_wall" in nn or "pane" in nn or "bars" in nn or firme
        return False

    def finalizar(self, terreno="grass_block"):
        """Completa estados de conexão e garante a camada de terreno. Chamar uma vez, no fim da construção."""
        for x in range(self.W):
            for z in range(self.D):
                if (x, 0, z) not in self.blocos:
                    self.ponto(x, 0, z, terreno)
        for pos, b in list(self.blocos.items()):
            nome = _n(b)
            if not (("fence" in nome and "gate" not in nome) or "glass_pane" in nome or "stained_glass_pane" in nome or "iron_bars" in nome
                    or nome.endswith("_wall")):
                continue
            x, y, z = pos
            est = dict(_e(b))
            if nome.endswith("_wall"):
                cons = {}
                for d in DIRS:
                    dx, dz = VEC[d]
                    cons[d] = self._conecta(nome, (x + dx, y, z + dz), d)
                    est["wall_connection_type_" + CARD[d]] = ("short" if cons[d] else "none")
                reto = (cons[N] and cons[S] and not cons[L] and not cons[O]) or (cons[L] and cons[O] and not cons[N] and not cons[S])
                est["wall_post_bit"] = bool(not reto or not any(cons.values()) or _n(self.blocos.get((x, y + 1, z))) not in ("air",))
            else:
                for d in DIRS:
                    dx, dz = VEC[d]
                    est["minecraft:connection_" + CARD[d]] = bool(self._conecta(nome, (x + dx, y, z + dz), d))
            self.blocos[pos] = (b if isinstance(b, str) else b[0], est) if not isinstance(b, str) else (b, est)
        # os booleanos de conexão: o exportador converte bool em byte; ints 0/1 também valem
        return self

    # ----------------------------------------------------------------------- medidas
    def altura(self):
        return max(y for (_, y, _) in self.blocos) + 1

    def caixa_limite(self):
        xs = [p[0] for p in self.blocos]
        ys = [p[1] for p in self.blocos]
        zs = [p[2] for p in self.blocos]
        return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))
