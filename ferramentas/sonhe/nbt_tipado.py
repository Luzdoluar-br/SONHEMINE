"""Leitor/escritor NBT little-endian que PRESERVA o tipo de cada tag (Byte/Short/Int/Long/Float/Double/String/List/Compound).
Usado para montar o level.dat do mundo da galeria a partir de um modelo com os tipos exatos que o jogo grava."""
import struct

from construcao.exportar import Byte, Short, Int, Long, Float


class Double(float):
    pass


class ListaT(list):
    """Lista NBT com tipo de elemento explícito."""
    def __init__(self, tipo, itens=()):
        super().__init__(itens)
        self.tipo = tipo


def _s(b, i):
    n = struct.unpack("<H", b[i:i + 2])[0]
    return b[i + 2:i + 2 + n].decode("utf-8"), i + 2 + n


def ler(b, i, tag):
    if tag == 1:
        return Byte(struct.unpack("<b", b[i:i + 1])[0]), i + 1
    if tag == 2:
        return Short(struct.unpack("<h", b[i:i + 2])[0]), i + 2
    if tag == 3:
        return Int(struct.unpack("<i", b[i:i + 4])[0]), i + 4
    if tag == 4:
        return Long(struct.unpack("<q", b[i:i + 8])[0]), i + 8
    if tag == 5:
        return Float(struct.unpack("<f", b[i:i + 4])[0]), i + 4
    if tag == 6:
        return Double(struct.unpack("<d", b[i:i + 8])[0]), i + 8
    if tag == 8:
        return _s(b, i)
    if tag == 9:
        t = b[i]
        n = struct.unpack("<i", b[i + 1:i + 5])[0]
        i += 5
        r = ListaT(t)
        for _ in range(n):
            v, i = ler(b, i, t)
            r.append(v)
        return r, i
    if tag == 10:
        r = {}
        while True:
            t = b[i]
            i += 1
            if t == 0:
                return r, i
            nome, i = _s(b, i)
            r[nome], i = ler(b, i, t)
    raise ValueError("tag %d" % tag)


def tipo(v):
    if isinstance(v, Byte) or isinstance(v, bool):
        return 1
    if isinstance(v, Short):
        return 2
    if isinstance(v, Long):
        return 4
    if isinstance(v, Float):
        return 5
    if isinstance(v, Double):
        return 6
    if isinstance(v, Int):
        return 3
    if isinstance(v, int):
        raise TypeError("inteiro sem tipo explícito: %r" % v)
    if isinstance(v, float):
        raise TypeError("float sem tipo explícito: %r" % v)
    if isinstance(v, str):
        return 8
    if isinstance(v, dict):
        return 10
    if isinstance(v, list):
        return 9
    raise TypeError(type(v))


def _nome(t):
    b = t.encode("utf-8")
    return struct.pack("<H", len(b)) + b


def payload(v):
    t = tipo(v)
    if t == 1:
        return struct.pack("<b", int(v))
    if t == 2:
        return struct.pack("<h", int(v))
    if t == 3:
        return struct.pack("<i", int(v))
    if t == 4:
        return struct.pack("<q", int(v))
    if t == 5:
        return struct.pack("<f", float(v))
    if t == 6:
        return struct.pack("<d", float(v))
    if t == 8:
        return _nome(v)
    if t == 10:
        return b"".join(bytes([tipo(x)]) + _nome(k) + payload(x) for k, x in v.items()) + b"\x00"
    if t == 9:
        te = v.tipo if isinstance(v, ListaT) else (tipo(v[0]) if v else 0)
        return bytes([te]) + struct.pack("<i", len(v)) + b"".join(payload(x) for x in v)
    raise TypeError(t)


def ler_leveldat(caminho):
    b = open(caminho, "rb").read()
    versao, comp = struct.unpack("<ii", b[:8])
    n = struct.unpack("<H", b[9:11])[0]
    raiz, _ = ler(b, 11 + n, b[8])
    return versao, raiz


def bytes_leveldat(raiz, versao=10):
    corpo = bytes([10]) + _nome("") + payload(raiz)
    return struct.pack("<ii", versao, len(corpo)) + corpo
