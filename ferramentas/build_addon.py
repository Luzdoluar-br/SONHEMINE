#!/usr/bin/env python
"""Monta o add-on, o mundo da galeria e os pacotes de entrega a partir das estruturas já geradas.

  python -I ferramentas/build_addon.py            # exige as 300 estruturas geradas
  python -I ferramentas/build_addon.py --parcial  # monta com o que existir (para testar o pipeline)

Saídas:  ENTREGAS/SONHE_SUBURBIO.mcaddon  (Biblioteca + Catálogo)   ENTREGAS/SONHE_SUBURBIO_GALERIA.mcworld  (mundo plano que se constrói sozinho)
Estágio intermediário (não versionado): _saida/
"""
import json
import pathlib
import shutil
import sys
import time
import zipfile

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path.insert(0, str(AQUI))

from sonhe import registro, galeria, leveldb_vazio                 # noqa: E402
from sonhe.leveldat_modelo import MODELO                          # noqa: E402
from sonhe.nbt_tipado import bytes_leveldat, Byte, Int, Long, ListaT  # noqa: E402

BASE = RAIZ / "SONHE_SUBURBIO"
ESTR = BASE / "ESTRUTURAS"
ADDON = BASE / "ADDON"
SAIDA = RAIZ / "_saida"
ENTREGAS = RAIZ / "ENTREGAS"

# UUIDs fixos (não mudar: o jogo identifica o pacote por eles)
UUID = {
    "bib": ("1b6f3c52-8a4e-4d7b-9c31-5e0a7d2f4b10", "6d0e91a7-3f5c-4a28-b8d4-0c7e12f9a355"),
    "cat": ("c3a8f2e4-7b91-4e06-a5d2-8f1b60c4d7e2", "e9140b6d-52a3-4f78-8c0b-3d7a95e1f2c6"),
    "gal": ("7f2d5a90-1c8e-4b43-9e67-a4b0c3d85f19", "2a9c4e71-d6b3-4085-b1f2-7e58a0c3d4b9"),
}
VERSAO = [1, 0, 0]
MOTOR_MIN = [1, 21, 100]
SERVER = "2.0.0"
UI = "2.0.0"


def manifesto(chave, nome, desc, script=False, dep_bib=False):
    h, m = UUID[chave]
    mod = ({"type": "script", "language": "javascript", "uuid": m, "version": VERSAO, "entry": "scripts/main.js"} if script
           else {"type": "data", "uuid": m, "version": VERSAO})
    man = {"format_version": 2,
           "header": {"name": nome, "description": desc, "uuid": h, "version": VERSAO, "min_engine_version": MOTOR_MIN},
           "modules": [mod], "metadata": {"authors": ["SONHE"], "product_type": "addon"}}
    deps = []
    if dep_bib:
        deps.append({"uuid": UUID["bib"][0], "version": VERSAO})
    if script:
        deps += [{"module_name": "@minecraft/server", "version": SERVER}, {"module_name": "@minecraft/server-ui", "version": UI}]
    if deps:
        man["dependencies"] = deps
    return json.dumps(man, ensure_ascii=False, indent=2) + "\n"


