"""Layout da galeria de auditoria: 300 lotes independentes de 48x48 numa grade, uma categoria por bloco de linhas.

Cada lote ocupa uma "unidade" de 56x56 (48 do lote + 4 de rua em cada lado). A estrutura é centralizada no lote, com a FRENTE para o norte.
Mundo plano: bedrock em y=-64, terra em -63 e -62, grama em -61 (GY = -61 é a camada de terreno das estruturas).
"""
from .registro import CATEGORIAS

GY = -61
LOTE = 48
UNIDADE = 56
COLUNAS = 10
CORES = {"HOUSE": "orange", "SHOP": "yellow", "INST": "light_blue", "PLAZA": "lime", "INFRA": "gray", "LIGHT": "white",
         "ARCH": "brown", "FURN": "cyan", "VEG": "green", "AUX": "purple", "SPEC": "magenta"}
SPAWN = (28, GY + 1, -6)


def calcular(metas):
    """metas: dict id -> json de metadados da estrutura. Devolve lista ordenada de lotes (dicts)."""
    lotes = []
    z = 0
    for pre, (_, nome, n) in CATEGORIAS.items():
        ids = sorted(k for k in metas if k.startswith(pre + "_"))
        for i, ident in enumerate(ids):
            m = metas[ident]
            c, r = i % COLUNAS, i // COLUNAS
            ux, uz = c * UNIDADE, z + r * UNIDADE
            w, h, d = m["tamanho"]["x"], m["tamanho"]["y"], m["tamanho"]["z"]
            px = ux + 4 + (LOTE - w) // 2
            pz = uz + 4 + (LOTE - d) // 2
            lotes.append({
                "id": ident, "nome": m["nome"], "pre": pre, "categoria": nome, "ux": ux, "uz": uz, "px": px, "pz": pz,
                "mx": ux + UNIDADE // 2, "mz": uz + 3, "sx": m["placa"]["x"], "w": w, "h": h, "d": d,
                "placa": "|".join(m["placa"]["linhas"]),
                "sinal_estrutura": (px + m["placa"]["x"], GY + 1, pz),
            })
        linhas = (len(ids) + COLUNAS - 1) // COLUNAS
        z += (linhas + 1) * UNIDADE          # uma linha de unidades vazia entre categorias
    return lotes


def mapa_md(lotes):
    out = ["# Mapa da galeria — coordenadas de cada lote\n",
           "Mundo plano; terreno em **y = %d** (pé do jogador em y = %d). Cada lote tem 48×48; a rua ao norte do lote é onde fica o marcador. "
           "Para ir a um lote com cheats: `/tp @s <x> %d <z>` (use os valores da coluna *Marcador*).\n" % (GY, GY + 1, GY + 1),
           "Grade de %d colunas por categoria (56 blocos por unidade). Frente de toda estrutura: NORTE.\n" % COLUNAS]
    atual = None
    for l in lotes:
        if l["pre"] != atual:
            atual = l["pre"]
            out.append("\n## %s (%s)\n\n| ID | Nome | Marcador (x, z) | Estrutura: canto noroeste (x, z) | Tamanho x×y×z |\n|---|---|---|---|---|" % (l["categoria"], atual))
        out.append("| %s | %s | %d, %d | %d, %d | %d×%d×%d |" % (l["id"], l["nome"], l["mx"], l["mz"] - 1, l["px"], l["pz"], l["w"], l["h"], l["d"]))
    return "\n".join(out) + "\n"
