"""Gera a ficha técnica (Markdown) e os metadados (JSON) de cada estrutura."""
import json

from .registro import VERSAO

TERMOS = {
    "oak": "carvalho", "spruce": "abeto", "birch": "bétula", "dark": "escuro", "jungle": "selva", "acacia": "acácia", "cherry": "cerejeira",
    "mangrove": "mangue", "bamboo": "bambu", "pale": "pálido", "poplar": "choupo", "crimson": "carmesim", "warped": "distorcido",
    "planks": "tábuas", "log": "tronco", "wood": "madeira", "stripped": "descascado", "slab": "laje", "stairs": "escada", "wall": "muro",
    "fence": "cerca", "gate": "portão", "door": "porta", "trapdoor": "alçapão", "glass": "vidro", "pane": "vidraça", "concrete": "concreto",
    "terracotta": "terracota", "wool": "lã", "carpet": "tapete", "stone": "pedra", "bricks": "tijolos", "brick": "tijolo", "block": "bloco",
    "sandstone": "arenito", "smooth": "liso", "cut": "lapidado", "polished": "polido", "cobblestone": "pedregulho", "mossy": "musgoso",
    "andesite": "andesito", "diorite": "diorito", "granite": "granito", "calcite": "calcita", "tuff": "tufo", "deepslate": "ardósia",
    "copper": "cobre", "oxidized": "oxidado", "weathered": "desgastado", "exposed": "exposto", "waxed": "encerado", "quartz": "quartzo",
    "white": "branco", "black": "preto", "gray": "cinza", "light": "claro", "blue": "azul", "red": "vermelho", "green": "verde", "yellow": "amarelo",
    "orange": "laranja", "pink": "rosa", "purple": "roxo", "brown": "marrom", "cyan": "ciano", "lime": "lima", "magenta": "magenta",
    "grass": "grama", "dirt": "terra", "coarse": "grossa", "path": "caminho", "leaves": "folhas", "iron": "ferro", "bars": "grades",
    "lantern": "lanterna", "torch": "tocha", "mud": "barro", "tiles": "telhas", "tile": "telha", "nether": "nether", "gravel": "cascalho",
    "sand": "areia", "clay": "argila", "water": "água", "snow": "neve", "ice": "gelo", "hay": "feno", "moss": "musgo", "azalea": "azaleia",
    "flowered": "florida", "sign": "placa", "standing": "de chão", "barrel": "barril", "bookshelf": "estante", "campfire": "fogueira",
    "cauldron": "caldeirão", "smoker": "defumador", "furnace": "forno", "crafting": "bancada", "table": "mesa", "pressure": "pressão",
    "plate": "placa", "candle": "vela", "bell": "sino", "ladder": "escada de mão", "chain": "corrente", "rod": "haste", "end": "end",
    "prismarine": "prismarina", "obsidian": "obsidiana", "amethyst": "ametista", "blackstone": "pedranegra", "basalt": "basalto",
    "hardened": "endurecida", "short": "baixa", "tall": "alta", "tulip": "tulipa", "poppy": "papoula", "dandelion": "dente-de-leão",
    "daisy": "margarida", "oxeye": "margarida", "bluet": "azulzinha", "allium": "alho-ornamental", "cornflower": "centáurea",
    "lily": "lírio", "valley": "vale", "of": "do", "the": "o", "lilac": "lilás", "peony": "peônia", "rose": "rosa", "bush": "arbusto",
    "composter": "composteira", "lectern": "atril", "anvil": "bigorna", "banner": "estandarte", "frame": "moldura", "cobweb": "teia",
    "dripstone": "espeleotema", "pointed": "pontiagudo", "lightning": "para-raios", "hanging": "suspenso", "soul": "alma",
    "glowstone": "glowstone", "sea": "mar", "shroomlight": "luz-de-cogumelo", "redstone": "redstone", "lamp": "lâmpada", "target": "alvo",
    "hopper": "funil", "dropper": "ejetor", "dispenser": "dispensador", "piston": "pistão", "observer": "observador", "bone": "osso",
    "honey": "mel", "honeycomb": "favo", "sponge": "esponja", "jukebox": "jukebox", "noteblock": "bloco musical", "note": "nota",
    "chiseled": "entalhado", "bookshel": "estante", "double": "dupla", "button": "botão", "rail": "trilho", "powered": "energizado",
}


