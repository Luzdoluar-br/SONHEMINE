#!/usr/bin/env python
"""Renderiza vistas de conferência de uma estrutura.  python -I ferramentas/ver.py HOUSE_001 [frente ne so topo c0 c1 o:x,y,z,direcao]
   ou folhas de contato: python -I ferramentas/ver.py --folha HOUSE_001 HOUSE_002 ...   |   --folha HOUSE
sol = render real (Creator Tools) ao pôr do sol; noite = o mesmo de noite (mostra como a luz da peça funciona). ~45 s cada.
cN = planta do andar N (c0 = térreo, c1 = 2º andar): corta acima do pé-direito do andar."""
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import fotos                      # noqa: E402
import gerar                      # noqa: E402
from sonhe import registro        # noqa: E402


def folhas(ids, por_folha=6):
    """--folha ID ID ...   ou   --folha PREFIXO (ex.: HOUSE) : folhas de contato de 6 estruturas em _render/folhas/."""
    if len(ids) == 1 and ids[0] in {k.split("_")[0] for k in registro.ESTRUTURAS}:
        ids = sorted(k for k in registro.ESTRUTURAS if k.startswith(ids[0] + "_"))
    saida = []
    for i in range(0, len(ids), por_folha):
        lote = ids[i:i + por_folha]
        itens = [(k, gerar.construir(registro.ESTRUTURAS[k])) for k in lote]
        nome = "%s__%s.png" % (lote[0], lote[-1])
        saida.append(fotos.folha(itens, AQUI.parent / "_render" / "folhas" / nome))
        print(saida[-1])
    return saida


def main(argv):
    registro.carregar_todos()
    if argv and argv[0] == "--folha":
        return folhas(argv[1:])
    ident = argv[0]
    vistas = argv[1:] or ["frente", "ne", "so"]
    spec = registro.ESTRUTURAS[ident]
    l = gerar.construir(spec)
    pasta = AQUI.parent / "_render" / ident
    for v in vistas:
        if v in ("frente", "ne", "so", "topo"):
            print(fotos.tirar(l, pasta, (v,))[0])
        elif v in ("sol", "noite"):             # render real do Creator Tools: pôr do sol (luz de fim de tarde) ou noite
            r = l.construir(pasta / v, visao="three-quarter", ambiente="plains", hora="sunset" if v == "sol" else "night")
            print(r.get("png") or r)
        elif v.startswith("c") and v[1:].isdigit():
            n = int(v[1:])
            print(fotos.corte(l, pasta, 1 + 4 * n + 3, nome="corte%d" % n))
        elif v.startswith("o:"):                 # o:x,y,z,direcao  (primeira pessoa)
            x, y, z, d = v[2:].split(",")
            print(fotos.olhar(l, pasta, (int(x), int(y), int(z)), d if not d.isdigit() else int(d), nome="olhos_%s_%s_%s_%s" % (x, y, z, d)))


if __name__ == "__main__":
    main(sys.argv[1:])
