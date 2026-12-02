#!/usr/bin/env python
"""Gera os documentos derivados das estruturas: CATALOGO_GERAL.md e CATALOGO_AUDITORIA.csv (planilha de auditoria).
  python -I ferramentas/docs.py
"""
import csv
import json
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path.insert(0, str(AQUI))

from sonhe import registro                        # noqa: E402

BASE = RAIZ / "SONHE_SUBURBIO"
ESTR = BASE / "ESTRUTURAS"
DOC = BASE / "DOCUMENTACAO"


def main():
    registro.carregar_todos()
    metas = {}
    for p in sorted(ESTR.glob("*/*.json")):
        m = json.loads(p.read_text(encoding="utf8"))
        metas[m["id"]] = m
    linhas = ["# Catálogo geral das estruturas — Subúrbio de SONHE\n",
              "Biblioteca de **%d estruturas** (meta: 300). Orientação oficial: **frente = NORTE**, origem no canto noroeste (ver `PADRAO_DE_ORIENTACAO.md`). "
              "Cada estrutura tem ficha técnica (`.md`), metadados (`.json`) e o arquivo `.mcstructure` na pasta da categoria. Estado de auditoria inicial de todas: **PENDENTE**.\n" % len(metas),
              "| Categoria | Pasta | Quantidade |\n|---|---|---|"]
    for pre, (pasta, nome, n) in registro.CATEGORIAS.items():
        q = sum(1 for k in metas if k.startswith(pre + "_"))
        linhas.append("| %s | `ESTRUTURAS/%s/` | %d / %d |" % (nome, pasta, q, n))
    for pre, (pasta, nome, n) in registro.CATEGORIAS.items():
        linhas.append("\n## %s\n\n| ID | Nome | Subcategoria | Uso | Tamanho (x×y×z) | Estr. | Ficha |\n|---|---|---|---|---|---|---|" % nome)
        for k in sorted(x for x in metas if x.startswith(pre + "_")):
            m = metas[k]
            t = m["tamanho"]
            linhas.append("| %s | %s | %s | %s | %d×%d×%d | %d | [ficha](../ESTRUTURAS/%s/%s.md) |" % (
                k, m["nome"], m["subcategoria"], m["uso"], t["x"], t["y"], t["z"], m["estranheza"], m["pasta"], k))
    (DOC / "CATALOGO_GERAL.md").write_text("\n".join(linhas) + "\n", encoding="utf8")
    with open(DOC / "CATALOGO_AUDITORIA.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";", quoting=csv.QUOTE_MINIMAL)
        w.writerow(["Identificador", "Nome", "Categoria", "Estado da auditoria", "Problemas encontrados", "Modificações necessárias", "Observações", "Versão da estrutura"])
        for k in sorted(metas, key=lambda x: (list(registro.CATEGORIAS).index(x.split("_")[0]), x)):
            m = metas[k]
            w.writerow([k, m["nome"], m["categoria"], m["auditoria"]["estado"], "", "", "", m["versao"]])
    print("CATALOGO_GERAL.md e CATALOGO_AUDITORIA.csv: %d estruturas" % len(metas))


if __name__ == "__main__":
    main()
