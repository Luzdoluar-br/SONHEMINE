"""Helpers próprios das residências HOUSE_024 … HOUSE_045 (residencias_b.py).

Nada aqui altera os arquivos compartilhados do kit: só compõe `Lote`, `casa`, `mobilia` e `plantas`.
Convenções: x leste, z sul, y cima; frente = norte; piso do térreo em y=1 (pé em y=2); andar k: piso em 1+4k, pé em 2+4k, forro em 5+4k.
"""
from . import casa as C
from . import mobilia as MB
from . import telhados as TL
from . import paletas as PL
from .nucleo import M, L, O, S, N, esc, laj, tronco, lanterna, bloco_porta, cerca_nome, pal, B, folha, portao, CARD, VEC, OPOSTO
from .plantas import arvore, arbusto, canteiro, gramado, cerca_viva, flor, FLORES_PASTEL

CAL = [("stone", 4), ("andesite", 2), ("polished_andesite", 2)]
LADO_VEC = {"N": (0, -1), "S": (0, 1), "L": (1, 0), "O": (-1, 0)}


# ------------------------------------------------------------------------------------------------ terreno
def calcada(l, lados="N", faixa=2, semente=11, meio_fio=True):
    """Calçada de pedra variada em volta do lote: `lados` ⊂ {N,S,L,O}. Meio-fio liso na borda externa."""
    p = pal(CAL, semente)
    for x in range(l.W):
        for z in range(l.D):
            n = (("N" in lados and z < faixa) or ("S" in lados and z >= l.D - faixa) or
                 ("L" in lados and x >= l.W - faixa) or ("O" in lados and x < faixa))
            if n:
                l.ponto(x, 0, z, p)
    if meio_fio:
        for x in range(l.W):
            for z in range(l.D):
                if ("N" in lados and z == 0) or ("S" in lados and z == l.D - 1) or ("L" in lados and x == l.W - 1) or ("O" in lados and x == 0):
                    l.ponto(x, 0, z, M + "smooth_stone")


def piso_chao(l, x1, z1, x2, z2, mat, y=0):
    l.piso(x1, z1, x2, z2, y, mat)


def trilha(l, pontos, mat=None, largura=1, y=0):
    """Caminho em y=0 passando por uma lista de pontos (x,z) em segmentos retos (x ou z constante); a largura cresce para leste/sul."""
    mat = mat or pal([("stone_bricks", 3), ("cobblestone", 1), ("polished_andesite", 2), ("andesite", 1)], 5)
    for (xa, za), (xb, zb) in zip(pontos, pontos[1:]):
        for x in range(min(xa, xb), max(xa, xb) + 1):
            for z in range(min(za, zb), max(za, zb) + 1):
                for w in range(largura):
                    xx, zz = (x, z + w) if za == zb else (x + w, z)
                    if l.dentro(xx, zz):
                        l.ponto(xx, y, zz, mat)


def muro(l, x1, z1, x2, z2, h=2, mat="stone_bricks", tampa="stone_brick", y=1):
    """Muro reto (x1==x2 ou z1==z2) de altura h, com tampa de laje opcional."""
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            if not l.dentro(x, z):
                continue
            for k in range(h):
                l.ponto(x, y + k, z, mat)
            if tampa:
                l.ponto(x, y + h, z, laj(tampa))


def cerca_linha(l, x1, z1, x2, z2, madeira="spruce", y=1, vaos=()):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            if l.dentro(x, z) and (x, z) not in vaos:
                l.ponto(x, y, z, cerca_nome(madeira))


def caixa_correio(l, x, z, madeira="spruce"):
    l.ponto(x, 1, z, cerca_nome(madeira))
    l.ponto(x, 2, z, (M + "barrel", {"facing_direction": 2, "open_bit": False}))


def quintal(l, arvores=(), arbustos=(), canteiros=(), grama=True, caixas=()):
    """Atalho: gramado + árvores [(x,z,especie)] + arbustos [(x,z,bloco)] + canteiros [(x1,z1,x2,z2)]."""
    for c in caixas:
        l.caixas.append(c)
    if grama:
        gramado(l, 0, 2, l.W - 1, l.D - 1)
    for (x, z, esp) in arvores:
        arvore(l, x, z, esp)
    for (x, z, nome) in arbustos:
        arbusto(l, x, z, nome)
    for (x1, z1, x2, z2) in canteiros:
        canteiro(l, x1, z1, x2, z2, densidade=0.9)


