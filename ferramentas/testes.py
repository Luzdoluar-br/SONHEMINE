#!/usr/bin/env python
"""Testes AUTOMATIZADOS (estáticos) da biblioteca, do add-on e do mundo da galeria. NÃO substituem o teste dentro do Minecraft.

  python -I ferramentas/testes.py            # roda tudo, escreve TESTES/RESULTADOS_AUTOMATIZADOS.md e .json; sai com 1 se algo falhar
  python -I ferramentas/testes.py --parcial  # tolera estruturas faltando (para testar o pipeline)
"""
import collections
import hashlib
import json
import pathlib
import re
import struct
import subprocess
import sys
import time
import zipfile

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path.insert(0, str(AQUI))

import numpy as np                                               # noqa: E402

from sonhe import registro, galeria, validar, leveldb_vazio      # noqa: E402
from sonhe.nbt_tipado import ler_leveldat                         # noqa: E402
from construcao.exportar import ler, ler_nbt                      # noqa: E402
from construcao.auditoria_geral import auditar                    # noqa: E402

BASE = RAIZ / "SONHE_SUBURBIO"
ESTR = BASE / "ESTRUTURAS"
ENTREGAS = RAIZ / "ENTREGAS"
SAIDA = BASE / "TESTES"
UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
CAMPOS_FICHA = ["IDENTIFICADOR:", "NOME:", "CATEGORIA:", "SUBCATEGORIA:", "TIPO DE UTILIZAÇÃO:", "DIMENSÕES:", "ORIENTAÇÃO:", "PONTO DE ORIGEM:",
                "MATERIAIS PRINCIPAIS:", "FINALIDADE:", "DESCRIÇÃO ARQUITETÔNICA:", "CARACTERÍSTICAS VISUAIS:", "SENSAÇÃO QUE DEVE TRANSMITIR:",
                "LOCAL RECOMENDADO:", "COMPATIBILIDADE:", "OBSERVAÇÕES DE AUDITORIA:"]
GENERICOS = ("casa bonita", "estrutura decorativa", "construção bonita", "lorem")


class Res:
    def __init__(self):
        self.itens = []          # (grupo, nome, ok, detalhe)

    def ok(self, grupo, nome, cond, detalhe=""):
        self.itens.append((grupo, nome, bool(cond), detalhe if not cond else (detalhe or "")))
        return bool(cond)

    @property
    def falhas(self):
        return [i for i in self.itens if not i[2]]


class Cena:
    def __init__(self, blocos):
        self.blocos = blocos

    def pegar(self, x, y, z):
        return self.blocos.get((x, y, z))


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


