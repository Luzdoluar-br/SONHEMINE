"""06 — ILUMINAÇÃO E SINALIZAÇÃO (LIGHT_001 … LIGHT_020): postes, luminárias, semáforos, placas de trânsito feitas de blocos,
sinalização de estacionamento e comercial, elementos de orientação urbana. Peças pequenas sobre pedestal de calçada.
Placas de trânsito NUNCA usam blocos *_sign: são concreto/terracota/lã (a única *_sign é a placa de identificação do gerador)."""
from ..registro import estrutura
from ..apoio_pecas import *  # noqa: F401,F403
from ..apoio_pecas import M, L, O, S, N, esc, laj, tronco, lanterna, cerca_nome, pal, B, folha


def _botao(l, x, y, z, face=2):
    """Botão de pedra preso a um bloco; face = direção do rosto (2 norte, 3 sul, 4 oeste, 5 leste)."""
    l.ponto(x, y, z, (M + "stone_button", {"button_pressed_bit": False, "facing_direction": face}))


# ================================================================================================================= LIGHT_001
@estrutura("LIGHT_001", "Poste pescoço de ganso de ferro fundido", "Poste de rua", "INDIVIDUAL", (7, 7),
           desc="Poste de rua de ferro fundido (blackstone polido) com plinto escalonado, colar decorativo e pescoço de ganso que se curva sobre a calçada "
                "até uma lanterna pendurada. O topo do fuste termina em tampa de laje e o braço tem uma escada de ponta para dar o gancho clássico.",
           finalidade="Iluminar a calçada com a silhueta mais reconhecível de rua antiga: o pescoço de ganso.",
           sensacao="Rua tranquila ao entardecer; a luz amarela cai sobre a calçada limpa.",
           local="Beira de calçada, a cada 12 a 15 blocos, nas ruas residenciais.",
           placa=("Poste ganso", "Ferro fundido", "com lanterna"))
def light_001(l):
    l.placa_x = 1
    pedestal(l, "pedra", 1, 1, 5, 5, meio_fio="smooth_stone")
    x = z = 3
    l.ponto(x, 1, z, "polished_blackstone")
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            if (dx, dz) != (0, 0):
                l.ponto(x + dx, 1, z + dz, laj("polished_blackstone"))
    col(l, x, z, 2, 3, "polished_blackstone_wall")
    l.ponto(x, 4, z, "chiseled_polished_blackstone")
    col(l, x, z, 5, 9, "polished_blackstone_wall")
    l.ponto(x, 9, z, "chiseled_polished_blackstone")
    l.ponto(x, 10, z, "polished_blackstone_wall")
    l.ponto(x, 11, z, (M + "lightning_rod", {"facing_direction": 1, "powered_bit": False}))
    l.ponto(x, 10, z - 1, "polished_blackstone_wall")
    l.ponto(x, 10, z - 2, "polished_blackstone_wall")
    l.ponto(x, 9, z - 1, esc("polished_blackstone", S, True))
    lamp_pend(l, x, 9, z - 2)


# ================================================================================================================= LIGHT_002
@estrutura("LIGHT_002", "Poste clássico de lanterna em madeira", "Poste de rua", "INDIVIDUAL", (7, 7),
           desc="Poste de praça de madeira de abeto sobre base de tijolo de pedra, com fuste de tronco descascado e uma lanterna de verdade presa dentro "
                "de uma gaiola de vidraça com telhadinho de escadas de abeto e uma pequena lanterna no pico. A base tem degrau de laje.",
           finalidade="Luz de praça e de calçada larga, com ar de lampião antigo.",
           sensacao="Aconchego e memória: lembra os lampiões de praça de cidade pequena.",
           local="Praças, calçadões e entradas de parque.",
           placa=("Poste lampiao", "Madeira e vidro", "lanterna dentro"))
def light_002(l):
    l.placa_x = 1
    pedestal(l, "lajota", 1, 1, 5, 5, meio_fio="stone_bricks")
    x = z = 3
    l.caixa(2, 1, 2, 4, 1, 4, "stone_bricks")
    l.ponto(x, 1, z, "chiseled_stone_bricks")
    l.caixa(x, 2, z, x, 2, z, "stone_brick_wall")
    col(l, x, z, 3, 6, tronco("stripped_spruce_log", "y"))
    l.ponto(x, 7, z, lj("spruce_planks", True))
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            if (dx, dz) == (0, 0):
                continue
            l.ponto(x + dx, 8, z + dz, "glass_pane")
    l.ponto(x, 8, z, lanterna(False))
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            if (dx, dz) == (0, 0):
                l.ponto(x, 9, z, "spruce_planks")
            elif dx == 0:
                l.ponto(x, 9, z + dz, esc("spruce", S if dz < 0 else N))
            elif dz == 0:
                l.ponto(x + dx, 9, z, esc("spruce", L if dx < 0 else O))
            else:
                l.ponto(x + dx, 9, z + dz, laj("spruce"))
    l.ponto(x, 10, z, laj("spruce"))
    l.ponto(x, 11, z, lanterna(False))
    for dx in (-1, 1):
        for dz in (-1, 1):
            l.ponto(x + dx, 7, z + dz, "air")


