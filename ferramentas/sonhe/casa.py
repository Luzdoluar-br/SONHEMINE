"""Construtor paramétrico de edificações (casas, lojas, instituições): corpo com andares, paredes com ritmo de janelas, porta, escada interna,
salas mobiliadas, telhado, varanda, garagem, chaminé e jardim.

Níveis (y): terreno = 0 · piso do térreo = 1 (pé em y=2) · cada andar tem 4 de pé-direito: piso do andar k em y = 1 + 4k, forro em y = 1 + 4(k+1).
Frente = NORTE (z menor). A porta fica na parede norte do corpo principal.
"""
from . import paletas as PL
from . import telhados as TL
from . import mobilia as MB
from .nucleo import M, L, O, S, N, esc, laj, tronco, lanterna, bloco_porta, cerca_nome, pal, B, folha, CARD, VEC
from .plantas import arvore, arbusto, canteiro, gramado, cerca_viva, flor


def _p(p, k, d=None):
    return p.get(k, d)


class Corpo:
    """Guarda a geometria do corpo principal para as outras etapas (garagem, varanda...)."""

    def __init__(self, x0, z0, cw, cd, andares):
        self.x0, self.z0, self.cw, self.cd, self.andares = x0, z0, cw, cd, andares
        self.x1, self.z1 = x0 + cw - 1, z0 + cd - 1
        self.topo = 1 + 4 * andares          # y do forro final
        self.portas = {}                     # nome -> (x, z)
        self.janelas = {}                    # parede -> [posições]
        self.evitar = {"N": set(), "S": set(), "L": set(), "O": set()}


# ------------------------------------------------------------------------------------------------ terreno
def terreno_frente(l, calcada="stone", faixa=2, meio_fio=True):
    """Calçada ao longo da borda norte (z = 0..faixa-1) e meio-fio na linha z = 0."""
    for x in range(l.W):
        for z in range(faixa):
            l.ponto(x, 0, z, pal([("stone", 4), ("andesite", 2), ("polished_andesite", 2)], 11 + x))
        if meio_fio:
            l.ponto(x, 0, 0, M + "smooth_stone")


def caminho(l, x_ini, z_ini, x_fim, z_fim, largura=1, bloco=None):
    """Caminho em L (primeiro em z, depois em x) de um ponto a outro, em y=0, com variação de pedras."""
    bloco = bloco or pal([("stone_bricks", 3), ("cobblestone", 1), ("polished_andesite", 2), ("andesite", 1)], 5)
    z = z_ini
    passo = 1 if z_fim >= z_ini else -1
    while z != z_fim:
        for w in range(largura):
            if l.dentro(x_ini + w, z):
                l.ponto(x_ini + w, 0, z, bloco)
        z += passo
    x = x_ini
    passo = 1 if x_fim >= x_ini else -1
    while x != x_fim + passo * largura:
        for w in range(largura):
            if l.dentro(x, z_fim + w):
                l.ponto(x, 0, z_fim + w, bloco)
        x += passo


# ------------------------------------------------------------------------------------------------ corpo
def levantar(l, c, pa, rodape=True, cornija=True, canto=True, base_y=1):
    """Fundação, paredes de todos os andares, forros e pisos. `pa` = dict de paleta de parede."""
    x0, z0, x1, z1 = c.x0, c.z0, c.x1, c.z1
    # fundação / piso do térreo
    l.piso(x0, z0, x1, z1, base_y, pal(PL.PISOS["tabua"], 3))
    l.parede(x0, z0, x1, z1, base_y, base_y, pa["rodape"])
    for k in range(c.andares):
        fy = 1 + 4 * k
        y1, y2 = fy + 1, fy + 4
        l.parede(x0, z0, x1, z1, y1, y2, pa["parede"])
        if rodape and k == 0:
            l.parede(x0, z0, x1, z1, y1, y1, pa["rodape"])
        # forro/piso do andar de cima
        l.piso(x0 + 1, z0 + 1, x1 - 1, z1 - 1, y2, pal(PL.PISOS["tabua" if k % 2 == 0 else "tabua_escura"], 7 + k))
        if cornija:
            l.parede(x0, z0, x1, z1, y2, y2, B(pa["trim"]))
        if canto:
            for (x, z) in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
                for y in range(y1, y2 + 1):
                    l.ponto(x, y, z, tronco(pa["canto"], "y"))
    # forro final como piso de sótão (fecha o teto)
    return c