# ------------------------------------------------------------------------------------------------ A. estruturas
def testar_estruturas(R, metas, parcial):
    G = "A. Estruturas (.mcstructure relido do disco)"
    todos = registro.ESTRUTURAS
    # contagem por categoria
    for pre, (pasta, nome, n) in registro.CATEGORIAS.items():
        qtd = sum(1 for k in metas if k.startswith(pre + "_"))
        R.ok(G, "contagem %s = %d" % (nome, n), qtd == n if not parcial else qtd <= n, "geradas %d de %d" % (qtd, n))
    R.ok(G, "total = 300", len(metas) == 300 if not parcial else True, "geradas %d" % len(metas))
    assinaturas, silhuetas = {}, {}
    tam = {}
    for ident, m in sorted(metas.items()):
        p = ESTR / m["pasta"] / (ident + ".mcstructure")
        if not p.exists():
            R.ok(G, ident + ": arquivo existe", False, str(p))
            continue
        try:
            blocos, ents, (sx, sy, sz) = ler(str(p))
        except Exception as e:                                    # noqa: BLE001
            R.ok(G, ident + ": arquivo legível", False, repr(e))
            continue
        t = m["tamanho"]
        erros = []
        if (sx, sy, sz) != (t["x"], t["y"], t["z"]):
            erros.append("dimensões do arquivo %s != metadados %s" % ((sx, sy, sz), (t["x"], t["y"], t["z"])))
        if sx > 48 or sz > 48 or sy > 40:
            erros.append("acima do limite do lote 48x40x48")
        # camada de terreno completa (y=0) em toda a pegada
        for x in range(sx):
            for z in range(sz):
                if (x, 0, z) not in blocos:
                    erros.append("falta terreno em y=0 (%d,%d)" % (x, z))
                    break
            else:
                continue
            break
        # auditoria de IDs, estados, apoio, portas...
        for cod, pos, det in auditar(Cena(blocos), ignorar=("E-21",)):
            erros.append("%s %s %s" % (cod, pos, det))
            if len(erros) > 6:
                break
        # peças soltas
        from construcao.cena import Cena as C0
        c0 = C0()
        c0.blocos = dict(blocos)
        for tam_, cx, ex in c0.pecas_soltas():
            erros.append("peça solta %d blocos %s (%s)" % (tam_, cx, ex))
        # placa: posição, direção, texto, limites de linha
        pl = m["placa"]
        pos = (pl["x"], pl["y"], pl["z"])
        b = blocos.get(pos)
        if not b or b[0] != "minecraft:standing_sign":
            erros.append("placa ausente em %s" % (pos,))
        else:
            if b[1].get("ground_sign_direction") != 8 or pos[2] != 0:
                erros.append("placa não está na borda norte virada para o norte")
            ent = ents.get(pos)
            if not ent:
                erros.append("placa sem entidade de bloco")
            else:
                linhas = ent["FrontText"]["Text"].split("\n")
                if linhas != pl["linhas"]:
                    erros.append("texto da placa no arquivo difere do metadado")
                erros += validar.problemas_placa(linhas)
                if linhas[0] != ident:
                    erros.append("1ª linha da placa != ID")
        # entrada voltada para o norte (edificações)
        if m["entrada"]:
            e = m["entrada"]
            porta = blocos.get((e["x"], e["y"], e["z"]))
            if not porta or "door" not in porta[0] or porta[1].get("minecraft:cardinal_direction") != "north":
                erros.append("porta de entrada não é uma porta virada para o norte em %s" % (e,))
        # contagem de blocos x metadados e folhas persistentes
        n = sum(1 for (x, y, z) in blocos if y >= 1)
        if n != m["blocos"]:
            erros.append("blocos relidos %d != metadados %d" % (n, m["blocos"]))
        if any(v[0].endswith("leaves") and not v[1].get("persistent_bit") for v in blocos.values()):
            erros.append("folhas não persistentes")
        if any(v[0] == "minecraft:bed" for v in blocos.values()):
            erros.append("bed sem entidade")
        # entidades de bloco só sobre blocos que existem e que aceitam entidade
        for pos_e, d in ents.items():
            if pos_e not in blocos:
                erros.append("entidade de bloco em célula vazia %s" % (pos_e,))
        R.ok(G, "%s: integridade, orientação, placa, auditoria" % ident, not erros, "; ".join(erros[:5]))
        # assinatura para duplicatas
        cont = collections.Counter(v[0] for v in blocos.values())
        assinaturas[ident] = cont
        alt = np.zeros((sx, sz), dtype=np.int16)
        for (x, y, z) in blocos:
            if y + 1 > alt[x, z]:
                alt[x, z] = y + 1
        silhuetas[ident] = alt
        tam[ident] = (sx, sy, sz)
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        assinaturas[ident]["__hash__"] = h
    # duplicatas exatas e quase-duplicatas
    hashes = collections.defaultdict(list)
    for k, v in assinaturas.items():
        hashes[v["__hash__"]].append(k)
    dup = [v for v in hashes.values() if len(v) > 1]
    R.ok(G, "sem estruturas idênticas (hash do arquivo)", not dup, str(dup[:5]))
    ids = sorted(silhuetas)
    quase = []
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if silhuetas[a].shape != silhuetas[b].shape:
                continue
            igual = float(np.mean(silhuetas[a] == silhuetas[b]))
            if igual < 0.97:
                continue
            ca, cb = assinaturas[a], assinaturas[b]
            ks = (set(ca) | set(cb)) - {"__hash__"}
            va = np.array([ca.get(k, 0) for k in ks], float)
            vb = np.array([cb.get(k, 0) for k in ks], float)
            cos = float(va @ vb / (np.linalg.norm(va) * np.linalg.norm(vb) + 1e-9))
            if cos > 0.985:
                quase.append("%s~%s (silhueta %.0f%%, materiais %.1f%%)" % (a, b, igual * 100, cos * 100))
    R.ok(G, "sem quase-duplicatas (mesma silhueta e mesmos materiais)", not quase, "; ".join(quase[:6]))
    return tam