# ================================================================================================================= LIGHT_003
@estrutura("LIGHT_003", "Poste duplo de carvalho escuro", "Poste de rua", "INDIVIDUAL", (11, 7),
           desc="Poste de carvalho escuro com travessa em T que sustenta duas lanternas penduradas, uma de cada lado, apoiadas em mãos-francesas de escada. "
                "A base é de pedregulho com musgo e o fuste tem anel de laje a meia altura.",
           finalidade="Iluminar de uma só vez os dois lados de uma esquina ou de um canteiro central.",
           sensacao="Simetria calma de bairro bem cuidado; luz quente nos dois lados da rua.",
           local="Canteiro central, esquinas e divisa entre duas calçadas.",
           placa=("Poste duplo", "Carvalho escuro", "2 lanternas"))
def light_003(l):
    l.placa_x = 1
    pedestal(l, "pedrisco", 3, 1, 7, 5, meio_fio="mossy_cobblestone")
    x, z = 5, 3
    l.caixa(4, 1, 2, 6, 1, 4, "cobblestone")
    l.ponto(x, 1, z, "mossy_cobblestone")
    col(l, x, z, 2, 3, "cobblestone_wall")
    col(l, x, z, 4, 8, tronco("dark_oak_log", "y"))
    l.ponto(x, 6, z, "stripped_dark_oak_log")
    for dx in (-1, 1):
        l.ponto(x + dx, 6, z, laj("dark_oak", True))
    for dx in (-1, 1):
        for k in (1, 2, 3):
            l.ponto(x + dx * k, 9, z, "dark_oak_planks" if k < 3 else "dark_oak_fence")
        l.ponto(x + dx * 3, 9, z, lj("dark_oak_planks"))
        l.ponto(x + dx, 8, z, esc("dark_oak", O if dx > 0 else L, True))
        lamp_pend(l, x + dx * 3, 8, z)
    l.ponto(x, 9, z, "dark_oak_planks")
    l.ponto(x, 10, z, laj("dark_oak"))


# ================================================================================================================= LIGHT_004
@estrutura("LIGHT_004", "Poste de concreto moderno com sensor ao contrário", "Poste de rua", "INDIVIDUAL", (9, 7),
           desc="Poste moderno de concreto cinza-claro, fuste liso com cinta de pedra polida, braço reto em laje de andesito polido e luminária de "
                "lanterna-do-mar embutida sob o braço. No topo há um sensor de luz do dia instalado de cabeça para baixo.",
           finalidade="Iluminação pública sóbria de rua nova; aqui o sensor foi montado errado e a luminária só acende de dia.",
           sensacao="Funcional e limpo, com uma falha de bairro: a luz acesa ao meio-dia e apagada à noite.",
           local="Avenidas e ruas novas do bairro.",
           placa=("Poste moderno", "Concreto cinza", "acende de dia"), estranheza=1)
def light_004(l):
    l.placa_x = 1
    pedestal(l, "concreto", 2, 1, 6, 5, meio_fio="stone_bricks")
    x, z = 4, 3
    l.caixa(3, 1, 2, 5, 1, 4, "polished_andesite")
    l.ponto(x, 2, z, "stone_bricks")
    col(l, x, z, 3, 8, "light_gray_concrete")
    l.ponto(x, 5, z, "polished_andesite")
    l.ponto(x, 9, z, "light_gray_concrete")
    for k in (1, 2, 3):
        l.ponto(x, 9, z - k, laj("polished_andesite"))
    l.ponto(x, 10, z, "daylight_detector_inverted")
    l.ponto(x, 8, z - 1, "sea_lantern")
    l.ponto(x, 8, z - 2, "sea_lantern")
    l.ponto(x, 8, z - 3, "sea_lantern")
    l.ponto(x, 9, z - 3, "polished_andesite")
    l.ponto(x, 9, z - 4, "air")


# ================================================================================================================= LIGHT_005
@estrutura("LIGHT_005", "Balizadores de jardim ao longo do caminho", "Luminária baixa", "AMBIENTAL", (9, 9),
           desc="Caminho sinuoso de lajotas com cinco balizadores baixos de alturas diferentes: coluna de pedra com lanterna, coluna de tronco com vela "
                "acesa e cilindros de laje com lanterna-do-mar. Os canteiros de tulipas e musgo acompanham a curva.",
           finalidade="Marcar o caminho do jardim à noite sem ofuscar: luz baixa, quente e espalhada.",
           sensacao="Quintal bem cuidado; passeio lento de fim de tarde.",
           local="Jardins de casas, entradas de condomínio e caminhos de parque.",
           placa=("Balizadores", "Luz de jardim", "5 pontos baixos"))
