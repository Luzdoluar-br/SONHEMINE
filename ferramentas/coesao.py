"""
Conferência de COESÃO do projeto SONHE, offline e sem rede. Procura contradições entre as partes:

  1. PLANO dos 300 (SONHE_SUBURBIO/DOCUMENTACAO/PLANO_300.md) × registro das estruturas (contagem, sequência, estranheza, lotes)
  2. Estruturas gravadas em disco × registro × catálogo × dados do site (se ../SITESONHE existir)
  3. Comandos do bot (lidos do código) × dados do site × texto do guia em PDF
  4. Variáveis de ambiente lidas pelo bot × documentadas em bot/.env.example
  5. Packs do jogo (ADDONS/): manifests, UUIDs, JavaScript e segredo só como placeholder (via testes_addons.py)
  6. Varredura de SEGREDOS (chaves, tokens) nos arquivos versionados e dentro dos .mcpack/.mcaddon de ENTREGAS/

  python -X utf8 -I ferramentas/coesao.py          # relatório
  python -X utf8 -I ferramentas/coesao.py --json   # relatório em JSON (uma linha por seção)

Sai com código 1 se houver ERRO. AVISO não derruba: são diferenças a decidir (ex.: peça planejada para o lote 2 que já existe).
Isto confere texto e dados. Não prova que algo funciona no Minecraft ou no Discord.
"""

import ast
import collections
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FERR = RAIZ / "ferramentas"
PLANO = RAIZ / "SONHE_SUBURBIO" / "DOCUMENTACAO" / "PLANO_300.md"
SITE = RAIZ.parent / "SITESONHE"
sys.path.insert(0, str(FERR))

erros: list[str] = []
avisos: list[str] = []
infos: list[str] = []


def erro(msg):
    erros.append(msg)


def aviso(msg):
    avisos.append(msg)


def info(msg):
    infos.append(msg)


# ------------------------------------------------------------------------------------------------------------------------ 1. plano × registro
LINHA = re.compile(r"^\|\s*([A-Z]+_\d{3})\s*\|(.*)\|\s*(\d)\s*\|\s*(\d+)\s*\|\s*$")


def ler_plano():
    linhas = {}
    for ln in PLANO.read_text(encoding="utf-8").splitlines():
        m = LINHA.match(ln)
        if m:
            ident = m.group(1)
            if ident in linhas:
                erro(f"plano: {ident} aparece duas vezes")
            linhas[ident] = {"e": int(m.group(3)), "lote": int(m.group(4))}
    return linhas


def conferir_plano(registro, plano):
    total = registro.TOTAL
    if len(plano) != total:
        erro(f"plano: {len(plano)} linhas, deveriam ser {total}")
    for pre, (_, nome, n) in registro.CATEGORIAS.items():
        achados = sorted(k for k in plano if k.startswith(pre + "_"))
        esperados = [f"{pre}_{i:03d}" for i in range(1, n + 1)]
        if achados != esperados:
            faltam = [e for e in esperados if e not in plano]
            sobram = [a for a in achados if a not in esperados]
            erro(f"plano: {nome} tem {len(achados)} de {n} (faltam {faltam[:5]}, sobram {sobram[:5]})")
    cont = collections.Counter(v["e"] for v in plano.values())
    t = max(1, len(plano))
    pct = {k: 100 * cont.get(k, 0) / t for k in range(4)}
    info("estranheza no plano: " + ", ".join(f"nível {k}: {cont.get(k, 0)} ({pct[k]:.0f}%)" for k in range(4)))
    limites = {0: (63, 72), 1: (17, 24), 2: (3, 8)}
    for k, (lo, hi) in limites.items():
        if not lo <= pct[k] <= hi:
            erro(f"plano: nível {k} de estranheza em {pct[k]:.1f}% (faixa {lo}-{hi}%)")
    for ident, v in plano.items():
        if v["e"] > 3:
            erro(f"plano: {ident} com estranheza {v['e']} (máx 3)")
        if v["e"] == 3 and not ident.startswith("SPEC_"):
            erro(f"plano: {ident} com estranheza 3 fora de SPEC")
    if pct[3] > 4:
        erro(f"plano: nível 3 em {pct[3]:.1f}% (máx 4%)")

    existentes = set(registro.ESTRUTURAS)
    for ident, v in plano.items():
        if v["lote"] == 0 and ident not in existentes:
            erro(f"plano: {ident} marcada como já construída (lote 0), mas não está no registro")
        if v["lote"] != 0 and ident in existentes:
            aviso(f"plano: {ident} já existe no registro mas o plano diz lote {v['lote']} (marque lote 0)")
        if ident in existentes and registro.ESTRUTURAS[ident].estranheza != v["e"]:
            aviso(f"plano: {ident} tem estranheza {v['e']} no plano e {registro.ESTRUTURAS[ident].estranheza} no código")
    for ident in sorted(existentes - set(plano)):
        erro(f"registro: {ident} não existe no plano")
    info(f"registro: {len(existentes)} de {total} estruturas escritas; plano cobre {len(plano)}")