def porta_frente(l, c, pa, x, aberta=False, hinge=False):
    """Porta na parede norte em (x, z0)."""
    z = c.z0
    l.ponto(x, 2, z, bloco_porta(pa["madeira"], N, False, hinge, aberta))
    l.ponto(x, 3, z, bloco_porta(pa["madeira"], N, True, hinge, aberta))
    for dx in (-1, 1):                  # batentes de madeira clara
        l.ponto(x + dx, 2, z, B(pa["trim"]))
        l.ponto(x + dx, 3, z, B(pa["trim"]))
    l.ponto(x, 4, z, B(pa["trim"]))
    c.portas["frente"] = (x, z)
    c.evitar["N"].update({x - 1, x, x + 1})
    l.pontos["entrada"] = (x, 2, z)
    # degrau
    l.ponto(x, 1, z - 1, esc(pa["trim"].replace("_planks", "") if "planks" in pa["trim"] else "stone_brick", S))
    # luminária ao lado da porta
    lx = x + 2 if x + 2 < c.x1 else x - 2
    l.ponto(lx, 4, z, lanterna(False))


def porta_interna(l, x, z, eixo, madeira, y):
    """Porta numa divisória. eixo 'x' = a divisória corre ao longo de x (passa-se em z); 'z' = corre ao longo de z."""
    fora = N if eixo == "x" else O
    l.ponto(x, y, z, bloco_porta(madeira, fora, False))
    l.ponto(x, y + 1, z, bloco_porta(madeira, fora, True))


def janela(l, a, y, ref, parede, pa, altura=2, largura=2, vidro="glass_pane", estilo="anel"):
    """Janela de `largura` x `altura` com moldura de `trim`. `a` = início ao longo da parede, `ref` = z (parede N/S) ou x (parede L/O)."""
    horizontal = parede in ("N", "S")
    P = (lambda u, yy: (a + u, yy, ref)) if horizontal else (lambda u, yy: (ref, yy, a + u))
    trim = B(pa["trim"])
    for u in range(largura):
        for h in range(altura):
            x, yy, z = P(u, y + h)
            l.ponto(x, yy, z, vidro)
    if estilo == "anel":
        for u in range(-1, largura + 1):
            for h in (-1, altura):
                x, yy, z = P(u, y + h)
                l.ponto(x, yy, z, trim)
        for h in range(altura):
            for u in (-1, largura):
                x, yy, z = P(u, y + h)
                l.ponto(x, yy, z, trim)
    elif estilo == "barras":
        for u in range(-1, largura + 1):
            for h in (-1, altura):
                x, yy, z = P(u, y + h)
                l.ponto(x, yy, z, trim)
    return True


def janelas_parede(l, c, pa, parede, y_base, vidro="glass_pane", largura=2, altura=2, estilo="anel", extra_evitar=()):
    """Janelas com ritmo constante ao longo de uma parede do corpo. Procura trechos livres (sem porta/divisória) e distribui
    janelas igualmente espaçadas em cada trecho, com ao menos 1 bloco de parede entre molduras."""
    if parede in ("N", "S"):
        a1, a2, ref = c.x0, c.x1, (c.z0 if parede == "N" else c.z1)
    else:
        a1, a2, ref = c.z0, c.z1, (c.x0 if parede == "O" else c.x1)
    evit = set(c.evitar[parede]) | set(extra_evitar)
    livres = [a for a in range(a1 + 1, a2) if a not in evit]          # a1 e a2 são os cantos
    runs, atual = [], []
    for a in livres:
        if atual and a != atual[-1] + 1:
            runs.append(atual)
            atual = []
        atual.append(a)
    if atual:
        runs.append(atual)
    pos = []
    for run in runs:
        ln = len(run)
        for w in sorted({largura, 1}, reverse=True):
            anel = w + 2
            n = (ln + 1) // (anel + 1)
            if n >= 1:
                break
        else:
            continue
        livre = ln - n * anel
        g = livre // (n + 1)
        cur = run[0] + g + (livre - g * (n + 1)) // 2
        for i in range(n):
            a = cur + 1                      # início do vidro (a moldura começa em a-1)
            janela(l, a, y_base, ref, parede, pa, altura, w, vidro, estilo)
            pos.append((a, w))
            cur += anel + g
    c.janelas.setdefault(parede, []).extend((y_base, a, w) for (a, w) in pos)
    return pos


