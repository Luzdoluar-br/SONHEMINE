"""Cria um banco LevelDB vazio e válido (como o que a própria biblioteca LevelDB cria em `DB::Open` com `create_if_missing`):
`CURRENT` apontando para `MANIFEST-000001`, cujo único registro é um VersionEdit com o comparador, log=0, próximo arquivo=2, última sequência=0.
Usado para o `db/` do mundo da galeria (sem chunks: o jogo gera o mundo plano ao carregar)."""
import pathlib
import struct


def _crc32c_tabela():
    t = []
    for i in range(256):
        c = i
        for _ in range(8):
            c = (c >> 1) ^ 0x82F63B78 if c & 1 else c >> 1
        t.append(c)
    return t


_T = _crc32c_tabela()


def crc32c(dados, crc=0):
    c = crc ^ 0xFFFFFFFF
    for b in dados:
        c = _T[(c ^ b) & 0xFF] ^ (c >> 8)
    return c ^ 0xFFFFFFFF


def mascarar(crc):
    return (((crc >> 15) | (crc << 17)) + 0xA282EAD8) & 0xFFFFFFFF


def varint(n):
    out = bytearray()
    while n >= 0x80:
        out.append((n & 0x7F) | 0x80)
        n >>= 7
    out.append(n)
    return bytes(out)


def registro_log(dados, tipo=1):
    """Registro do formato de log do LevelDB: checksum(4) + tamanho(2) + tipo(1) + dados."""
    crc = mascarar(crc32c(bytes([tipo]) + dados))
    return struct.pack("<IHB", crc, len(dados), tipo) + dados


def version_edit_inicial():
    comparador = b"leveldb.BytewiseComparator"
    return (varint(1) + varint(len(comparador)) + comparador     # kComparator
            + varint(2) + varint(0)                              # kLogNumber
            + varint(3) + varint(2)                              # kNextFileNumber
            + varint(4) + varint(0))                             # kLastSequence


def criar(pasta):
    pasta = pathlib.Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "MANIFEST-000001").write_bytes(registro_log(version_edit_inicial()))
    (pasta / "CURRENT").write_bytes(b"MANIFEST-000001\n")
    return pasta
