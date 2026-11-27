#!/usr/bin/env python
"""Gera as estruturas do Subúrbio de SONHE.

  python -I ferramentas/gerar.py HOUSE_001 HOUSE_002        # só essas
  python -I ferramentas/gerar.py --cat HOUSE                # uma categoria
  python -I ferramentas/gerar.py --all                      # as 300
  python -I ferramentas/gerar.py HOUSE_001 --fotos          # + vistas renderizadas em _render/
  python -I ferramentas/gerar.py --cat HOUSE --seco         # valida sem gravar arquivos

Cada estrutura vira ESTRUTURAS/<categoria>/<ID>.mcstructure + <ID>.json + <ID>.md.
"""
import pathlib
import sys
import time

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path.insert(0, str(AQUI))

from sonhe import registro, validar, ficha                       # noqa: E402
from sonhe.nucleo import Lote                                    # noqa: E402
from construcao.exportar import gravar                           # noqa: E402

DESTINO = RAIZ / "SONHE_SUBURBIO" / "ESTRUTURAS"


def construir(spec):
    """Cria o Lote, roda o construtor, coloca a placa, finaliza. Devolve o Lote."""
    l = Lote(spec.id, spec.W, spec.D, spec.semente)
    l.placa_x = 1
    l.texto_placa = []
    spec.fn(l)
    linhas = [spec.id] + [t for t in spec.placa if t]
    l.placa(l.placa_x, linhas)
    l.finalizar()
    return l


def gerar(spec, gravar_arquivos=True):
    l = construir(spec)
    erros, avisos = validar.validar(l, spec)
    m = validar.metricas(l)
    h = validar.hash_estrutura(l)
    pos = l.pontos["placa"]
    res = {"id": spec.id, "erros": erros, "avisos": avisos, "metricas": m, "hash": h, "lote": l}
    if gravar_arquivos and not erros:
        pasta = DESTINO / spec.pasta
        pasta.mkdir(parents=True, exist_ok=True)
        gravar(l, str(pasta / (spec.id + ".mcstructure")), l.ents)
        (pasta / (spec.id + ".json")).write_text(ficha.json_txt(ficha.meta_json(spec, l, m, h, pos)), encoding="utf8")
        (pasta / (spec.id + ".md")).write_text(ficha.ficha_md(spec, l, m, erros, avisos, pos), encoding="utf8")
    return res


def main(argv):
    registro.carregar_todos()
    ids = [a for a in argv if not a.startswith("--")]
    seco = "--seco" in argv
    fotos = "--fotos" in argv
    if "--all" in argv:
        ids = sorted(registro.ESTRUTURAS)
    elif "--cat" in argv:
        pre = argv[argv.index("--cat") + 1]
        ids = sorted(k for k in registro.ESTRUTURAS if k.startswith(pre + "_"))
        ids = [i for i in ids if i != pre]
    ids = [i for i in ids if i in registro.ESTRUTURAS]
    ruins = 0
    hashes = {}
    t0 = time.time()
    for i in ids:
        spec = registro.ESTRUTURAS[i]
        try:
            r = gerar(spec, not seco)
        except Exception as e:                                      # noqa: BLE001
            import traceback
            traceback.print_exc()
            print("%-10s FALHOU: %r" % (i, e))
            ruins += 1
            continue
        status = "OK " if not r["erros"] else "ERRO"
        print("%-10s %s %dx%dx%d  blocos=%-6d  %s" % (i, status, spec.W, r["lote"].altura(), spec.D, r["metricas"]["blocos"], spec.nome))
        for e in r["erros"][:12]:
            print("            ERRO:", e)
        for a in r["avisos"][:6]:
            print("            aviso:", a)
        ruins += bool(r["erros"])
        if r["hash"] in hashes:
            print("            ERRO: idêntica a", hashes[r["hash"]])
            ruins += 1
        hashes[r["hash"]] = i
        if fotos:
            from fotos import tirar
            tirar(r["lote"], RAIZ / "_render" / i)
    print("\n%d estruturas, %d com problema, %.1fs" % (len(ids), ruins, time.time() - t0))
    return 1 if ruins else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