def icone(destino, texto, cor):
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (256, 256), cor)
    d = ImageDraw.Draw(img)
    for i in range(256):
        d.line((0, i, 256, i), fill=(min(255, cor[0] + i // 6), min(255, cor[1] + i // 8), min(255, cor[2] + i // 10)))
    d.rectangle((40, 130, 216, 210), fill=(255, 244, 225))
    d.polygon([(30, 130), (128, 50), (226, 130)], fill=(190, 80, 70))
    d.rectangle((110, 160, 146, 210), fill=(120, 90, 70))
    d.rectangle((60, 150, 90, 180), fill=(150, 200, 230))
    d.rectangle((166, 150, 196, 180), fill=(150, 200, 230))
    d.text((8, 8), texto, fill=(255, 255, 255))
    img.save(destino)


def js(dado):
    return json.dumps(dado, ensure_ascii=False)


def carregar_metas():
    metas = {}
    for p in sorted(ESTR.glob("*/*.json")):
        m = json.loads(p.read_text(encoding="utf8"))
        metas[m["id"]] = m
    return metas


def pacote_biblioteca(metas, destino):
    if destino.exists():
        shutil.rmtree(destino)
    (destino / "structures" / "sonhe").mkdir(parents=True)
    (destino / "functions" / "sonhe").mkdir(parents=True)
    (destino / "manifest.json").write_text(manifesto(
        "bib", "SONHE Subúrbio · Biblioteca de Estruturas",
        "300 estruturas do Subúrbio de SONHE. /structure load sonhe:house_001 ~ ~-1 ~ 0_degrees  ou  /function sonhe/house_001. Frente = norte.",
    ), encoding="utf8")
    icone(destino / "pack_icon.png", "SONHE", (120, 170, 220))
    for ident, m in metas.items():
        src = ESTR / m["pasta"] / (ident + ".mcstructure")
        nome = ident.lower()
        shutil.copyfile(src, destino / "structures" / "sonhe" / (nome + ".mcstructure"))
        w, h, d = m["tamanho"]["x"], m["tamanho"]["y"], m["tamanho"]["z"]
        (destino / "functions" / "sonhe" / (nome + ".mcfunction")).write_text(
            "# %s — %s\n# Coloca a estrutura à frente de quem executa: centralizada em x, 3 blocos ao sul, camada de terreno (y=0) no chão onde pisa. Frente da estrutura = norte.\n"
            "structure load sonhe:%s ~%d ~-1 ~3 0_degrees\n" % (ident, m["nome"], nome, -(w // 2)), encoding="utf8")
    (destino / "functions" / "sonhe" / "ajuda.mcfunction").write_text(
        'tellraw @s {"rawtext":[{"text":"§6[SONHE]§r Estruturas: /structure load sonhe:house_001 ~ ~-1 ~ 0_degrees  ·  /function sonhe/house_001 (à sua frente)  ·  frente de toda estrutura = NORTE."}]}\n',
        encoding="utf8")
    return destino


def pacote_catalogo(metas, destino):
    if destino.exists():
        shutil.rmtree(destino)
    shutil.copytree(ADDON / "SONHE_SUBURBIO_CATALOGO_BP", destino, ignore=shutil.ignore_patterns("dados.js"))
    (destino / "manifest.json").write_text(manifesto(
        "cat", "SONHE Subúrbio · Catálogo",
        "Menu do catálogo (bússola 'Catálogo SONHE'): coloca qualquer das 300 estruturas à sua frente. Script API estável.",
        script=True, dep_bib=True), encoding="utf8")
    icone(destino / "pack_icon.png", "CATALOGO", (220, 170, 110))
    registro.carregar_todos()
    cats = [{"pre": pre, "nome": nome.capitalize() if nome.isupper() else nome, "n": sum(1 for k in metas if k.startswith(pre + "_"))}
            for pre, (_, nome, _) in registro.CATEGORIAS.items()]
    NOMES = {"HOUSE": "Residências", "SHOP": "Comércios", "INST": "Instituições", "PLAZA": "Espaços públicos", "INFRA": "Infraestrutura urbana",
             "LIGHT": "Iluminação e sinalização", "ARCH": "Elementos arquitetônicos", "FURN": "Mobiliário urbano", "VEG": "Vegetação",
             "AUX": "Elementos complementares", "SPEC": "Estruturas especiais"}
    for c in cats:
        c["nome"] = NOMES[c["pre"]]
    linhas = []
    for ident, m in sorted(metas.items(), key=lambda kv: (list(registro.CATEGORIAS).index(kv[0].split("_")[0]), kv[0])):
        spec = registro.ESTRUTURAS.get(ident)
        resumo = (spec.desc if spec else "")[:230]
        linhas.append([ident, m["nome"], ident.split("_")[0], m["tamanho"]["x"], m["tamanho"]["y"], m["tamanho"]["z"], m["placa"]["x"], m["uso"], resumo])
    (destino / "scripts" / "dados.js").write_text(
        "// Gerado por ferramentas/build_addon.py — não editar à mão.\n"
        "/** @type {{pre:string,nome:string,n:number}[]} */\nexport const CATEGORIAS = %s;\n"
        "/** @type {[string,string,string,number,number,number,number,string,string][]} */\nexport const ESTRUTURAS_RAW = %s;\n" % (js(cats), js(linhas)),
        encoding="utf8")
    return destino


def pacote_galeria(metas, lotes, destino):
    if destino.exists():
        shutil.rmtree(destino)
    shutil.copytree(ADDON / "SONHE_GALERIA_BP", destino, ignore=shutil.ignore_patterns("dados.js"))
    (destino / "manifest.json").write_text(manifesto(
        "gal", "SONHE Galeria de Auditoria · Guia",
        "Constrói a galeria de auditoria (300 lotes) e dá o Guia da Galeria (relógio). Só para o mundo da galeria.",
        script=True, dep_bib=True), encoding="utf8")
    icone(destino / "pack_icon.png", "GALERIA", (120, 200, 160))
    NOMES = {"HOUSE": "Residências", "SHOP": "Comércios", "INST": "Instituições", "PLAZA": "Espaços públicos", "INFRA": "Infraestrutura urbana",
             "LIGHT": "Iluminação e sinalização", "ARCH": "Elementos arquitetônicos", "FURN": "Mobiliário urbano", "VEG": "Vegetação",
             "AUX": "Elementos complementares", "SPEC": "Estruturas especiais"}
    cats = [{"pre": pre, "nome": NOMES[pre], "n": sum(1 for l in lotes if l["pre"] == pre), "cor": galeria.CORES[pre]} for pre in registro.CATEGORIAS]
    raw = [[l["id"], l["nome"], l["pre"], l["ux"], l["uz"], l["px"], l["pz"], l["mx"], l["sx"], l["w"], l["h"], l["d"], l["placa"]] for l in lotes]
    (destino / "scripts" / "dados.js").write_text(
        "// Gerado por ferramentas/build_addon.py — não editar à mão.\n"
        "export const GY = %d;\nexport const N_LOTES = %d;\nexport const UNIDADE = %d;\n"
        "/** @type {{pre:string,nome:string,n:number,cor:string}[]} */\nexport const CATEGORIAS = %s;\n"
        "/** @type {[string,string,string,number,number,number,number,number,number,number,number,number,string][]} */\nexport const LOTES_RAW = %s;\n"
        % (galeria.GY, len(lotes), galeria.UNIDADE, js(cats), js(raw)), encoding="utf8")
    return destino


def zipar(pasta_raiz, destino, prefixo_pastas):
    """Zip com caminhos relativos. `prefixo_pastas` = lista de (pasta_origem, nome_no_zip)."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    if destino.exists():
        destino.unlink()
    n = 0
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for origem, nome in prefixo_pastas:
            for p in sorted(pathlib.Path(origem).rglob("*")):
                if p.is_file():
                    z.write(p, (nome + "/" if nome else "") + p.relative_to(origem).as_posix())
                    n += 1
    return n


def montar_leveldat(nome):
    d = {k: v for k, v in MODELO.items()}
    d["LevelName"] = nome
    d["RandomSeed"] = Long(20261127)
    d["LastPlayed"] = Long(int(time.time()))
    d["currentTick"] = Long(0)
    d["worldStartCount"] = Long(1)
    d["GameType"] = Int(1)
    d["Difficulty"] = Int(0)
    d["SpawnX"], d["SpawnY"], d["SpawnZ"] = Int(galeria.SPAWN[0]), Int(32767), Int(galeria.SPAWN[2])
    d["Time"] = Long(6000)
    for k in ("dodaylightcycle", "doweathercycle", "domobspawning", "mobgriefing", "spawnMobs", "doinsomnia", "pvp"):
        if k in d:
            d[k] = Byte(0)
    d["commandsEnabled"] = Byte(1)
    d["cheatsEnabled"] = Byte(1)
    d["showcoordinates"] = Byte(1)
    d["hasBeenLoadedInCreative"] = Byte(1)
    d["lightningLevel"] = type(d["lightningLevel"])(0.0)
    d["rainLevel"] = type(d["rainLevel"])(0.0)
    d.pop("experiments", None)
    d["MinimumCompatibleClientVersion"] = ListaT(3, [Int(1), Int(21), Int(100), Int(0), Int(0)])
    return bytes_leveldat(d, 10)


def mundo_galeria(pacotes, destino, nome="SONHE Galeria de Auditoria"):
    if destino.exists():
        shutil.rmtree(destino)
    destino.mkdir(parents=True)
    (destino / "level.dat").write_bytes(montar_leveldat(nome))
    (destino / "levelname.txt").write_text(nome, encoding="utf8")
    leveldb_vazio.criar(destino / "db")
    (destino / "behavior_packs").mkdir()
    lista = []
    for chave, pasta in pacotes:
        shutil.copytree(pasta, destino / "behavior_packs" / pasta.name)
        lista.append({"pack_id": UUID[chave][0], "version": VERSAO})
    (destino / "world_behavior_packs.json").write_text(json.dumps(lista, indent=2) + "\n", encoding="utf8")
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (640, 360), (120, 170, 220))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 250, 640, 360), fill=(110, 170, 90))
    for i in range(10):
        d.rectangle((30 + i * 60, 190, 70 + i * 60, 250), fill=(240, 225, 195))
        d.polygon([(25 + i * 60, 190), (50 + i * 60, 160), (75 + i * 60, 190)], fill=(190, 80, 70))
    d.text((16, 12), "SONHE · Galeria de Auditoria", fill=(255, 255, 255))
    img.save(destino / "world_icon.jpeg", "JPEG")
    return destino


def main(argv):
    parcial = "--parcial" in argv
    metas = carregar_metas()
    registro.carregar_todos()
    if not parcial:
        prob = registro.conferir_contagem()
        faltam = [k for k in registro.ESTRUTURAS if k not in metas]
        if prob or faltam or len(metas) != registro.TOTAL:
            print("ABORTADO: estruturas incompletas.", prob, "não geradas:", faltam[:10], "(use --parcial para testar o pipeline)")
            return 1
    print("estruturas:", len(metas))
    lotes = galeria.calcular(metas)
    SAIDA.mkdir(exist_ok=True)
    bib = pacote_biblioteca(metas, SAIDA / "SONHE_SUBURBIO_BP")
    cat = pacote_catalogo(metas, SAIDA / "SONHE_SUBURBIO_CATALOGO_BP")
    gal = pacote_galeria(metas, lotes, SAIDA / "SONHE_GALERIA_BP")
    # copia os dados gerados de volta para o código-fonte do add-on (versionados: são pequenos)
    shutil.copyfile(cat / "scripts" / "dados.js", ADDON / "SONHE_SUBURBIO_CATALOGO_BP" / "scripts" / "dados.js")
    shutil.copyfile(gal / "scripts" / "dados.js", ADDON / "SONHE_GALERIA_BP" / "scripts" / "dados.js")
    ENTREGAS.mkdir(exist_ok=True)
    n1 = zipar(None, ENTREGAS / "SONHE_SUBURBIO.mcaddon", [(bib, bib.name), (cat, cat.name)])
    mundo = mundo_galeria([("bib", bib), ("cat", cat), ("gal", gal)], SAIDA / "SONHE_SUBURBIO_GALERIA")
    n2 = zipar(None, ENTREGAS / "SONHE_SUBURBIO_GALERIA.mcworld", [(mundo, "")])
    (BASE / "GALERIA_DE_AUDITORIA" / "MAPA_DA_GALERIA.md").write_text(galeria.mapa_md(lotes), encoding="utf8")
    print("OK  SONHE_SUBURBIO.mcaddon (%d arquivos, %.1f MB)   SONHE_SUBURBIO_GALERIA.mcworld (%d arquivos, %.1f MB)" % (
        n1, (ENTREGAS / "SONHE_SUBURBIO.mcaddon").stat().st_size / 1e6, n2, (ENTREGAS / "SONHE_SUBURBIO_GALERIA.mcworld").stat().st_size / 1e6))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