# ------------------------------------------------------------------------------------------------ divisórias e salas
def divisoria(l, c, pa, eixo, pos, y_piso, a1, a2, porta_em=None, madeira=None):
    """Parede interna de um bloco de largura entre a1..a2. eixo 'x': corre ao longo de x em z=pos (porta em x=porta_em)."""
    y1 = y_piso + 1
    mat = pal([("white_concrete", 3), ("calcite", 2), ("smooth_quartz", 1)], 21 + pos)
    for a in range(a1, a2 + 1):
        for y in range(y1, y_piso + 4):
            if eixo == "x":
                l.ponto(a, y, pos, mat)
            else:
                l.ponto(pos, y, a, mat)
    if porta_em is not None:
        madeira = madeira or pa["madeira"]
        if eixo == "x":
            porta_interna(l, porta_em, pos, "x", madeira, y1)
        else:
            porta_interna(l, pos, porta_em, "z", madeira, y1)


def escada_lance(l, x, z_ini, y_piso, d, madeira, sentido=S):
    """Lance reto de 4 degraus ao longo de z (sentido S: sobe para o sul) em x, partindo do piso y_piso (bloco do piso).
    Degrau k em (x, y_piso+1+k, z_ini+k*sinal). Abre o forro acima. Devolve as células ocupadas (x,z)."""
    sinal = 1 if sentido == S else -1
    cels = []
    for k in range(4):
        z = z_ini + k * sinal
        l.ponto(x, y_piso + 1 + k, z, esc(madeira, sentido))
        cels.append((x, z))
    # abre o piso do andar de cima nas células k=1 e k=2 (k=3 é o degrau no próprio plano do piso)
    for k in (1, 2):
        l.ponto(x, y_piso + 4, z_ini + k * sinal, "air")
    return cels