# ------------------------------------------------------------------------------------------------ B. documentação
def testar_docs(R, metas):
    G = "B. Documentação individual"
    for ident, m in sorted(metas.items()):
        md = ESTR / m["pasta"] / (ident + ".md")
        if not md.exists():
            R.ok(G, ident + ": ficha existe", False)
            continue
        txt = md.read_text(encoding="utf8")
        faltam = [c for c in CAMPOS_FICHA if "**" + c + "**" not in txt]
        gen = [g for g in GENERICOS if g in txt.lower()]
        curta = [c for c in ("FINALIDADE:", "DESCRIÇÃO ARQUITETÔNICA:", "SENSAÇÃO QUE DEVE TRANSMITIR:", "LOCAL RECOMENDADO:")
                 if len(txt.split("**" + c + "**")[1].split("\n")[0].strip()) < 12]
        R.ok(G, "%s: ficha completa e específica" % ident, not faltam and not gen and not curta, "faltam %s; genéricos %s; curtos %s" % (faltam, gen, curta))


# ------------------------------------------------------------------------------------------------ C. pacotes
def ler_manifesto(zf, caminho):
    return json.loads(zf.read(caminho).decode("utf8"))


def testar_manifestos(R, manifs):
    G = "C. Manifests, UUIDs e dependências"
    uuids = {}
    for nome, man in manifs.items():
        h = man["header"]
        R.ok(G, nome + ": format_version 2", man.get("format_version") == 2)
        R.ok(G, nome + ": UUID do header válido", bool(UUID_RE.match(h["uuid"])), h["uuid"])
        R.ok(G, nome + ": version e min_engine_version são listas de 3 inteiros",
             all(isinstance(x, int) for x in h["version"]) and len(h["version"]) == 3 and len(h["min_engine_version"]) == 3)
        mods = man["modules"]
        for md in mods:
            R.ok(G, nome + ": UUID do módulo %s válido e diferente do header" % md["type"], bool(UUID_RE.match(md["uuid"])) and md["uuid"] != h["uuid"])
            uuids.setdefault(md["uuid"], []).append(nome)
        uuids.setdefault(h["uuid"], []).append(nome)
    dup = {u: n for u, n in uuids.items() if len(n) > 1}
    R.ok(G, "nenhum UUID repetido entre pacotes/módulos", not dup, str(dup))
    por_uuid = {m["header"]["uuid"]: n for n, m in manifs.items()}
    for nome, man in manifs.items():
        for d in man.get("dependencies", []):
            if "uuid" in d:
                R.ok(G, nome + ": dependência %s existe" % d["uuid"], d["uuid"] in por_uuid, "pacote ausente")
                if d["uuid"] in por_uuid:
                    alvo = manifs[por_uuid[d["uuid"]]]["header"]["version"]
                    R.ok(G, nome + ": versão da dependência bate", d["version"] == alvo, "%s != %s" % (d["version"], alvo))
            else:
                R.ok(G, nome + ": módulo %s usa versão ESTÁVEL (sem -beta)" % d["module_name"], "beta" not in d["version"] and "preview" not in d["version"], d["version"])


