"""Paletas do Subúrbio de SONHE. Cada paleta é uma identidade de material (60% parede · 30% estrutura · 10% acento).

Cores pensadas para a direção criativa: bairro familiar, nostálgico, levemente desbotado (pastéis, tijolo, madeira clara, cobre oxidado).
"""
from .nucleo import pal

# ---- telhados: (escada, laje, bloco cheio) --------------------------------------------------------------------
TELHADOS = {
    "tijolo": ("brick", "brick", "brick_block"),
    "ardosia": ("deepslate_tile", "deepslate_tile", "deepslate_tiles"),
    "pedra": ("stone_brick", "stone_brick", "stone_bricks"),
    "carvalho_escuro": ("dark_oak", "dark_oak", "dark_oak_planks"),
    "abeto": ("spruce", "spruce", "spruce_planks"),
    "barro": ("mud_brick", "mud_brick", "mud_bricks"),
    "cobre": ("cut_copper", "cut_copper", "cut_copper"),
    "cobre_oxidado": ("oxidized_cut_copper", "oxidized_cut_copper", "oxidized_cut_copper"),
    "netherrack": ("nether_brick", "nether_brick", "nether_brick"),
    "granito": ("granite", "granite", "granite"),
    "arenito_vermelho": ("red_sandstone", "red_sandstone", "red_sandstone"),
    "calcario": ("tuff_brick", "tuff_brick", "tuff_bricks"),
    "basalto": ("polished_blackstone", "polished_blackstone", "polished_blackstone"),
    "cerejeira": ("cherry", "cherry", "cherry_planks"),
}