def light_005(l):
    l.placa_x = 0
    chao(l, 1, 1, 7, 7, [("moss_block", 2), ("grass_block", 3)], 7)
    caminho = [(4, 1), (4, 2), (3, 3), (3, 4), (4, 5), (5, 6), (5, 7)]
    for (x, z) in caminho:
        l.ponto(x, 0, z, pal([("stone_bricks", 3), ("smooth_stone", 2), ("polished_andesite", 1)], x * 3 + z))
        l.ponto(x + 1 if x < 5 else x - 1, 0, z, pal([("stone_bricks", 3), ("smooth_stone", 2), ("polished_andesite", 1)], x + z * 5))
    for (x, z) in ((2, 5), (2, 6), (6, 3), (6, 4)):
        l.ponto(x, 0, z, "coarse_dirt")
        l.ponto(x, 1, z, M + l.rnd.choice(["pink_tulip", "white_tulip", "azure_bluet", "cornflower"]))
    # 1: coluna de pedra com lanterna
    col(l, 2, 2, 1, 2, "stone_brick_wall")
    l.ponto(2, 3, 2, lanterna(False))
    # 2: coluna de tronco com vela
    col(l, 6, 2, 1, 1, tronco("stripped_birch_log", "y"))
    l.ponto(6, 2, 2, (M + "candle", {"candles": 1, "lit": True}))
    # 3: cilindro baixo de laje com sea lantern
    l.ponto(2, 1, 4, "stone_bricks")
    l.ponto(2, 2, 4, "sea_lantern")
    l.ponto(2, 1, 3, laj("stone_brick"))
    # 4 e 5
    col(l, 6, 5, 1, 2, "stone_brick_wall")
    l.ponto(6, 3, 5, lanterna(False))
    l.ponto(3, 1, 7, "stone_bricks")
    l.ponto(3, 2, 7, "sea_lantern")
    l.ponto(7, 1, 7, tronco("stripped_birch_log", "y"))
    l.ponto(7, 2, 7, (M + "candle", {"candles": 2, "lit": True}))


# ================================================================================================================= LIGHT_006
@estrutura("LIGHT_006", "Poste de madeira com fiação e transformador", "Poste com fiação", "INDIVIDUAL", (11, 7),
           desc="Poste de concessionária de tronco de abeto com cruzeta de duas tábuas, isoladores de concreto branco, fios de corrente que descem "
                "até os postes vizinhos, um transformador cinza-ferro e uma luminária de braço curto. A base tem calço de cascalho.",
           finalidade="Distribuição de energia e iluminação de rua nos bairros de postes de madeira.",
           sensacao="Paisagem de bairro sem pressa: fios no céu, sol baixo e silêncio.",
           local="Calçadas de ruas residenciais mais antigas.",
           placa=("Poste de rede", "Fios e transf.", "madeira"))
def light_006(l):
    l.placa_x = 1
    pedestal(l, "pedrisco", 3, 1, 7, 5, meio_fio="andesite")
    x, z = 5, 3
    l.caixa(4, 1, 2, 6, 1, 4, "gravel")
    col(l, x, z, 1, 12, tronco("spruce_log", "y"))
    for dx in (-2, -1, 1, 2):
        l.ponto(x + dx, 10, z, "spruce_planks")
    l.ponto(x, 11, z, "spruce_planks")
    # isoladores (brancos) e fios
    for dx in (-2, 0, 2):
        l.ponto(x + dx, 11, z, "white_concrete")
    corrente_h(l, 2, 8, 12, z)
    for xx in (0, 1, 9, 10):
        l.ponto(xx, 11, z, (M + "iron_chain", {"pillar_axis": "x"}))
    l.ponto(0, 10, z, (M + "iron_chain", {"pillar_axis": "x"}))
    l.ponto(10, 10, z, (M + "iron_chain", {"pillar_axis": "x"}))
    for dx in (-2, 2):
        l.ponto(x + dx, 12, z, "white_concrete")
    l.ponto(x, 12, z, "white_concrete")
    # transformador
    l.ponto(x + 1, 8, z, "iron_block")
    l.ponto(x + 1, 7, z, "iron_block")
    l.ponto(x + 1, 9, z, "polished_andesite")
    # luminária de braço curto para a rua
    l.ponto(x, 8, z - 1, "spruce_planks")
    l.ponto(x, 8, z - 2, "spruce_fence")
    lamp_pend(l, x, 7, z - 2)
    # degraus de acesso (ferragens)
    for y in (3, 5, 7):
        l.ponto(x - 1, y, z, "iron_bars")
