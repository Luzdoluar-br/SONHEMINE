"""
Monta os packs do jogo (ADDONS/) em .mcpack e num .mcaddon único. Python puro, sem rede.

  python -I ferramentas/build_packs.py                 # ENTREGAS/: com os placeholders (SEM segredo), pode ir pro git
  python -I ferramentas/build_packs.py --personalizar  # _saida/jogo/: injeta BRIDGE_URL e BRIDGE_SECRET do AMBIENTE

A variante --personalizar existe para o dono NÃO precisar editar JavaScript à mão nem deixar o segredo em arquivo
solto: defina BRIDGE_URL e BRIDGE_SECRET na sessão do terminal, rode o comando e instale o que sair em _saida/jogo/.
_saida/ está no .gitignore. O segredo nunca é impresso e nunca entra em ENTREGAS/.
Os zips são determinísticos (mesma data em todo arquivo): rodar de novo sem mudar nada gera arquivos idênticos.
"""

import argparse
import os
import re
import sys
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ADDONS = RAIZ / "ADDONS"
PLACEHOLDER_URL = "https://SEU-APP.up.railway.app"
PLACEHOLDER_SEGREDO = "COLE_AQUI_O_MESMO_VALOR_DA_VARIAVEL_BRIDGE_SECRET_DO_RAILWAY"
ARQUIVOS_COM_PONTE = ("SonheBridge_BP/scripts/main.js", "SonheMenu_BP/scripts/auction.js")
DATA_FIXA = (2026, 12, 2, 0, 0, 0)


def packs() -> list[Path]:
    return sorted(p for p in ADDONS.iterdir() if p.is_dir() and (p / "manifest.json").exists())


def conteudo(pack: Path, arquivo: Path, personalizar: dict | None) -> bytes:
    dados = arquivo.read_bytes()
    if personalizar and arquivo.suffix == ".js":
        rel = arquivo.relative_to(ADDONS).as_posix()
        if rel in ARQUIVOS_COM_PONTE:
            texto = dados.decode("utf-8")
            texto = texto.replace(PLACEHOLDER_URL, personalizar["url"]).replace(PLACEHOLDER_SEGREDO, personalizar["segredo"])
            dados = texto.encode("utf-8")
    return dados


def escrever_zip(destino: Path, pastas: list[Path], raiz_dentro: bool, personalizar: dict | None):
    """raiz_dentro=False: manifest.json na raiz do zip (.mcpack). True: uma pasta por pack dentro do zip (.mcaddon)."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        for pack in pastas:
            for arq in sorted(pack.rglob("*")):
                if arq.is_file() and "node_modules" not in arq.parts and arq.suffix != ".pyc":
                    nome = arq.relative_to(ADDONS if raiz_dentro else pack).as_posix()
                    info = zipfile.ZipInfo(nome, DATA_FIXA)
                    info.compress_type = zipfile.ZIP_DEFLATED
                    info.external_attr = 0o644 << 16
                    z.writestr(info, conteudo(pack, arq, personalizar))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--personalizar", action="store_true", help="usa BRIDGE_URL e BRIDGE_SECRET do ambiente; grava em _saida/jogo/")
    args = ap.parse_args()

    personalizar = None
    if args.personalizar:
        url, segredo = os.environ.get("BRIDGE_URL", "").strip().rstrip("/"), os.environ.get("BRIDGE_SECRET", "").strip()
        if not re.fullmatch(r"https://[A-Za-z0-9.-]+(:\d+)?", url):
            print("Defina BRIDGE_URL (https://seu-app.up.railway.app, sem barra no fim) no ambiente.", file=sys.stderr)
            return 2
        if len(segredo) < 16 or segredo == PLACEHOLDER_SEGREDO:
            print("Defina BRIDGE_SECRET (o mesmo valor do Railway, com pelo menos 16 caracteres) no ambiente.", file=sys.stderr)
            return 2
        personalizar = {"url": url, "segredo": segredo}
        saida = RAIZ / "_saida" / "jogo"
    else:
        saida = RAIZ / "ENTREGAS"

    todos = packs()
    if not todos:
        print("Nenhum pack em ADDONS/.", file=sys.stderr)
        return 1
    for pack in todos:
        escrever_zip(saida / f"{pack.name}.mcpack", [pack], False, personalizar)
        print(f"ok  {pack.name}.mcpack")
    escrever_zip(saida / "SONHE_JOGO.mcaddon", todos, True, personalizar)
    print(f"ok  SONHE_JOGO.mcaddon ({len(todos)} packs) em {saida.relative_to(RAIZ)}")
    if personalizar:
        print("Personalizado com o ambiente. Esta pasta NÃO vai para o git (.gitignore).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