# ------------------------------------------------------------------------------------------------------------------------ 2. disco × registro × site
def conferir_estruturas(registro):
    pasta = RAIZ / "SONHE_SUBURBIO" / "ESTRUTURAS"
    gravadas = {p.stem for p in pasta.glob("*/*.mcstructure")} if pasta.exists() else set()
    escritas = set(registro.ESTRUTURAS)
    for i in sorted(escritas - gravadas):
        aviso(f"estrutura {i} está no código mas não foi gerada em disco (rode gerar.py {i})")
    for i in sorted(gravadas - escritas):
        erro(f"estrutura {i} existe em disco mas não está no código")
    for i in sorted(gravadas):
        for ext in (".json", ".md"):
            if not list(pasta.glob(f"*/{i}{ext}")):
                erro(f"estrutura {i}: falta {i}{ext}")
    info(f"disco: {len(gravadas)} .mcstructure gravadas")

    geral = RAIZ / "SONHE_SUBURBIO" / "DOCUMENTACAO" / "CATALOGO_GERAL.md"
    if geral.exists():
        txt = geral.read_text(encoding="utf-8")
        for i in sorted(escritas):
            if i not in txt:
                aviso(f"CATALOGO_GERAL.md não menciona {i} (rode docs.py)")
    auditoria = RAIZ / "SONHE_SUBURBIO" / "DOCUMENTACAO" / "CATALOGO_AUDITORIA.csv"
    if auditoria.exists():
        ids = {ln.split(";")[0] for ln in auditoria.read_text(encoding="utf-8").splitlines()[1:] if ln.strip()}
        for i in sorted(escritas - ids):
            aviso(f"CATALOGO_AUDITORIA.csv não tem {i} (rode docs.py)")
    if SITE.exists():
        dados = SITE / "data" / "suburbio.json"
        if dados.exists():
            s = json.loads(dados.read_text(encoding="utf-8"))
            if s.get("meta") != registro.TOTAL:
                erro(f"site: meta do Subúrbio é {s.get('meta')}, deveria ser {registro.TOTAL}")
            if s.get("atual") != len(escritas):
                aviso(f"site: suburbio.json diz {s.get('atual')} estruturas, o código tem {len(escritas)} (rode tools/atualizar_dados.py no SITESONHE)")
    else:
        info("site: ../SITESONHE não encontrado; conferência com o site pulada")


# ------------------------------------------------------------------------------------------------------------------------ 3. comandos do bot
def _str(no):
    return no.value if isinstance(no, ast.Constant) and isinstance(no.value, str) else None


def comandos_do_bot():
    """Lê o código (AST) e devolve {'/comando': {'staff': bool, 'prefixo': bool}}. Grupos viram '/grupo sub'."""
    achados = {}
    for arq in sorted((RAIZ / "bot" / "cogs").glob("*.py")):
        arvore = ast.parse(arq.read_text(encoding="utf-8"))
        grupos = {}
        for no in ast.walk(arvore):
            if isinstance(no, ast.Assign) and isinstance(no.value, ast.Call) and getattr(no.value.func, "attr", "") == "Group":
                nome = next((_str(k.value) for k in no.value.keywords if k.arg == "name"), None)
                for alvo in no.targets:
                    if isinstance(alvo, ast.Name) and nome:
                        grupos[alvo.id] = nome
        for no in ast.walk(arvore):
            if not isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for dec in no.decorator_list:
                if not (isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute) and dec.func.attr == "command"):
                    continue
                nome = next((_str(k.value) for k in dec.keywords if k.arg == "name"), None) or no.name
                desc = next((_str(k.value) for k in dec.keywords if k.arg == "description"), "") or ""
                base = dec.func.value
                if isinstance(base, ast.Name) and base.id in grupos:
                    nome = f"{grupos[base.id]} {nome}"
                    pref = False
                else:
                    pref = isinstance(base, ast.Attribute) and getattr(base, "attr", "") == "commands" or (
                        isinstance(base, ast.Name) and base.id == "commands")
                achados[("!" if pref else "/") + nome] = {"staff": desc.startswith("[Staff]"), "prefixo": pref}
    return achados


