"""
Confere os packs do jogo (ADDONS/) sem abrir o Minecraft: manifests, UUIDs, dependências entre packs, sintaxe do
JavaScript (node --check), segredo só como placeholder e as funções de defesa do pack da ponte rodando de verdade em node.

  python -I ferramentas/testes_addons.py

Isto NÃO prova que os packs funcionam no jogo: prova que não estão quebrados na leitura e que as defesas fazem o que dizem.
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ADDONS = RAIZ / "ADDONS"
PLACEHOLDER_SEGREDO = "COLE_AQUI_O_MESMO_VALOR_DA_VARIAVEL_BRIDGE_SECRET_DO_RAILWAY"
UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")

erros: list[str] = []


def checar(cond: bool, msg: str):
    if not cond:
        erros.append(msg)


def manifests():
    achados = {}
    for m in sorted(ADDONS.glob("*/manifest.json")):
        try:
            achados[m.parent.name] = json.loads(m.read_text(encoding="utf-8"))
        except ValueError as e:
            erros.append(f"{m.parent.name}: manifest.json inválido ({e})")
    return achados


def conferir_manifests(todos: dict):
    vistos: dict[str, str] = {}
    for nome, man in todos.items():
        ids = [man["header"]["uuid"]] + [m["uuid"] for m in man.get("modules", [])]
        for u in ids:
            checar(bool(UUID.match(u)), f"{nome}: UUID mal formado ({u})")
            checar(u not in vistos, f"{nome}: UUID repetido, também em {vistos.get(u)} ({u})")
            vistos[u] = nome
        checar(len(man["header"].get("min_engine_version", [])) == 3, f"{nome}: falta min_engine_version")
    headers = {man["header"]["uuid"]: nome for nome, man in todos.items()}
    for nome, man in todos.items():
        for dep in man.get("dependencies", []):
            if "uuid" in dep:
                checar(dep["uuid"] in headers, f"{nome}: depende de um pack que não está em ADDONS/ ({dep['uuid']})")
        for mod in man.get("modules", []):
            if mod.get("type") == "script":
                checar((ADDONS / nome / mod["entry"]).exists(), f"{nome}: entrada de script ausente ({mod['entry']})")


def conferir_js():
    node = shutil.which("node")
    scripts = sorted(ADDONS.glob("*/scripts/*.js"))
    if not node:
        print("aviso: node não encontrado; sintaxe do JavaScript não conferida")
        return
    with tempfile.TemporaryDirectory() as t:
        for js in scripts:
            copia = Path(t) / f"{js.parent.parent.name}__{js.stem}.mjs"
            copia.write_text(js.read_text(encoding="utf-8"), encoding="utf-8")
            r = subprocess.run([node, "--check", str(copia)], capture_output=True, text=True)
            checar(r.returncode == 0, f"{js.relative_to(RAIZ)}: erro de sintaxe: {r.stderr.strip().splitlines()[:2]}")
    print(f"sintaxe: {len(scripts)} script(s) conferidos com node --check")


def conferir_segredo():
    for js in ADDONS.glob("*/scripts/*.js"):
        for ln, linha in enumerate(js.read_text(encoding="utf-8").splitlines(), 1):
            m = re.search(r'BRIDGE_SECRET\s*=\s*"([^"]*)"', linha)
            if m:
                checar(m.group(1) == PLACEHOLDER_SEGREDO, f"{js.relative_to(RAIZ)}:{ln}: BRIDGE_SECRET não é o placeholder (nunca commitar o valor real)")


def conferir_defesas():
    """Extrai limparTexto e as regras de validação do pack da ponte e roda de verdade em node."""
    node = shutil.which("node")
    if not node:
        return
    src = (ADDONS / "SonheBridge_BP" / "scripts" / "main.js").read_text(encoding="utf-8")
    bloco = re.search(r"const REGEX_NOME_JOGADOR.*?\nfunction definirScorePorNome", src, re.S)
    checar(bloco is not None, "SonheBridge_BP: bloco de validação (REGEX_NOME_JOGADOR/limparTexto) não encontrado")
    if not bloco:
        return
    codigo = bloco.group(0).rsplit("function definirScorePorNome", 1)[0]
    teste = codigo + r"""
const falhas = [];
const igual = (a, b, m) => { if (a !== b) falhas.push(m + ": " + JSON.stringify(a)); };
igual(limparTexto("§cvermelho\n§kx"), "cvermelho kx", "tira § e quebra de linha");
igual(limparTexto("a‮b​c"), "abc", "tira inversão de leitura e largura zero");
igual(limparTexto("x".repeat(500), 400).length, 400, "limita o tamanho");
igual(limparTexto(null, 10), "", "null vira vazio");
for (const ok of ["Ana", "Joao Silva", "a_b-c.d", "X1"]) igual(REGEX_NOME_JOGADOR.test(ok), true, "aceita " + ok);
for (const mau of ['x" y', "a;b", "a\nb", "", "x".repeat(33), "@e", "a/b"]) igual(REGEX_NOME_JOGADOR.test(mau), false, "recusa " + JSON.stringify(mau));
console.log(JSON.stringify(falhas));
"""
    with tempfile.TemporaryDirectory() as t:
        arq = Path(t) / "defesas.mjs"
        arq.write_text(teste, encoding="utf-8")
        r = subprocess.run([node, str(arq)], capture_output=True, text=True)
    if r.returncode != 0:
        erros.append(f"defesas do pack da ponte: node falhou: {r.stderr.strip()[:200]}")
    else:
        falhas = json.loads(r.stdout.strip().splitlines()[-1])
        for f in falhas:
            erros.append(f"defesas do pack da ponte: {f}")
        print(f"defesas do pack da ponte: {'ok' if not falhas else str(len(falhas)) + ' falha(s)'}")


def main() -> int:
    todos = manifests()
    print(f"packs: {len(todos)} ({', '.join(todos)})")
    conferir_manifests(todos)
    conferir_js()
    conferir_segredo()
    conferir_defesas()
    for e in erros:
        print("ERRO:", e)
    print("RESULTADO:", "tudo certo" if not erros else f"{len(erros)} problema(s)")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