# ------------------------------------------------------------------------------------------------ interior
def planejar_interior(l, c, pa, p, estilo_mob):
    """Divide cada andar em salas, abre divisórias com portas, põe a escada e mobília. Devolve lista de Sala."""
    xi1, xi2, zi1, zi2 = c.x0 + 1, c.x1 - 1, c.z0 + 1, c.z1 - 1
    prof = zi2 - zi1 + 1
    larg = xi2 - xi1 + 1
    salas = []
    lado_escada = p.get("escada", "O")
    madeira = pa["madeira"]
    tem_escada = c.andares > 1
    fr = prof if prof < 9 else max(5, min(prof - 4, int(round(prof * 0.5))))
    z_div = zi1 + fr
    if tem_escada and fr < 5:
        fr = 5
        z_div = zi1 + fr
    dividir = prof >= 9
    xe = xi1 if lado_escada == "O" else xi2
    if dividir:
        c.evitar["L"] |= {z_div - 1, z_div, z_div + 1}
        c.evitar["O"] |= {z_div - 1, z_div, z_div + 1}
    reservado_escada = set()
    if tem_escada:
        for z in range(zi1, zi1 + 5):
            reservado_escada.add((xe, z))
            reservado_escada.add((xe + (1 if lado_escada == "O" else -1), z))
    # --- cada andar
    for k in range(c.andares):
        fy = 1 + 4 * k
        y = fy + 1
        res_k = set(reservado_escada) | set(p.get("reservar", ()))
        if c.portas.get("frente") and k == 0:
            px, pz = c.portas["frente"]
            res_k |= {(px, zi1), (px - 1, zi1), (px + 1, zi1), (px, zi1 + 1)}
        usos_frente = "sala" if k == 0 else "estar"
        if dividir:
            # divisória frontal com portas para cada sala dos fundos
            n_fundos = 1 if larg < 9 else (2 if larg < 15 else 3)
            fundos = []
            corte = [xi1 + (larg * i) // n_fundos for i in range(n_fundos + 1)]
            for i in range(n_fundos):
                a = corte[i] + (1 if i > 0 else 0)
                b = (corte[i + 1] - 1) if i < n_fundos - 1 else xi2
                fundos.append((a, b))
            # divisória em z_div
            xs_porta = []
            for (a, b) in fundos:
                cx = (a + b) // 2
                if tem_escada and abs(cx - xe) <= 1:
                    cx = cx + (2 if lado_escada == "O" else -2)
                cx = max(a, min(b, cx))
                xs_porta.append(cx)
            # divisória
            mat = pal([("white_concrete", 3), ("calcite", 2), ("smooth_quartz", 1)], 31 + k)
            for x in range(xi1, xi2 + 1):
                for yy in range(y, y + 3):
                    l.ponto(x, yy, z_div, mat)
            for cx in xs_porta:
                porta_interna(l, cx, z_div, "x", madeira, y)
                res_k |= {(cx, z_div - 1), (cx, z_div + 1)}
            # divisórias laterais entre salas dos fundos
            for i in range(1, n_fundos):
                xd = corte[i]
                c.evitar["S"] |= {xd - 1, xd, xd + 1}
                for z in range(z_div + 1, zi2 + 1):
                    for yy in range(y, y + 3):
                        l.ponto(xd, yy, z, mat)
                # passagem em arco entre salas dos fundos
                zc = (z_div + 1 + zi2) // 2
                for yy in (y, y + 1):
                    l.ponto(xd, yy, zc, "air")
            usos_fundos = (["cozinha", "jantar", "escritorio"] if k == 0 else ["quarto", "quarto", "banheiro"])
            if k > 0 and n_fundos == 1:
                usos_fundos = ["quarto"]
            if k == 0 and n_fundos == 1:
                usos_fundos = ["cozinha"]
            salas.append(MB.Sala("%s_%d" % (usos_frente, k), xi1, zi1, xi2, z_div - 1, y, usos_frente, res_k))
            for i, (a, b) in enumerate(fundos):
                uso = usos_fundos[i % len(usos_fundos)]
                if k > 0 and i == len(fundos) - 1 and len(fundos) >= 2:
                    uso = "banheiro"
                xa = a if i == 0 else a
                xb = b - (1 if i < n_fundos - 1 else 0)
                if i > 0:
                    xa = a
                salas.append(MB.Sala("%s_%d_%d" % (uso, k, i), xa, z_div + 1, xb, zi2, y, uso, res_k))
        else:
            xm = (xi1 + xi2) // 2
            if k == 0:
                salas.append(MB.Sala("sala_0", xi1, zi1, xm, zi2, y, "sala", res_k))
                salas.append(MB.Sala("cozinha_0", xm + 1, zi1, xi2, zi2, y, "cozinha", res_k))
            else:
                salas.append(MB.Sala("quarto_%d" % k, xi1, zi1, xm, zi2, y, "quarto", res_k))
                salas.append(MB.Sala("estar_%d" % k, xm + 1, zi1, xi2, zi2, y, "estar", res_k))
        # escada que sobe deste andar
        if tem_escada and k < c.andares - 1:
            escada_lance(l, xe, zi1, fy, S, madeira, S)
            # parapeito do vão no andar de cima: cerca nas laterais do vão (lado do quarto)
            yb = fy + 5
            lado = 1 if lado_escada == "O" else -1
            for kk in (1, 2):
                xf = xe + lado
                if (xf, zi1 + kk) not in l.ocup:
                    l.ponto(xf, yb, zi1 + kk, cerca_nome(madeira))
    return salas


def mobiliar_tudo(l, salas, estilo):
    for s in salas:
        MB.mobiliar(l, s, estilo)
        l.salas.append((s.nome, s.x1, s.z1, s.x2, s.z2, s.y))


# ------------------------------------------------------------------------------------------------ telhado + chaminé
def cobrir(l, c, pa, tl, forma, **kw):
    y = c.topo
    empena = B(kw.pop("empena", None) or pa["parede"])
    if forma in ("x", "z"):
        return TL.duas_aguas(l, c.x0, c.z0, c.x1, c.z1, y, forma, tl, empena, kw.get("beiral", 1), kw.get("ponta", 0))
    if forma in ("suave_x", "suave_z"):
        return TL.suave(l, c.x0, c.z0, c.x1, c.z1, y, forma[-1], tl, empena, kw.get("beiral", 1), kw.get("ponta", 0))
    if forma == "quatro":
        return TL.quatro_aguas(l, c.x0, c.z0, c.x1, c.z1, y, tl, kw.get("beiral", 1))
    if forma.startswith("uma_"):
        sobe = {"uma_s": S, "uma_n": N, "uma_l": L, "uma_o": O}[forma]
        return TL.uma_agua(l, c.x0, c.z0, c.x1, c.z1, y, sobe, tl, empena, kw.get("beiral", 1))
    if forma == "plano":
        return TL.plano(l, c.x0, c.z0, c.x1, c.z1, y, pa["trim"], kw.get("parapeito", 1), kw.get("tampa"), kw.get("beiral", 0))
    raise ValueError(forma)


def chamine(l, x, z, y_base, y_topo, tijolo="brick_block", largura=2, fumaca=True):
    """Chaminé de tijolo (largura x largura) de y_base até y_topo, com capa de lajes e fogueira acesa no topo."""
    for xx in range(x, x + largura):
        for zz in range(z, z + largura):
            for y in range(y_base, y_topo + 1):
                l.ponto(xx, y, zz, M + tijolo)
            l.ponto(xx, y_topo + 1, zz, laj(tijolo.replace("_block", "").replace("bricks", "brick") if tijolo != "brick_block" else "brick"))
    if fumaca and largura == 1:
        l.ponto(x, y_topo + 1, z, (M + "campfire", {"extinguished": False, "minecraft:cardinal_direction": "south"}))


# ------------------------------------------------------------------------------------------------ varanda
def varanda(l, c, pa, x1, x2, prof=3, colunas="tronco", piso="oak_planks", telhado=None, guarda=True):
    """Varanda coberta na frente (norte) do corpo: piso em y=1, colunas, guarda-corpo e cobertura de uma água ligada à parede."""
    z_ext = c.z0 - prof
    for x in range(x1, x2 + 1):
        for z in range(z_ext, c.z0):
            if l.dentro(x, z):
                l.ponto(x, 1, z, pal([(piso, 3), ("birch_planks" if piso != "birch_planks" else "oak_planks", 1)], 41 + x))
    px = c.portas.get("frente", ((x1 + x2) // 2, 0))[0]
    # colunas nos cantos externos e a cada ~4 blocos
    xs = sorted({x1, x2} | set(range(x1 + 4, x2 - 1, 4)))
    for x in xs:
        z = z_ext
        for y in range(2, 5):
            if colunas == "tronco":
                l.ponto(x, y, z, tronco(pa["canto"], "y"))
            else:
                l.ponto(x, y, z, M + pa["madeira"] + "_fence" if pa["madeira"] != "oak" else M + "oak_fence")
    # guarda-corpo entre colunas (deixa vão da escada na frente da porta)
    if guarda:
        for x in range(x1, x2 + 1):
            if abs(x - px) <= 1:
                continue
            if x not in xs and l.dentro(x, z_ext):
                l.ponto(x, 2, z_ext, cerca_nome(pa["madeira"]))
        for z in range(z_ext, c.z0):
            for x in (x1, x2):
                if (x, z) not in [(x, z_ext)] and l.vazio(x, 2, z):
                    l.ponto(x, 2, z, cerca_nome(pa["madeira"]))
    # cobertura de uma água subindo em direção à casa
    t = telhado
    if t:
        TL.uma_agua(l, x1, z_ext + 1, x2, c.z0 - 1, 5, S, t, B(pa["trim"]), beiral=0, linhas=prof - 1)
        for x in range(x1, x2 + 1):
            l.ponto(x, 5, z_ext, esc(t["esc"], S))
    # degraus à frente da porta
    for dx in (-1, 0, 1):
        if l.dentro(px + dx, z_ext - 1):
            l.ponto(px + dx, 1, z_ext - 1, esc("stone_brick", S))
    # lanternas penduradas sob a cobertura
    for x in (x1 + 1, x2 - 1):
        if l.vazio(x, 4, z_ext + 1) and not (abs(x - px) <= 0):
            l.ponto(x, 4, z_ext + 1, lanterna(True)) if (x, 5, z_ext + 1) in l.blocos else None
    return z_ext


# ------------------------------------------------------------------------------------------------ garagem
def carro(l, x, z, cor="light_blue", y=0, comprimento=6):
    """Sedã pequeno com a frente (capô) virada para o norte: 3 de largura (x) por `comprimento` (z) por 3 de altura.
    `y` é a camada do chão sobre a qual o carro assenta (as rodas ficam em y+1)."""
    corpo = M + cor + "_concrete"
    rodas = {(0, 1), (2, 1), (0, comprimento - 2), (2, comprimento - 2)}
    for dx in range(3):
        for dz in range(comprimento):
            l.ponto(x + dx, y + 1, z + dz, M + "black_concrete" if (dx, dz) in rodas else corpo)
    for dx in (0, 2):                                        # faróis
        l.ponto(x + dx, y + 1, z, M + "yellow_stained_glass")
    cabine = range(2, comprimento - 2)
    for dz in range(comprimento):
        for dx in range(3):
            if dz in cabine:
                l.ponto(x + dx, y + 2, z + dz, M + "light_gray_stained_glass")
    for dx in range(3):
        for dz in cabine:
            l.ponto(x + dx, y + 3, z + dz, corpo)
    return True