def conferir_comandos():
    cmds = comandos_do_bot()
    slash = {k for k, v in cmds.items() if k.startswith("/")}
    info(f"bot: {len(slash)} comandos de barra, {len(cmds) - len(slash)} de prefixo")
    publicos = {k for k in slash if not cmds[k]["staff"]}
    if SITE.exists():
        arq = SITE / "data" / "madotsuki.json"
        if arq.exists():
            d = json.loads(arq.read_text(encoding="utf-8"))
            no_site = {c["comando"] for c in d["comandos"].get("publicos", [])}
            for c in sorted(publicos - no_site):
                aviso(f"site: comando público {c} existe no bot mas não está em data/madotsuki.json")
            for c in sorted(no_site - slash):
                erro(f"site: comando {c} aparece no site mas não existe no bot")
    guia = RAIZ / "docs" / "gerar_guia_sonhe.py"
    pdf = RAIZ / "docs" / "GUIA_SONHE.pdf"
    if guia.exists():
        txt = guia.read_text(encoding="utf-8")
        if "mapa_de_modulos" not in txt:
            aviso("guia: gerar_guia_sonhe.py não monta a tabela de comandos a partir do código; confira à mão")
        elif pdf.exists():
            mais_novo = max([p.stat().st_mtime for p in (RAIZ / "bot" / "cogs").glob("*.py")] + [guia.stat().st_mtime])
            if pdf.stat().st_mtime + 1 < mais_novo:
                aviso("guia: GUIA_SONHE.pdf é mais antigo que o código do bot ou o gerador (rode docs/gerar_guia_sonhe.py)")
        for velho in ("23 de 300", "não foram copiados", "Não construído", "Nem a pasta existe"):
            if velho in txt:
                erro(f"guia: texto desatualizado em gerar_guia_sonhe.py: «{velho}»")
    readme = RAIZ / "bot" / "README.md"
    if readme.exists():
        txt = readme.read_text(encoding="utf-8")
        for c in sorted(publicos):
            if c.split()[0] not in txt:
                aviso(f"bot/README.md não menciona {c.split()[0]}")
        if "só na memória" in txt or "só em memória" in txt:
            erro("bot/README.md diz que a conversa fica só na memória, mas existe memoria_conversa no banco")
    if SITE.exists():
        for pagina in sorted((SITE / "src" / "paginas").glob("*.html")):
            t = pagina.read_text(encoding="utf-8")
            if "só na memória" in t or "some quando ele reinicia" in t:
                erro(f"site: {pagina.name} diz que a conversa some ao reiniciar, mas a memória fica no banco por 7 dias")


# ------------------------------------------------------------------------------------------------------------------------ 4. variáveis de ambiente
def conferir_ambiente():
    usadas = set()
    for arq in sorted((RAIZ / "bot").rglob("*.py")):
        if "tests" in arq.parts or "__pycache__" in arq.parts:
            continue
        txt = arq.read_text(encoding="utf-8")
        for m in re.finditer(r"""(?:_variavel|getenv|environ\.get|environ\[|env\.get)\s*\(?\s*["']([A-Z][A-Z0-9_]{2,})["']""", txt):
            usadas.add(m.group(1))
        for m in re.finditer(r"""["']([A-Z][A-Z0-9]+(?:_[A-Z0-9]+)*_(?:API_KEY|KEY|TOKEN|SECRET|PROVEDOR|FALLBACKS|MODELO))["']""", txt):
            usadas.add(m.group(1))
    exemplo = (RAIZ / "bot" / ".env.example").read_text(encoding="utf-8")
    documentadas = set(re.findall(r"^#?\s*([A-Z][A-Z0-9_]{2,})=", exemplo, re.M))
    for v in sorted(usadas - documentadas):
        aviso(f"ambiente: bot lê {v} mas bot/.env.example não documenta")
    for v in sorted(documentadas - usadas):
        aviso(f"ambiente: bot/.env.example documenta {v} mas nenhum arquivo do bot lê")
    info(f"ambiente: {len(usadas)} variáveis lidas pelo bot")


# ------------------------------------------------------------------------------------------------------------------------ 5. add-ons
def conferir_addons():
    r = subprocess.run([sys.executable, "-X", "utf8", "-I", str(FERR / "testes_addons.py")], capture_output=True, text=True, encoding="utf-8")
    ultima = (r.stdout.strip().splitlines() or [""])[-1]
    if r.returncode != 0:
        erro("add-ons: testes_addons.py falhou: " + " | ".join(l for l in r.stdout.splitlines() if l.startswith("ERRO"))[:300])
    else:
        info("add-ons: " + ultima)