def testar_pacotes(R, metas, parcial):
    G = "D. Pacotes entregues (.mcaddon / .mcworld)"
    add = ENTREGAS / "SONHE_SUBURBIO.mcaddon"
    mw = ENTREGAS / "SONHE_SUBURBIO_GALERIA.mcworld"
    R.ok(G, "SONHE_SUBURBIO.mcaddon existe", add.exists())
    R.ok(G, "SONHE_SUBURBIO_GALERIA.mcworld existe", mw.exists())
    if not (add.exists() and mw.exists()):
        return
    manifs = {}
    for caminho, rotulo in ((add, "mcaddon"), (mw, "mcworld")):
        with zipfile.ZipFile(caminho) as z:
            R.ok(G, rotulo + ": zip íntegro (CRC de todos os arquivos)", z.testzip() is None, str(z.testzip()))
            nomes = z.namelist()
            R.ok(G, rotulo + ": sem caminhos absolutos nem '..'", not any(n.startswith("/") or ".." in n or ":" in n for n in nomes))
            if rotulo == "mcaddon":
                pastas = sorted({n.split("/")[0] for n in nomes})
                R.ok(G, "mcaddon contém Biblioteca e Catálogo", pastas == ["SONHE_SUBURBIO_BP", "SONHE_SUBURBIO_CATALOGO_BP"], str(pastas))
                for p in pastas:
                    manifs[p] = ler_manifesto(z, p + "/manifest.json")
                estruturas = [n for n in nomes if n.startswith("SONHE_SUBURBIO_BP/structures/sonhe/")]
                funcoes = [n for n in nomes if n.startswith("SONHE_SUBURBIO_BP/functions/sonhe/") and not n.endswith("ajuda.mcfunction")]
                R.ok(G, "mcaddon: %d estruturas (.mcstructure) = %d geradas" % (len(estruturas), len(metas)), len(estruturas) == len(metas))
                R.ok(G, "mcaddon: uma função por estrutura", len(funcoes) == len(metas))
                for ident, m in metas.items():
                    src = ESTR / m["pasta"] / (ident + ".mcstructure")
                    alvo = "SONHE_SUBURBIO_BP/structures/sonhe/%s.mcstructure" % ident.lower()
                    if alvo not in nomes or hashlib.sha256(z.read(alvo)).hexdigest() != sha(src):
                        R.ok(G, "mcaddon: %s idêntico ao arquivo da biblioteca" % ident, False)
                        break
                else:
                    R.ok(G, "mcaddon: todas as estruturas idênticas às da biblioteca (sha256)", True)
                    # funções apontam para o ID certo
                bad = []
                for ident in metas:
                    f = "SONHE_SUBURBIO_BP/functions/sonhe/%s.mcfunction" % ident.lower()
                    if f not in nomes or ("structure load sonhe:%s " % ident.lower()) not in z.read(f).decode("utf8"):
                        bad.append(ident)
                R.ok(G, "mcaddon: cada função carrega a estrutura certa", not bad, str(bad[:5]))
                R.ok(G, "mcaddon: scripts presentes", "SONHE_SUBURBIO_CATALOGO_BP/scripts/main.js" in nomes and "SONHE_SUBURBIO_CATALOGO_BP/scripts/dados.js" in nomes)
                R.ok(G, "mcaddon: ícones dos pacotes", all(p + "/pack_icon.png" in nomes for p in pastas))
            else:
                for obrig in ("level.dat", "levelname.txt", "db/CURRENT", "db/MANIFEST-000001", "world_behavior_packs.json", "world_icon.jpeg"):
                    R.ok(G, "mcworld contém " + obrig, obrig in nomes)
                packs = sorted({n.split("/")[1] for n in nomes if n.startswith("behavior_packs/") and n.count("/") >= 2})
                R.ok(G, "mcworld embute os 3 pacotes", packs == ["SONHE_GALERIA_BP", "SONHE_SUBURBIO_BP", "SONHE_SUBURBIO_CATALOGO_BP"], str(packs))
                mans_w = {p: ler_manifesto(z, "behavior_packs/%s/manifest.json" % p) for p in packs}
                lista = json.loads(z.read("world_behavior_packs.json").decode("utf8"))
                ids_w = {m["header"]["uuid"]: m["header"]["version"] for m in mans_w.values()}
                R.ok(G, "world_behavior_packs.json: todos os pacotes listados existem com a versão certa",
                     all(e["pack_id"] in ids_w and ids_w[e["pack_id"]] == e["version"] for e in lista) and len(lista) == 3, str(lista))
                testar_manifestos(R, {"mundo/" + k: v for k, v in mans_w.items()})
                # level.dat
                import tempfile
                with tempfile.TemporaryDirectory() as td:
                    p = pathlib.Path(td) / "level.dat"
                    p.write_bytes(z.read("level.dat"))
                    versao, raiz = ler_leveldat(str(p))
                    b = p.read_bytes()
                    R.ok(G, "level.dat: cabeçalho (versão 10, tamanho do corpo confere)", versao == 10 and struct.unpack("<i", b[4:8])[0] == len(b) - 8)
                    R.ok(G, "level.dat: mundo plano (Generator=2) com camadas bedrock/terra/grama", raiz["Generator"] == 2 and "grass_block" in raiz["FlatWorldLayers"])
                    R.ok(G, "level.dat: criativo, cheats ligados, sem ciclo de dia/mobs", raiz["GameType"] == 1 and raiz["cheatsEnabled"] == 1 and raiz["dodaylightcycle"] == 0 and raiz["domobspawning"] == 0)
                    R.ok(G, "level.dat: sem experimentos ligados", "experiments" not in raiz or not any(raiz["experiments"].values()))
                    R.ok(G, "level.dat: nome do mundo", raiz["LevelName"] == z.read("levelname.txt").decode("utf8"))
                # db vazio: confere o registro do MANIFEST (CRC32C do formato de log do LevelDB)
                man = z.read("db/MANIFEST-000001")
                crc, ln, tp = struct.unpack("<IHB", man[:7])
                R.ok(G, "db/MANIFEST: checksum do registro de log (CRC32C) confere", crc == leveldb_vazio.mascarar(leveldb_vazio.crc32c(bytes([tp]) + man[7:7 + ln])))
                R.ok(G, "db/CURRENT aponta para MANIFEST-000001", z.read("db/CURRENT") == b"MANIFEST-000001\n")
    # a biblioteca do mundo é idêntica à do addon
    with zipfile.ZipFile(add) as za, zipfile.ZipFile(mw) as zw:
        a = {n: hashlib.sha256(za.read(n)).hexdigest() for n in za.namelist() if not n.endswith("/")}
        w = {n[len("behavior_packs/"):]: hashlib.sha256(zw.read(n)).hexdigest() for n in zw.namelist() if n.startswith("behavior_packs/SONHE_SUBURBIO")}
        R.ok(G, "pacotes do mundo = pacotes do mcaddon (mesmos bytes: sem conflito de versão ao importar os dois)", all(w.get(n) == h for n, h in a.items()))
    testar_manifestos(R, manifs)