# ---- identidades de parede -------------------------------------------------------------------------------------
# chave: (parede[(bloco,peso)], canto, rodape[(bloco,peso)], trim, madeira da porta/cerca, piso externo, acento)
PAREDES = {
    "creme": ([("smooth_sandstone", 14), ("cut_sandstone", 3), ("calcite", 1)], "stripped_birch_log", [("stone_bricks", 3), ("andesite", 2)], "birch_planks", "birch", "red_terracotta"),
    "branca": ([("white_concrete", 5), ("calcite", 3), ("smooth_quartz", 1)], "stripped_spruce_log", [("polished_andesite", 3), ("stone_bricks", 2)], "spruce_planks", "spruce", "light_blue_terracotta"),
    "rosa_antigo": ([("pink_terracotta", 5), ("white_terracotta", 2), ("calcite", 1)], "stripped_cherry_log", [("polished_diorite", 3), ("diorite", 2)], "white_terracotta", "cherry", "red_terracotta"),
    "azul_palido": ([("light_blue_terracotta", 5), ("white_terracotta", 2), ("calcite", 2)], "stripped_birch_log", [("stone_bricks", 3), ("cobblestone", 1)], "white_concrete", "birch", "brown_terracotta"),
    "menta_cobre": ([("waxed_oxidized_copper", 6), ("waxed_weathered_cut_copper", 1)], "stripped_birch_log", [("polished_andesite", 2), ("stone_bricks", 2)], "birch_planks", "birch", "yellow_terracotta"),
    "amarelo_desbotado": ([("smooth_sandstone", 4), ("yellow_terracotta", 1), ("cut_sandstone", 3)], "stripped_oak_log", [("sandstone", 2), ("stone_bricks", 2)], "oak_planks", "oak", "orange_terracotta"),
    "tijolo": ([("brick_block", 7), ("red_terracotta", 2), ("granite", 1)], "stripped_dark_oak_log", [("stone_bricks", 2), ("cobblestone", 2)], "smooth_quartz", "dark_oak", "dark_oak_planks"),
    "pedra": ([("stone_bricks", 4), ("cobblestone", 2), ("mossy_stone_bricks", 1), ("andesite", 1)], "stripped_spruce_log", [("cobblestone", 3), ("mossy_cobblestone", 1)], "spruce_planks", "spruce", "spruce_planks"),
    "madeira_clara": ([("birch_planks", 5), ("oak_planks", 2), ("stripped_birch_wood", 1)], "stripped_dark_oak_log", [("stone_bricks", 3), ("cobblestone", 2)], "spruce_planks", "spruce", "dark_oak_planks"),
    "madeira_escura": ([("spruce_planks", 5), ("dark_oak_planks", 2), ("stripped_spruce_wood", 1)], "stripped_dark_oak_log", [("cobblestone", 3), ("stone_bricks", 2)], "birch_planks", "dark_oak", "birch_planks"),
    "cinza_moderno": ([("light_gray_concrete", 5), ("smooth_stone", 2), ("white_concrete", 1)], "gray_concrete", [("gray_concrete", 3), ("polished_andesite", 1)], "white_concrete", "birch", "orange_concrete"),
    "grafite": ([("gray_concrete", 5), ("stone", 1), ("polished_andesite", 1)], "black_concrete", [("black_concrete", 3), ("polished_blackstone", 1)], "light_gray_concrete", "dark_oak", "birch_planks"),
    "verde_oliva": ([("green_terracotta", 4), ("lime_terracotta", 1), ("white_terracotta", 2)], "stripped_spruce_log", [("stone_bricks", 3), ("mossy_stone_bricks", 2)], "birch_planks", "spruce", "white_terracotta"),
    "bege_setenta": ([("terracotta", 3), ("smooth_sandstone", 4), ("white_terracotta", 1)], "stripped_dark_oak_log", [("brick_block", 3), ("stone_bricks", 1)], "oak_planks", "oak", "brown_terracotta"),
    "branca_tijolo": ([("white_concrete", 4), ("calcite", 3), ("brick_block", 1)], "stripped_dark_oak_log", [("brick_block", 4), ("red_terracotta", 1)], "dark_oak_planks", "dark_oak", "brick_block"),
    "lilas_palido": ([("pink_terracotta", 2), ("white_terracotta", 4), ("calcite", 2), ("purple_terracotta", 1)], "stripped_cherry_log", [("diorite", 2), ("polished_diorite", 2)], "white_concrete", "cherry", "purple_terracotta"),
    "areia": ([("sandstone", 3), ("smooth_sandstone", 4), ("cut_sandstone", 2)], "stripped_acacia_log", [("sandstone", 1), ("cut_sandstone", 2)], "acacia_planks", "acacia", "red_sandstone"),
    "tuff": ([("tuff_bricks", 5), ("polished_tuff", 3), ("tuff", 1)], "stripped_pale_oak_log", [("tuff", 2), ("polished_tuff", 2)], "pale_oak_planks", "pale_oak", "pale_oak_planks"),
}

PISOS = {
    "tabua": [("oak_planks", 3), ("birch_planks", 2), ("spruce_planks", 1)],
    "tabua_escura": [("dark_oak_planks", 4), ("spruce_planks", 2)],
    "ceramica": [("white_terracotta", 3), ("smooth_quartz", 2), ("calcite", 1)],
    "xadrez": [("white_concrete", 1), ("light_gray_concrete", 1)],
    "tapete": [("oak_planks", 2), ("birch_planks", 2)],
}

VIDROS = {"comum": "glass_pane", "branco": "white_stained_glass_pane", "azul": "light_blue_stained_glass_pane", "cinza": "gray_stained_glass_pane"}

CAL_CALCADA = [("stone", 4), ("polished_andesite", 3), ("andesite", 1)]
CAL_RUA = [("gray_concrete", 5), ("black_concrete", 1), ("gray_concrete_powder", 0)]
GRAMA = "grass_block"


def paleta_parede(nome, semente):
    p, canto, rodape, trim, madeira, acento = PAREDES[nome]
    return {
        "parede": pal(p, semente), "canto": canto, "rodape": pal(rodape, semente + 1), "trim": trim, "madeira": madeira,
        "acento": acento, "nome": nome,
    }


def telhado(nome):
    e, l, c = TELHADOS[nome]
    return {"esc": e, "laj": l, "cheio": c, "nome": nome}