def pt(bloco):
    return " ".join(TERMOS.get(t, t) for t in bloco.replace("minecraft:", "").split("_"))


def materiais_texto(principais, n=6):
    return ", ".join("%s (%d)" % (pt(b), c) for b, c in principais[:n])


def ficha_md(spec, l, m, erros, avisos, pos_placa):
    H = l.altura()
    entr = l.pontos.get("entrada")
    return f"""# {spec.id} — {spec.nome.upper()}

**IDENTIFICADOR:** {spec.id}
**NOME:** {spec.nome}
**CATEGORIA:** {spec.categoria}
**SUBCATEGORIA:** {spec.sub}
**TIPO DE UTILIZAÇÃO:** {spec.uso}
**DIMENSÕES:** {l.W} (leste–oeste, x) × {H} (altura, y) × {l.D} (norte–sul, z) blocos
**ORIENTAÇÃO:** Frente: NORTE (lado de menor z) · Traseira: SUL · Lateral direita: LESTE · Lateral esquerda: OESTE. Carregar sempre com `0_degrees`.
**PONTO DE ORIGEM:** canto noroeste da camada de terreno: x=0, y=0, z=0 (y=0 é a superfície do lote; a construção começa em y=1). Ao carregar, o canto indicado nas coordenadas do comando é o noroeste.
**MATERIAIS PRINCIPAIS:** {materiais_texto(m["principais"])}
**FINALIDADE:** {spec.finalidade}
**DESCRIÇÃO ARQUITETÔNICA:** {spec.desc}
**CARACTERÍSTICAS VISUAIS:** {spec.caracteristicas or "Ver descrição arquitetônica; paleta de " + str(m["paleta"]) + " estados de bloco distintos e " + str(m["blocos"]) + " blocos construídos."}
**SENSAÇÃO QUE DEVE TRANSMITIR:** {spec.sensacao}
**LOCAL RECOMENDADO:** {spec.local}
**COMPATIBILIDADE:** Minecraft Bedrock Edition (formato `.mcstructure`, sem Script API, sem experimentos); carregável por `/structure load sonhe:{spec.id.lower()} x y z 0_degrees`.
**OBSERVAÇÕES DE AUDITORIA:** Estado: PENDENTE (aguardando auditoria do responsável). Validação automática: {"aprovada" if not erros else "COM ERROS"}{"; avisos: " + "; ".join(avisos) if avisos else ""}. Placa em x={pos_placa[0]}, z={pos_placa[2]} (borda norte), texto: {" / ".join(l.texto_placa)}. {("Entrada principal em x=%d, z=%d." % (entr[0], entr[2])) if entr else "Sem entrada (elemento externo)."} Nível de estranheza: {spec.estranheza}/3. {spec.notas}
"""


def meta_json(spec, l, m, hash_, pos_placa):
    H = l.altura()
    entr = l.pontos.get("entrada")
    return {
        "id": spec.id, "estrutura_bedrock": "sonhe:" + spec.id.lower(), "nome": spec.nome, "categoria": spec.categoria, "pasta": spec.pasta,
        "subcategoria": spec.sub, "uso": spec.uso, "versao": VERSAO,
        "tamanho": {"x": l.W, "y": H, "z": l.D},
        "origem": {"x": 0, "y": 0, "z": 0, "descricao": "canto noroeste, camada de terreno (y=0)"},
        "orientacao": {"frente": "NORTE", "traseira": "SUL", "direita": "LESTE", "esquerda": "OESTE", "rotacao_ao_carregar": "0_degrees"},
        "placa": {"x": pos_placa[0], "y": pos_placa[1], "z": pos_placa[2], "direcao": "norte", "linhas": list(l.texto_placa)},
        "entrada": ({"x": entr[0], "y": entr[1], "z": entr[2]} if entr else None),
        "blocos": m["blocos"], "estados_de_bloco": m["paleta"], "materiais_principais": [{"bloco": b, "qtd": c} for b, c in m["principais"]],
        "estranheza": spec.estranheza, "hash": hash_,
        "auditoria": {"estado": "PENDENTE", "problemas": "", "modificacoes": "", "observacoes": ""},
    }


def json_txt(d):
    return json.dumps(d, ensure_ascii=False, indent=2) + "\n"