# ------------------------------------------------------------------------------------------------ volumes
def casca(l, x0, z0, x1, z1, y, parede, piso=None, alt=4, rodape=None, trim=None, canto=None, forro=None):
    """Volume oco: piso em y (retângulo todo), anel de paredes em y+1..y+alt, forro interno em y+alt.
    canto = bloco p/ colunas de canto (y+1..y+alt)."""
    if piso is not None:
        l.piso(x0, z0, x1, z1, y, piso)
    l.parede(x0, z0, x1, z1, y + 1, y + alt, parede)
    if rodape is not None:
        l.parede(x0, z0, x1, z1, y + 1, y + 1, rodape)
    if forro is not None:
        l.piso(x0 + 1, z0 + 1, x1 - 1, z1 - 1, y + alt, forro)
    if trim is not None:
        l.parede(x0, z0, x1, z1, y + alt, y + alt, trim)
    if canto is not None:
        for (x, z) in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
            for yy in range(y + 1, y + alt + 1):
                l.ponto(x, yy, z, canto)


def faixa(l, eixo, a1, a2, ref, y1, y2, bloco):
    """Preenche uma faixa de parede: eixo 'x' = células (a, y, ref); 'z' = (ref, y, a)."""
    for a in range(a1, a2 + 1):
        for y in range(y1, y2 + 1):
            if eixo == "x":
                l.ponto(a, y, ref, bloco)
            else:
                l.ponto(ref, y, a, bloco)


def vidro(l, eixo, a1, a2, ref, y1, y2, v="glass", mont=None, cada=0, ini=0):
    """Janela contínua com montantes de `mont` a cada `cada` células (a partir de a1+ini). Nada de bloco solto no vidro."""
    for a in range(a1, a2 + 1):
        for y in range(y1, y2 + 1):
            b = mont if (mont is not None and cada and (a - a1 - ini) % cada == 0) else v
            if eixo == "x":
                l.ponto(a, y, ref, b)
            else:
                l.ponto(ref, y, a, b)


def moldura(l, eixo, a1, a2, ref, y1, y2, mat):
    """Anel de moldura em torno de um vão a1..a2 × y1..y2 (por fora do vão)."""
    for a in range(a1 - 1, a2 + 2):
        for y in (y1 - 1, y2 + 1):
            l.ponto(*((a, y, ref) if eixo == "x" else (ref, y, a)), mat)
    for y in range(y1, y2 + 1):
        for a in (a1 - 1, a2 + 1):
            l.ponto(*((a, y, ref) if eixo == "x" else (ref, y, a)), mat)


def janela(l, eixo, a, ref, y, w=2, h=2, v="glass_pane", mold="birch_planks", peitoril=None):
    """Janela com moldura em anel; `peitoril` = bloco opcional sob o vão (alargado 1 de cada lado)."""
    vidro(l, eixo, a, a + w - 1, ref, y, y + h - 1, v)
    moldura(l, eixo, a, a + w - 1, ref, y, y + h - 1, B(mold))
    if peitoril is not None:
        for aa in range(a - 1, a + w + 1):
            l.ponto(*((aa, y - 1, ref) if eixo == "x" else (ref, y - 1, aa)), peitoril)


def veneziana(l, eixo, a, ref, y, h, lado, madeira="spruce"):
    """Folha de veneziana fechada ao lado de uma janela: coluna de `lado` (+1/-1) usando placas de madeira empilhadas (pranchas)."""
    for yy in range(y, y + h):
        l.ponto(*((a, yy, ref) if eixo == "x" else (ref, yy, a)), B(madeira + "_planks"))


def canto_vidro(l, cx, cz, dx, dz, n, y1, y2, v="glass"):
    """Janelão de canto: vidro no pilar de canto (cx,cz) e `n-1` células ao longo de cada parede (dx: sentido da parede norte/sul, dz: sentido da parede leste/oeste)."""
    for y in range(y1, y2 + 1):
        l.ponto(cx, y, cz, v)
        for i in range(1, n):
            l.ponto(cx + dx * i, y, cz, v)
            l.ponto(cx, y, cz + dz * i, v)


