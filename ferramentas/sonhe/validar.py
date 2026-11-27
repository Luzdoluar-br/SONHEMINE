"""Validação automática de cada estrutura (testes ESTÁTICOS: não substituem o teste dentro do Minecraft)."""
import collections
import hashlib

from .nucleo import _n, _e
from construcao.auditoria_geral import auditar

LIM_W, LIM_D, LIM_H = 48, 48, 40          # limites do lote padrão da galeria (48x48) e altura
MAX_LINHA_PX = 84                         # largura máxima de uma linha de placa (px do alfabeto padrão, com margem de ~7%)
MAX_LINHA_CHARS = 15

_LARG = {" ": 3, "!": 1, '"': 3, "'": 1, "(": 3, ")": 3, "*": 3, ",": 1, ".": 1, ":": 1, ";": 1, "<": 4, ">": 4, "@": 6, "I": 3, "[": 3, "]": 3,
         "`": 2, "f": 4, "i": 1, "k": 4, "l": 2, "t": 3, "|": 1, "{": 3, "}": 3, "~": 6}


def largura_px(txt):
    """Largura aproximada do texto na fonte padrão de placa (avanço = largura do glifo + 1)."""
    return sum(_LARG.get(c, 5) + 1 for c in txt) - 1 if txt else 0


def problemas_placa(linhas):
    p = []
    if len(linhas) > 4:
        p.append("placa com mais de 4 linhas")
    for i, t in enumerate(linhas):
        if len(t) > MAX_LINHA_CHARS:
            p.append("linha %d da placa tem %d caracteres (máx %d): %r" % (i + 1, len(t), MAX_LINHA_CHARS, t))
        if largura_px(t) > MAX_LINHA_PX:
            p.append("linha %d da placa tem ~%d px (máx %d): %r" % (i + 1, largura_px(t), MAX_LINHA_PX, t))
        if "\n" in t or "§" in t:
            p.append("linha %d da placa tem caractere de controle" % (i + 1))
    return p


def transitavel(n, e):
    """Célula por onde o jogador pode estar (pé/cabeça): ar, tapetes, plantas baixas, portas."""
    return n == "air" or any(k in n for k in ("carpet", "grass", "tulip", "poppy", "daisy", "bluet", "dandelion", "cornflower", "allium", "valley",
                                              "door", "pressure_plate", "torch", "lantern", "button", "candle", "light_block", "fence_gate",
                                              "petals", "litter", "flower", "sapling", "vine", "lilac", "rose", "peony", "fern", "bush", "sign",
                                              "rail", "snow_layer", "lever", "tripwire", "wildflowers", "berry")) and "trapdoor" not in n


def apoio(n, e):
    """Bloco sobre o qual se pode pisar (topo utilizável)."""
    if n == "air" or transitavel(n, e) and "door" not in n and "fence_gate" not in n:
        return False
    if "trapdoor" in n:
        return True
    return not any(k in n for k in ("pane", "torch", "lantern", "chain", "bars", "web", "ladder", "water", "vine"))


def acessibilidade(l, partida, alvos, max_nos=400000):
    """BFS de um jogador (2 de altura, sobe 1 bloco por vez, desce até 3). Devolve o conjunto de alvos (x,y,z) NÃO alcançados."""
    B = l.blocos

    def info(p):
        b = B.get(p)
        return _n(b), _e(b)

    def baixo(p):
        n, _ = info(p)
        return "stairs" in n or n.endswith("_slab")

    def livre(p):
        n, e = info(p)
        return transitavel(n, e)

    def piso(p):
        return baixo(p) or apoio(*info((p[0], p[1] - 1, p[2])))

    def pode(p):
        return (livre(p) or baixo(p)) and livre((p[0], p[1] + 1, p[2]))
    fila = collections.deque([partida])
    visto = {partida}
    while fila and len(visto) < max_nos:
        x, y, z = fila.popleft()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, nz = x + dx, z + dz
            for ny in (y, y + 1, y - 1, y - 2, y - 3):
                q = (nx, ny, nz)
                if q in visto:
                    continue
                if not (0 <= nx < l.W and 0 <= nz < l.D) or ny < 1:
                    continue
                if not pode(q) or not piso(q):
                    continue
                if ny == y + 1 and not livre((x, y + 2, z)):       # sem espaço para pular (precisa de 2 livres acima do ponto de partida)
                    continue
                if ny < y and not (livre((nx, y, nz)) and livre((nx, y + 1, nz))):   # degrau para baixo precisa de passagem livre
                    continue
                visto.add(q)
                fila.append(q)
                break
    return {a for a in alvos if a not in visto}, visto


def hash_estrutura(l):
    h = hashlib.sha256()
    for p in sorted(l.blocos):
        h.update(repr((p, _n(l.blocos[p]), sorted(_e(l.blocos[p]).items()))).encode())
    return h.hexdigest()[:16]