# ------------------------------------------------------------------------------------------------ E. galeria
def testar_galeria(R, metas):
    G = "E. Layout da galeria"
    lotes = galeria.calcular(metas)
    R.ok(G, "um lote por estrutura", len(lotes) == len(metas))
    caixas = [(l["ux"], l["uz"], l["ux"] + galeria.UNIDADE - 1, l["uz"] + galeria.UNIDADE - 1) for l in lotes]
    sobre = []
    for i, a in enumerate(caixas):
        for j in range(i + 1, len(caixas)):
            b = caixas[j]
            if not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1]):
                sobre.append((lotes[i]["id"], lotes[j]["id"]))
    R.ok(G, "nenhum lote sobrepõe outro", not sobre, str(sobre[:4]))
    fora = [l["id"] for l in lotes if not (l["ux"] + 4 <= l["px"] and l["px"] + l["w"] <= l["ux"] + galeria.UNIDADE - 4 and l["uz"] + 4 <= l["pz"] and l["pz"] + l["d"] <= l["uz"] + galeria.UNIDADE - 4)]
    R.ok(G, "toda estrutura cabe dentro do seu lote de 48x48", not fora, str(fora[:5]))
    ids = [l["id"] for l in lotes]
    R.ok(G, "IDs únicos", len(ids) == len(set(ids)))
    R.ok(G, "marcador na rua ao norte do lote (z = uz+3) e sinal da estrutura dentro do lote", all(l["mz"] == l["uz"] + 3 and l["px"] <= l["sinal_estrutura"][0] < l["px"] + l["w"] for l in lotes))
    ordem = [l["id"] for l in lotes]
    R.ok(G, "ordem dos lotes por categoria e número", ordem == sorted(ordem, key=lambda k: (list(registro.CATEGORIAS).index(k.split("_")[0]), k)))


