"""Montagem completa de uma casa de bairro a partir de uma configuração (`cfg`). Usada pelas 45 residências e por muitos outros edifícios."""
from . import casa as C
from . import paletas as PL
from . import telhados as TL
from .nucleo import M, L, O, S, N, esc, laj, pal, B, folha, cerca_nome, portao, lanterna, tronco
from .plantas import arvore, arbusto, canteiro, gramado, cerca_viva, flor, FLORES_PASTEL

PADRAO = dict(
    parede="creme", telhado="tijolo", forma="x", andares=1, cw=14, cd=11, x0=None, z0=7, porta_dx=0, escada="O",
    varanda=None, garagem=None, chamine=None, jardim=True, cerca="frente", janela_w=2, vidro="glass_pane", estilo_janela="barras",
    arvores=None, mobilia=None, beiral=1, ponta=0, empena=None, caminho=True, caixa_correio=True, rodape=True, estilo_mob=None,
    telhado_garagem="plano", garagem_prof=9, garagem_larg=7, garagem_recuo=1, calcada=True, parapeito=1, tampa=None,
)


def reservar_janelas(l, c, largura):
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


def garagem(l, c, pa, tl, lado, gw, gd, recuo, tipo_telhado, parapeito=1):
    """Garagem anexa para 1 carro, no lado `lado` ('L' ou 'O') do corpo, com porta de enrolar voltada para o norte."""
    zg = c.z0 + recuo
    xg = c.x1 if lado == "L" else c.x0 - gw + 1
    g = C.Corpo(xg, zg, gw, gd, 1)
    # piso, paredes, forro
    l.piso(g.x0, g.z0, g.x1, g.z1, 1, B("light_gray_concrete"))
    l.parede(g.x0, g.z0, g.x1, g.z1, 1, 1, pa["rodape"])
    l.parede(g.x0, g.z0, g.x1, g.z1, 2, 5, pa["parede"])
    l.parede(g.x0, g.z0, g.x1, g.z1, 5, 5, B(pa["trim"]))
    l.piso(g.x0 + 1, g.z0 + 1, g.x1 - 1, g.z1 - 1, 5, pal([("birch_planks", 2), ("oak_planks", 1)], 61))
    for (x, z) in ((g.x0, g.z0), (g.x1, g.z0), (g.x0, g.z1), (g.x1, g.z1)):
        for y in range(2, 6):
            l.ponto(x, y, z, tronco(pa["canto"], "y"))
    # porta de enrolar: vão de (gw-4) de largura centrado, recuado 1 bloco, ripas alternadas
    vao = gw - 4
    xa = g.x0 + (gw - vao) // 2
    for x in range(xa - 1, xa + vao + 1):
        for y in range(2, 5):
            if xa <= x < xa + vao:
                l.ponto(x, y, g.z0, "air")
                l.ponto(x, y, g.z0 + 1, B("light_gray_concrete" if y % 2 == 0 else "white_concrete"))
            else:
                l.ponto(x, y, g.z0, B(pa["trim"]))
    for x in range(xa - 1, xa + vao + 1):
        l.ponto(x, 5, g.z0, B(pa["trim"]))
    # recuo: o interior atrás da porta precisa de espaço: limpa o que estiver na faixa da porta
    for x in range(xa, xa + vao):
        for y in range(2, 5):
            for z in range(g.z0 + 2, g.z1):
                l.ponto(x, y, z, "air")
    # lanternas ao lado do vão
    for x in (xa - 1, xa + vao):
        l.ponto(x, 4, g.z0 - 1, lanterna(True)) if (x, 5, g.z0 - 1) in l.blocos else None
    # carro dentro
    C.carro(l, xa + (vao - 3) // 2, g.z0 + 3, "light_blue", y=1)
    # janela pequena na lateral
    zc = g.z0 + gd // 2
    for dz in (0, 1):
        lado_ext = g.x1 if lado == "L" else g.x0
        l.ponto(lado_ext, 3, zc + dz, B("glass_pane"))
        l.ponto(lado_ext, 4, zc + dz, B("glass_pane"))
    # porta interna entre garagem e casa
    zz = max(g.z0 + 2, c.z0 + 2)
    xdiv = c.x1 if lado == "L" else c.x0
    C.porta_interna(l, xdiv, zz, "z", pa["madeira"], 2)
    # entrada de carros
    for x in range(xa, xa + vao):
        for z in range(0, g.z0):
            l.ponto(x, 0, z, B("light_gray_concrete"))
    l.salas.append(("garagem", g.x0 + 1, g.z0 + 1, g.x1 - 1, g.z1 - 1, 2))
    # iluminação interna
    l.ponto(g.x0 + gw // 2, 4, g.z0 + gd // 2, lanterna(True))
    # telhado
    if tipo_telhado == "plano":
        TL.plano(l, g.x0, g.z0, g.x1, g.z1, 5, pa["trim"], parapeito, None, 0)
    else:
        TL.duas_aguas(l, g.x0, g.z0, g.x1, g.z1, 5, "x", tl, B(pa["parede"]), 1, 0)
    return g, (xa, vao)


def montar_casa(l, **kw):
    cfg = {**PADRAO, **kw}
    pa = PL.paleta_parede(cfg["parede"], l.semente)
    tl = PL.telhado(cfg["telhado"])
    cw, cd, andares = cfg["cw"], cfg["cd"], cfg["andares"]
    gar = cfg["garagem"]
    # posição horizontal: centraliza o conjunto casa+garagem
    gw = cfg["garagem_larg"] if gar else 0
    conj = cw + (gw - 1 if gar else 0)
    x0 = cfg["x0"]
    if x0 is None:
        x0 = (l.W - conj) // 2 + (gw - 1 if gar == "O" else 0)
    z0 = cfg["z0"]
    if cfg["calcada"]:
        C.terreno_frente(l)
    c = C.Corpo(x0, z0, cw, cd, andares)
    l.caixas.append((c.x0, c.z0, c.x1, c.z1))
    C.levantar(l, c, pa, rodape=cfg["rodape"])
    px = x0 + cw // 2 + cfg["porta_dx"]
    C.porta_frente(l, c, pa, px)
    g = None
    if gar:
        g, (gxa, gvao) = garagem(l, c, pa, tl, gar, gw, cfg["garagem_prof"], cfg["garagem_recuo"], cfg["telhado_garagem"], cfg["parapeito"])
        l.caixas.append((g.x0, g.z0, g.x1, g.z1))
        res = {(c.x1 - 1 if gar == "L" else c.x0 + 1, max(g.z0 + 2, c.z0 + 2)), (c.x1 - 2 if gar == "L" else c.x0 + 2, max(g.z0 + 2, c.z0 + 2))}
        cfg["reservar"] = tuple(res)
    if gar == "L":
        c.evitar["L"] |= set(range(g.z0 - 1, g.z1 + 2))
    elif gar == "O":
        c.evitar["O"] |= set(range(g.z0 - 1, g.z1 + 2))
    salas = C.planejar_interior(l, c, pa, {"escada": cfg["escada"], "reservar": cfg.get("reservar", ())}, cfg["estilo_mob"] or {})
    for k in range(andares):
        yb = 1 + 4 * k + 2
        for parede in ("N", "S", "L", "O"):
            C.janelas_parede(l, c, pa, parede, yb, cfg["vidro"], cfg["janela_w"], 2, cfg["estilo_janela"])
    reservar_janelas(l, c, cfg["janela_w"])
    estilo = {"madeira": pa["madeira"], "cor": cfg.get("cor_cama", "red"), "tapete": cfg.get("tapete", "light_blue"), "sofa": cfg.get("sofa", "birch")}
    estilo.update(cfg["estilo_mob"] or {})
    C.mobiliar_tudo(l, salas, estilo)
    cume = C.cobrir(l, c, pa, tl, cfg["forma"], beiral=cfg["beiral"], ponta=cfg["ponta"], empena=cfg["empena"], parapeito=cfg["parapeito"], tampa=cfg["tampa"])
    if cfg["varanda"]:
        v = cfg["varanda"]
        a, b = v.get("x1", px - 4), v.get("x2", px + 4)
        a, b = max(a, c.x0), min(b, c.x1)
        C.varanda(l, c, pa, a, b, v.get("prof", 3), v.get("colunas", "tronco"), v.get("piso", "oak_planks"), tl if v.get("telhado", True) else None)
    if cfg["chamine"]:
        lado = cfg["chamine"]
        if cfg["forma"] in ("x", "suave_x"):
            cx = c.x0 + 2 if lado == "O" else c.x1 - 3
            cz = (c.z0 + c.z1) // 2
            C.chamine(l, cx, cz, c.topo + 1, cume + 2, "brick_block" if cfg["telhado"] != "ardosia" else "stone_bricks")
        elif cfg["forma"] in ("z", "suave_z"):
            cx = (c.x0 + c.x1) // 2
            cz = c.z1 - 3
            C.chamine(l, cx, cz, c.topo + 1, cume + 2, "brick_block")
        else:
            cx = c.x0 + 2 if lado == "O" else c.x1 - 3
            C.chamine(l, cx, c.z0 + 2, c.topo + 1, cume + 1, "brick_block")
    # ---- jardim e frente do lote
    if cfg["caminho"]:
        zf = c.z0 - 1 - (cfg["varanda"].get("prof", 3) if cfg["varanda"] else 0) - 1
        for z in range(2, zf + 2):
            l.ponto(px, 0, z, pal([("stone_bricks", 3), ("cobblestone", 1), ("polished_andesite", 2), ("andesite", 1)], 5 + z))
    if cfg["jardim"]:
        gramado(l, 0, 2, l.W - 1, l.D - 1)
        zc = max(2, c.z0 - 2)
        if not cfg["varanda"]:
            for xa, xb in ((c.x0 + 1, px - 3), (px + 3, c.x1 - 1)):
                if xb - xa >= 2:
                    canteiro(l, xa, zc, xb, zc + 1, densidade=0.9, terra="coarse_dirt")
        for (ax, az, esp) in (cfg["arvores"] or []):
            arvore(l, ax, az, esp)
    if cfg["cerca"] == "frente":
        for x in range(0, l.W):
            if abs(x - px) <= 1:
                if x == px:
                    l.ponto(x, 1, 2, portao(pa["madeira"], N))
                continue
            if g and gar and (g.x0 <= x <= g.x1) and (gxa <= x < gxa + gvao):
                continue
            l.ponto(x, 1, 2, cerca_nome(pa["madeira"]))
    if cfg["caixa_correio"]:
        mx = px + 3 if px + 3 < l.W - 1 else px - 3
        l.ponto(mx, 1, 3, cerca_nome(pa["madeira"]))
        l.ponto(mx, 2, 3, (M + "barrel", {"facing_direction": 2, "open_bit": False}))
    l.placa_x = max(1, px - 3)
    l.pontos["corpo"] = (c.x0, c.z0, c.x1, c.z1)
    return c, pa, tl