def validar(l, spec, ignorar_auditoria=("E-21",), com_acesso=True):
    """Devolve (erros, avisos). Erros impedem a geração."""
    erros, avisos = [], []
    (x0, y0, z0), (x1, y1, z1) = l.caixa_limite()
    if (x0, y0, z0) != (0, 0, 0):
        erros.append("origem não é (0,0,0): caixa começa em %s" % ((x0, y0, z0),))
    if x1 != l.W - 1 or z1 != l.D - 1:
        erros.append("caixa %dx%d não bate com o lote declarado %dx%d" % (x1 + 1, z1 + 1, l.W, l.D))
    if l.W > LIM_W or l.D > LIM_D or l.altura() > LIM_H:
        erros.append("tamanho %dx%dx%d acima do limite %dx%dx%d" % (l.W, l.altura(), l.D, LIM_W, LIM_H, LIM_D))
    for (x, y, z) in l.blocos:
        if not (0 <= x < l.W and 0 <= z < l.D and 0 <= y):
            erros.append("bloco fora do lote em %s" % ((x, y, z),))
            break
    # auditoria de IDs/estados/apoio/portas/…
    for cod, pos, det in auditar(l, ignorar=ignorar_auditoria):
        erros.append("%s em %s (%s)" % (cod, pos, det))
    # placa
    if "placa" not in l.pontos:
        erros.append("sem placa de identificação")
    else:
        px, py, pz = l.pontos["placa"]
        b = l.blocos.get((px, py, pz))
        if pz != 0:
            erros.append("a placa deve ficar na borda norte (z=0); está em z=%d" % pz)
        if _n(b) != "standing_sign" or _e(b).get("ground_sign_direction") != 8:
            erros.append("a placa deve ser standing_sign virada para o norte (ground_sign_direction=8)")
        if _n(l.blocos.get((px, py - 1, pz))) == "air":
            erros.append("placa sem apoio")
        ent = l.ents.get((px, py, pz))
        if not ent:
            erros.append("placa sem entidade de bloco (texto)")
        else:
            linhas = ent["FrontText"]["Text"].split("\n")
            if linhas[0] != spec.id:
                erros.append("primeira linha da placa deve ser o identificador %s" % spec.id)
            erros += ["placa: " + t for t in problemas_placa(linhas)]
    for pos in l.ents:
        if pos not in l.blocos:
            erros.append("entidade de bloco em posição vazia %s" % (pos,))
    # peças soltas
    for tam, caixa, ex in l.pecas_soltas():
        erros.append("PEÇA SOLTA de %d bloco(s) em %s (ex.: %s)" % (tam, caixa, ex))
    # camas de verdade proibidas (sem entidade)
    if any(_n(b) == "bed" for b in l.blocos.values()):
        erros.append("bloco 'bed' proibido (use cama simulada)")
    # folhas precisam ser persistentes para não decair
    for p, b in l.blocos.items():
        if _n(b).endswith("leaves") and not _e(b).get("persistent_bit"):
            erros.append("folha sem persistent_bit em %s" % (p,))
            break
    # acesso interno
    if com_acesso and l.salas:
        if "entrada" not in l.pontos:
            erros.append("edificação com salas mas sem ponto 'entrada'")
        else:
            ex, ey, ez = l.pontos["entrada"]
            partida = (ex, ey, ez - 1)
            alvos = {(sx1 + (sx2 - sx1) // 2, y, sz1 + (sz2 - sz1) // 2) for (_, sx1, sz1, sx2, sz2, y) in l.salas}
            # alvo = qualquer célula livre da sala (tenta várias)
            nao = []
            _, visto = acessibilidade(l, partida, set())
            for (nome, sx1, sz1, sx2, sz2, y) in l.salas:
                if not any((x, y, z) in visto for x in range(sx1, sx2 + 1) for z in range(sz1, sz2 + 1)):
                    nao.append(nome)
            if nao:
                erros.append("salas inacessíveis a partir da entrada: %s" % ", ".join(nao))
        # luz em cada sala
        for (nome, sx1, sz1, sx2, sz2, y) in l.salas:
            tem = any(any(k in _n(l.blocos.get((x, yy, z))) for k in ("lantern", "torch", "candle", "campfire", "glowstone", "sea_lantern", "light_block", "shroomlight", "froglight"))
                      for x in range(sx1, sx2 + 1) for z in range(sz1, sz2 + 1) for yy in range(y, y + 5))
            if not tem:
                avisos.append("sala %s sem fonte de luz" % nome)
    return erros, avisos


def metricas(l):
    cont = collections.Counter(_n(b) for p, b in l.blocos.items() if p[1] >= 1)
    total = sum(cont.values())
    return {"blocos": total, "paleta": len({(_n(b), tuple(sorted(_e(b).items()))) for b in l.blocos.values()}),
            "principais": [(n, c) for n, c in cont.most_common(8)]}