# ------------------------------------------------------------------------------------------------------------------------ 6. segredos
PADROES = [
    ("chave Anthropic", re.compile(r"sk-ant-[A-Za-z0-9_-]{20,}")),
    ("chave Google", re.compile(r"AIza[0-9A-Za-z_-]{30,}")),
    ("token do Discord", re.compile(r"\b[MN][A-Za-z\d]{23,25}\.[\w-]{6}\.[\w-]{27,}\b")),
    ("token do GitHub", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b")),
    ("chave Groq", re.compile(r"\bgsk_[A-Za-z0-9]{30,}\b")),
    ("chave OpenRouter", re.compile(r"\bsk-or-[A-Za-z0-9-]{20,}\b")),
    ("chave NVIDIA", re.compile(r"\bnvapi-[A-Za-z0-9_-]{30,}\b")),
    ("chave privada", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("Slack", re.compile(r"\bxox[abpr]-[A-Za-z0-9-]{20,}\b")),
]
EXT_TEXTO = {".py", ".js", ".mjs", ".json", ".md", ".txt", ".html", ".css", ".yml", ".yaml", ".toml", ".cfg", ".ini", ".example", ".csv", ""}


def _varrer(nome, texto):
    for rotulo, rx in PADROES:
        if rx.search(texto):
            erro(f"segredo: possível {rotulo} em {nome}")
    for m in re.finditer(r"""(BRIDGE_SECRET|BOT_TOKEN|DISCORD_TOKEN|API_KEY)\s*[:=]\s*["']([^"'\s]{16,})["']""", texto):
        if not re.fullmatch(r"(COLE_AQUI|SEU|<|\$\{|\{\{|x{4,}|\*{4,}).*", m.group(2)) and "PLACEHOLDER" not in m.group(2).upper():
            erro(f"segredo: {m.group(1)} com valor literal em {nome}")


def varrer_segredos():
    r = subprocess.run(["git", "-C", str(RAIZ), "ls-files", "-z"], capture_output=True)
    arquivos = [a for a in r.stdout.decode("utf-8", "replace").split("\0") if a] if r.returncode == 0 else []
    if not arquivos:
        aviso("segredos: não foi possível listar os arquivos do git; varredura limitada")
        arquivos = [str(p.relative_to(RAIZ)) for p in RAIZ.rglob("*") if p.is_file() and ".git" not in p.parts and "_saida" not in p.parts]
    n = 0
    for rel in arquivos:
        p = RAIZ / rel
        if not p.is_file():
            continue
        if p.suffix in (".mcpack", ".mcaddon", ".zip"):
            try:
                with zipfile.ZipFile(p) as z:
                    for nome in z.namelist():
                        if Path(nome).suffix.lower() in EXT_TEXTO:
                            _varrer(f"{rel}!{nome}", z.read(nome).decode("utf-8", "replace"))
                n += 1
            except zipfile.BadZipFile:
                erro(f"{rel}: zip inválido")
            continue
        if p.suffix.lower() in EXT_TEXTO and p.stat().st_size < 3_000_000:
            _varrer(rel, p.read_text(encoding="utf-8", errors="replace"))
            n += 1
    if SITE.exists():
        s = subprocess.run(["git", "-C", str(SITE), "ls-files", "-z"], capture_output=True)
        for rel in [a for a in s.stdout.decode("utf-8", "replace").split("\0") if a]:
            p = SITE / rel
            if p.is_file() and p.suffix.lower() in EXT_TEXTO and p.stat().st_size < 3_000_000:
                _varrer("SITESONHE/" + rel, p.read_text(encoding="utf-8", errors="replace"))
                n += 1
    info(f"segredos: {n} arquivos versionados varridos")
    for ignorado in (".env", "bot/.env", "bot/sonhe.db"):
        if ignorado in arquivos:
            erro(f"segredo: {ignorado} está versionado")


# ------------------------------------------------------------------------------------------------------------------------ principal
def main(argv) -> int:
    from sonhe import registro
    registro.carregar_todos()
    secoes = [
        ("plano × registro", lambda: conferir_plano(registro, ler_plano())),
        ("estruturas × disco × catálogo × site", lambda: conferir_estruturas(registro)),
        ("comandos do bot × site × guia", conferir_comandos),
        ("variáveis de ambiente", conferir_ambiente),
        ("packs do jogo", conferir_addons),
        ("segredos", varrer_segredos),
    ]
    saida = []
    for titulo, fn in secoes:
        e0, a0, i0 = len(erros), len(avisos), len(infos)
        try:
            fn()
        except Exception as ex:                                     # noqa: BLE001
            erro(f"{titulo}: a conferência quebrou: {ex!r}")
        saida.append({"secao": titulo, "erros": erros[e0:], "avisos": avisos[a0:], "info": infos[i0:]})
    if "--json" in argv:
        for s in saida:
            print(json.dumps(s, ensure_ascii=False))
    else:
        for s in saida:
            print(f"== {s['secao']}")
            for t in s["info"]:
                print("   ", t)
            for t in s["avisos"]:
                print("   AVISO:", t)
            for t in s["erros"]:
                print("   ERRO:", t)
        print(f"RESULTADO: {len(erros)} erro(s), {len(avisos)} aviso(s)")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
