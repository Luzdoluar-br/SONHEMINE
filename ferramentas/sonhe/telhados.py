"""Telhados: duas águas (íngreme e suave), quatro águas, uma água (shed) e laje plana com platibanda.

Convenção: x1..x2 / z1..z2 são as bordas EXTERNAS das paredes; `y` é a última camada de parede (a do forro).
A primeira fileira de telhas (beiral) fica em y; sobre a parede a telha começa em y+1.
"""
from .nucleo import L, O, S, N, esc, laj, B


def _P(l, eixo, u, v, y, b):
    if eixo == "x":
        l.ponto(u, y, v, b)
    else:
        l.ponto(v, y, u, b)


def duas_aguas(l, x1, z1, x2, z2, y, eixo, t, empena, beiral=1, ponta=0, cumeeira=None, base_empena=None):
    """Telhado de duas águas, inclinação 1:1. `eixo` = direção da cumeeira ('x' ou 'z'). Devolve a altura da cumeeira (y absoluto)."""
    u1, u2, v1, v2 = (x1, x2, z1, z2) if eixo == "x" else (z1, z2, x1, x2)
    va, vb, ua, ub = v1 - beiral, v2 + beiral, u1 - ponta, u2 + ponta
    pos, neg = (S, N) if eixo == "x" else (L, O)
    cume = cumeeira or laj(t["laj"])
    i = 0
    while va + i <= vb - i:
        for u in range(ua, ub + 1):
            if va + i == vb - i:
                _P(l, eixo, u, va + i, y + i, cume)
            else:
                _P(l, eixo, u, va + i, y + i, esc(t["esc"], pos))
                _P(l, eixo, u, vb - i, y + i, esc(t["esc"], neg))
        if i >= 1:
            for u in (u1, u2):
                for v in range(va + i + 1, vb - i):
                    _P(l, eixo, u, v, y + i, empena)
        i += 1
    return y + i - 1


def suave(l, x1, z1, x2, z2, y, eixo, t, empena, beiral=1, ponta=0):
    """Duas águas de inclinação 1:2 (sobe um bloco a cada duas colunas): escada, depois laje sobre enchimento."""
    u1, u2, v1, v2 = (x1, x2, z1, z2) if eixo == "x" else (z1, z2, x1, x2)
    va, vb, ua, ub = v1 - beiral, v2 + beiral, u1 - ponta, u2 + ponta
    pos, neg = (S, N) if eixo == "x" else (L, O)
    enc = t["cheio"]
    topo = {}
    i = 0
    while va + i <= vb - i:
        for u in range(ua, ub + 1):
            for (v, d) in ((va + i, pos), (vb - i, neg)):
                if va + i == vb - i and d == neg:
                    continue
                k = i // 2
                if i % 2 == 0:
                    if va + i == vb - i:
                        _P(l, eixo, u, v, y + k, laj(t["laj"]))
                    else:
                        _P(l, eixo, u, v, y + k, esc(t["esc"], d))
                    topo[v] = y + k
                else:
                    _P(l, eixo, u, v, y + k, enc)
                    _P(l, eixo, u, v, y + k + 1, laj(t["laj"]))
                    topo[v] = y + k
        i += 1
    for v in range(v1, v2 + 1):
        for u in (u1, u2):
            for yy in range(y + 1, topo.get(v, y + 1)):
                _P(l, eixo, u, v, yy, empena)
    return y + (vb - va) // 4 + 1


def quatro_aguas(l, x1, z1, x2, z2, y, t, beiral=1, linhas=99, cume=None):
    """Telhado de quatro águas (pirâmide truncada de escadas)."""
    xa, xb, za, zb = x1 - beiral, x2 + beiral, z1 - beiral, z2 + beiral
    i = 0
    while xa + i <= xb - i and za + i <= zb - i and i < linhas:
        yy = y + i
        for x in range(xa + i, xb - i + 1):
            if za + i < zb - i:
                l.ponto(x, yy, za + i, esc(t["esc"], S))
                l.ponto(x, yy, zb - i, esc(t["esc"], N))
            else:
                l.ponto(x, yy, za + i, cume or laj(t["laj"]))
        for z in range(za + i + 1, zb - i):
            if xa + i < xb - i:
                l.ponto(xa + i, yy, z, esc(t["esc"], L))
                l.ponto(xb - i, yy, z, esc(t["esc"], O))
            else:
                l.ponto(xa + i, yy, z, cume or laj(t["laj"]))
        i += 1
    return y + i - 1


def uma_agua(l, x1, z1, x2, z2, y, sobe, t, empena, beiral=1, linhas=None):
    """Telhado de uma água. `sobe` = direção para onde o telhado sobe (N/S/L/O). Fecha as laterais e a parede alta com `empena`."""
    eixo = "x" if sobe in (N, S) else "z"
    u1, u2, v1, v2 = (x1, x2, z1, z2) if eixo == "x" else (z1, z2, x1, x2)
    sinal = 1 if sobe in (S, L) else -1
    va, vb = v1 - beiral, v2 + beiral
    n = vb - va + 1
    linhas = min(linhas or n, n)
    for k in range(linhas):
        v = va + k if sinal == 1 else vb - k
        for u in range(u1 - beiral, u2 + beiral + 1):
            _P(l, eixo, u, v, y + k, esc(t["esc"], sobe))
        for u in (u1, u2):
            for yy in range(y + 1, y + k):
                if v1 <= v <= v2:
                    _P(l, eixo, u, v, yy, empena)
    return y + linhas - 1


def plano(l, x1, z1, x2, z2, y, trim, parapeito=1, tampa=None, beiral=0):
    """Cobertura plana: forro em y, platibanda de `parapeito` blocos e tampa de laje sobre ela."""
    if beiral:
        for x in range(x1 - beiral, x2 + beiral + 1):
            for z in range(z1 - beiral, z2 + beiral + 1):
                if not (x1 <= x <= x2 and z1 <= z <= z2):
                    l.ponto(x, y, z, laj(tampa) if tampa else B(trim))
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if x in (x1, x2) or z in (z1, z2):
                for k in range(1, parapeito + 1):
                    l.ponto(x, y + k, z, B(trim))
                if tampa:
                    l.ponto(x, y + parapeito + 1, z, laj(tampa))
    return y + parapeito + (1 if tampa else 0)