def porta(l, x, z, madeira, fora, y=2, hinge=False, aberta=False, entrada=False):
    """Porta de 2 blocos. `entrada=True` registra o ponto de entrada da casa (usado pelo validador de acesso)."""
    l.ponto(x, y, z, bloco_porta(madeira, fora, False, hinge, aberta))
    l.ponto(x, y + 1, z, bloco_porta(madeira, fora, True, hinge, aberta))
    if entrada:
        l.pontos["entrada"] = (x, y, z)


def luz_chao(l, x, y, z):
    """Lanterna em pé sobre um bloco (o bloco abaixo precisa existir)."""
    l.ponto(x, y, z, lanterna(False))


# ------------------------------------------------------------------------------------------------ escadas
def degraus(l, x, z, fy, d_fora, st="stone_brick", enc="stone_bricks", larg=1, eixo_larg=None):
    """Degraus externos até um piso em y=fy (topo em fy+1). `d_fora` = direção que se afasta da casa (a escada SOBE em sentido oposto).
    Posição (x,z) = primeiro degrau junto à soleira. larg>1 abre lateralmente (eixo_larg 'x' ou 'z')."""
    dx, dz = VEC[d_fora]
    sobe = OPOSTO[d_fora]
    eixo_larg = eixo_larg or ("x" if d_fora in (N, S) else "z")
    for j in range(fy):
        y = fy - j
        for w in range(larg):
            xx = x + dx * j + (w if eixo_larg == "x" else 0)
            zz = z + dz * j + (w if eixo_larg == "z" else 0)
            if not l.dentro(xx, zz):
                continue
            l.ponto(xx, y, zz, esc(st, sobe))
            for yy in range(1, y):
                l.ponto(xx, yy, zz, enc)


def escada_int(l, x, z, y_piso, d, madeira="spruce", guarda=True):
    """Lance reto de 4 degraus subindo no sentido d a partir de (x,z) no piso y_piso. Abre o piso de cima em k=1,2 e põe guarda de cerca ao lado.
    Devolve as células (x,z) usadas + 1 antes e 1 depois (reservar para mobília nos dois andares)."""
    dx, dz = VEC[d]
    cels = set()
    for k in range(4):
        l.ponto(x + dx * k, y_piso + 1 + k, z + dz * k, esc(madeira, d))
        cels.add((x + dx * k, z + dz * k))
    for k in (1, 2):
        l.ponto(x + dx * k, y_piso + 4, z + dz * k, "air")
    cels.add((x - dx, z - dz))
    cels.add((x + dx * 4, z + dz * 4))
    if guarda:
        lat = (dz, dx)                                  # perpendicular
        for k in (1, 2):
            for s in (-1, 1):
                xx, zz = x + dx * k + lat[0] * s, z + dz * k + lat[1] * s
                if (xx, y_piso + 4, zz) in l.blocos and l.vazio(xx, y_piso + 5, zz):
                    l.ponto(xx, y_piso + 5, zz, cerca_nome(madeira))
    return cels


def reservar(l, cels):
    l.reserva_extra = getattr(l, "reserva_extra", set()) | set(cels)


def reservar_vidro(l, eixo, a1, a2, ref, para, prof=1):
    """Reserva (nada de estante) as células internas junto a uma parede de vidro. para = direção para dentro."""
    dx, dz = VEC[para]
    cels = set()
    for a in range(a1, a2 + 1):
        for p in range(1, prof + 1):
            cels.add((a + dx * p, ref + dz * p) if eixo == "x" else (ref + dx * p, a + dz * p))
    reservar(l, cels)


# ------------------------------------------------------------------------------------------------ interiores
def parede_int(l, eixo, pos, a1, a2, y, mat, porta_em=None, madeira="birch", alt=3):
    """Divisória interna. eixo 'x': ao longo de x em z=pos; 'z': ao longo de z em x=pos. y = pé do andar. Porta em `porta_em`."""
    for a in range(a1, a2 + 1):
        for yy in range(y, y + alt):
            l.ponto(*((a, yy, pos) if eixo == "x" else (pos, yy, a)), mat)
    if porta_em is not None:
        if eixo == "x":
            C.porta_interna(l, porta_em, pos, "x", madeira, y)
        else:
            C.porta_interna(l, pos, porta_em, "z", madeira, y)


def sala(nome, x1, z1, x2, z2, y, uso, res=()):
    return MB.Sala(nome, x1, z1, x2, z2, y, uso, res)


def mobiliar_salas(l, salas, estilo=None):
    est = {"madeira": "spruce", "lareira": 0.0, "sofa": "birch", "tapete": "light_blue"}
    est.update(estilo or {})
    C.mobiliar_tudo(l, salas, est)