# ------------------------------------------------------------------------------------------------ F. scripts
def testar_scripts(R):
    G = "F. Scripts do add-on (Script API estável)"
    addon = BASE / "ADDON"
    try:
        r = subprocess.run(["npx", "--no-install", "tsc", "-p", "tsconfig.json"], cwd=str(addon), capture_output=True, text=True, shell=True, timeout=300)
        R.ok(G, "tsc: tipos conferem com @minecraft/server 2.0.0 e @minecraft/server-ui 2.0.0 (sem erros)", r.returncode == 0, (r.stdout + r.stderr)[:400])
    except Exception as e:                                       # noqa: BLE001
        R.ok(G, "tsc executou", False, repr(e))
    for p in (addon / "SONHE_SUBURBIO_CATALOGO_BP" / "scripts" / "main.js", addon / "SONHE_GALERIA_BP" / "scripts" / "main.js"):
        txt = p.read_text(encoding="utf8")
        R.ok(G, p.parent.parent.name + ": só importa módulos estáveis (@minecraft/server, @minecraft/server-ui)",
             set(re.findall(r'from "(@minecraft/[a-z-]+)"', txt)) <= {"@minecraft/server", "@minecraft/server-ui"})
        R.ok(G, p.parent.parent.name + ": sem 'beta' nem caminhos absolutos", "-beta" not in txt.lower() and "-preview" not in txt.lower() and not re.search(r"[A-Z]:\\", txt))
    mt = BASE / "TESTES" / "testes_scripts.mjs"
    if mt.exists():
        r = subprocess.run(["node", str(mt)], capture_output=True, text=True, timeout=300)
        R.ok(G, "node: testes de lógica dos scripts com a API simulada", r.returncode == 0, (r.stdout + r.stderr)[-600:])


def main(argv):
    parcial = "--parcial" in argv
    registro.carregar_todos()
    metas = {}
    for p in sorted(ESTR.glob("*/*.json")):
        m = json.loads(p.read_text(encoding="utf8"))
        metas[m["id"]] = m
    R = Res()
    t0 = time.time()
    testar_estruturas(R, metas, parcial)
    testar_docs(R, metas)
    testar_pacotes(R, metas, parcial)
    testar_galeria(R, metas)
    testar_scripts(R)
    total, falhas = len(R.itens), R.falhas
    por_grupo = collections.OrderedDict()
    for g, n, ok, d in R.itens:
        por_grupo.setdefault(g, [0, 0])
        por_grupo[g][0 if ok else 1] += 1
    linhas = ["# Resultados dos testes AUTOMATIZADOS (estáticos)\n",
              "Gerado por `python -I ferramentas/testes.py` em %s. **Estes testes leem os arquivos no disco e os pacotes; não rodam o Minecraft.**\n" % time.strftime("%Y-%m-%d %H:%M"),
              "**Total:** %d verificações · %d aprovadas · %d reprovadas\n" % (total, total - len(falhas), len(falhas)),
              "| Grupo | Aprovadas | Reprovadas |\n|---|---|---|"]
    for g, (a, b) in por_grupo.items():
        linhas.append("| %s | %d | %d |" % (g, a, b))
    if falhas:
        linhas.append("\n## Falhas\n")
        for g, n, ok, d in falhas:
            linhas.append("- **%s** — %s: %s" % (g, n, d))
    SAIDA.mkdir(exist_ok=True)
    (SAIDA / "RESULTADOS_AUTOMATIZADOS.md").write_text("\n".join(linhas) + "\n", encoding="utf8")
    (SAIDA / "resultados_automatizados.json").write_text(json.dumps({"total": total, "falhas": len(falhas), "itens": R.itens}, ensure_ascii=False, indent=1), encoding="utf8")
    print("\n".join(linhas[:12]))
    print("(%.1fs)" % (time.time() - t0))
    for g, n, ok, d in falhas[:40]:
        print("FALHA:", g, "|", n, "|", d[:200])
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