def luz_sala(l, x, y, z, pend=True):
    """Lanterna avulsa (pendurada: precisa de bloco no teto; senão em pé sobre o piso)."""
    l.ponto(x, y, z, lanterna(pend))


# ------------------------------------------------------------------------------------------------ garagem
def portao_garagem(l, xa, xb, z, y=2, h=3, mat1="dark_oak_planks", mat2="spruce_planks"):
    """Portão basculante de ripas horizontais alternadas (vão xa..xb, altura h) no plano z."""
    for x in range(xa, xb + 1):
        for k in range(h):
            l.ponto(x, y + k, z, B(mat1 if k % 2 == 0 else mat2))


def vaga_carro(l, x, z, cor="light_blue", y=1):
    C.carro(l, x, z, cor, y=y)


# ------------------------------------------------------------------------------------------------ varandas, pergolados, marquises
def pergolado(l, x1, z1, x2, z2, y_topo, pilar="spruce_fence", viga="spruce_planks", ripa="spruce_slab", ripa_eixo="z", cada=2, altura_pilar=None):
    """Pergolado: pilares nos 4 cantos (de y=1 a y_topo-1), vigas em volta e ripas cruzadas a cada `cada` células, tudo em y_topo."""
    for (x, z) in ((x1, z1), (x2, z1), (x1, z2), (x2, z2)):
        for y in range(1, y_topo):
            l.ponto(x, y, z, B(pilar))
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            borda = x in (x1, x2) or z in (z1, z2)
            if borda:
                l.ponto(x, y_topo, z, B(viga))
            elif ripa_eixo == "z" and (x - x1) % cada == 0:
                l.ponto(x, y_topo, z, laj(ripa.replace("_slab", ""), True))
            elif ripa_eixo == "x" and (z - z1) % cada == 0:
                l.ponto(x, y_topo, z, laj(ripa.replace("_slab", ""), True))


def marquise(l, x1, x2, z1, z2, y, mat="smooth_quartz", beiral_mat=None):
    """Laje fina de cobertura (marquise) em y entre os cantos; pilares são do chamador."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            l.ponto(x, y, z, B(mat) if not mat.endswith("_slab") else laj(mat))


def coluna(l, x, z, y1, y2, mat):
    for y in range(y1, y2 + 1):
        l.ponto(x, y, z, mat)


# ------------------------------------------------------------------------------------------------ piscina / deck
def piscina(l, x1, z1, x2, z2, agua=True, fundo="light_blue_glazed_terracotta", y=1):
    """Bacia retangular: fundo azulejado em y-1 (camada do terreno), água em y (ou vazia). O deck em volta (y) é do chamador
    e precisa existir nas 4 bordas para selar a água."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            l.ponto(x, y - 1, z, fundo)
            l.ponto(x, y, z, M + "water" if agua else "air")


def deck(l, x1, z1, x2, z2, mat, y=1):
    l.piso(x1, z1, x2, z2, y, mat)


# ------------------------------------------------------------------------------------------------ telhados próprios
def telhado_borboleta(l, x1, z1, x2, z2, y, eixo, esc_nome, laj_nome, beiral=1, ponta=0, subida=1):
    """Telhado borboleta: duas águas invertidas, vale no centro (linha `meio`) e bordas altas. `eixo` = direção do vale.
    A altura sobe `subida` por fileira (1 = 45 graus). Devolve o y mais alto (bordas)."""
    u1, u2, v1, v2 = (x1, x2, z1, z2) if eixo == "x" else (z1, z2, x1, x2)
    va, vb, ua, ub = v1 - beiral, v2 + beiral, u1 - ponta, u2 + ponta
    meio = (va + vb) // 2
    pos, neg = (S, N) if eixo == "x" else (L, O)
    topo = y
    for v in range(va, vb + 1):
        d = abs(v - meio)
        alt = y + d // subida
        for u in range(ua, ub + 1):
            xx, zz = (u, v) if eixo == "x" else (v, u)
            if d == 0:
                l.ponto(xx, alt, zz, laj(laj_nome, True))
            else:
                # lado norte/oeste (v<meio): a escada desce para o vale = sobe para fora (direção neg); lado sul/leste: sobe para pos
                l.ponto(xx, alt, zz, esc(esc_nome, neg if v < meio else pos))
        topo = max(topo, alt)
    return topo
