"""05 — INFRAESTRUTURA URBANA (INFRA_001 … INFRA_035).

PERFIL DE RUA COMUM A TODAS AS PEÇAS (ver apoio_infra.py): módulo de 16x16; rua leste-oeste atravessa as bordas oeste/leste em z = 4..12
(faixa central em z = 8); rua norte-sul atravessa as bordas norte/sul em x = 4..12 (faixa central em x = 8); calçada e meio-fio em lajes
de meia altura (y=1) fora dessa faixa; o asfalto fica em y=0.
"""
from ..registro import estrutura
from ..nucleo import M, L, O, S, N, B, pal, esc, laj, folha, tronco, lanterna, OPOSTO, VEC
from .. import plantas as PL
from ..apoio_infra import *            # noqa: F401,F403


@estrutura("INFRA_001", "Rua local reta de mão dupla (leste-oeste)", "Trecho de rua", "MODULAR", (16, 16),
           desc="Módulo reto de rua residencial de mão dupla no sentido leste-oeste: asfalto cinza-escuro com remendos mais claros, faixa central "
                "amarela tracejada, sarjetas de concreto claro, meio-fio de pedra lisa e calçada de lajotas elevada meio bloco. A pista (9 blocos, "
                "z = 4 a 12) cruza as bordas oeste e leste exatamente na mesma posição, para emendar com outros módulos.",
           finalidade="Peça-base para montar quarteirões: repetida em fila forma uma rua inteira.",
           sensacao="Rua de domingo à tarde: limpa, vazia e silenciosa.",
           local="Entre quadras residenciais; emenda com INFRA_002 e cruzamentos.", placa=("Rua local", "Leste-Oeste", "Pista z 4-12"))
def infra_001(l):
    l.placa_x = 2
    e = Estilo(1, calcada="cinza", fio="liso", asfalto="comum", linha="tracejada")
    modulo(l, 0, 0, "WE", e)
    poste(l, 5, 14, d=N)
    poste(l, 11, 1, d=S)
    PL.arvore(l, 13, 0, "jovem")


@estrutura("INFRA_006", "Cruzamento em X com faixas de pedestres", "Cruzamento", "MODULAR", (16, 16),
           desc="Cruzamento de duas ruas de mão dupla em um módulo 16x16: quatro cantos de calçada com meio-fio arredondado, faixas de pedestres "
                "brancas nas quatro bocas e linhas de retenção. As quatro pistas entram nas bordas em z = 4..12 (oeste/leste) e x = 4..12 (norte/sul).",
           finalidade="Nó de encontro de ruas.", sensacao="Esquina movimentada que nunca está movimentada.",
           local="Centro de quadras.", placa=("Cruzamento X", "4 bocas", "Faixas"))
def infra_006(l):
    l.placa_x = 1
    e = Estilo(2, calcada="tijolo", fio="liso", asfalto="comum", linha="tracejada")
    modulo(l, 0, 0, "NESW", e, zebra="todas")


@estrutura("INFRA_007", "Cruzamento em T (ramal para o sul)", "Cruzamento", "MODULAR", (16, 16),
           desc="Cruzamento em T de 16x16: a pista de mão dupla corre de oeste a leste e um ramal sai para o sul, com asfalto gasto, faixa central tracejada, meio-fio e calçada de pedra nos quatro cantos. A pista cruza as bordas oeste, leste e sul nas mesmas posições das demais peças modulares de 16 blocos.",
           finalidade="Permite abrir uma rua lateral a partir de uma rua principal, para emendar quarteirões do bairro.",
           sensacao="Tranquilidade de rua pouco movimentada, com asfalto já desgastado pelo tempo.", local="Encontro de rua principal com rua residencial.",
           placa=("Cruzamento T", "Ramal sul", "Pista z 4-12"))
def infra_007(l):
    l.placa_x = 2
    e = Estilo(3, calcada="pedra", fio="pedra", asfalto="gasto", linha="tracejada")
    modulo(l, 0, 0, "WES", e)


@estrutura("INFRA_008", "Esquina em L com rampa", "Esquina", "MODULAR", (16, 16),
           desc="Esquina em L de 16x16 em que a rua vem do oeste e dobra para o sul, com asfalto novo, faixa central tracejada, meio-fio branco, calçada cinza arredondada na curva e rampa de acesso rebaixada para pedestres. A pista cruza as bordas oeste e sul nas mesmas posições das peças modulares de 16 blocos.",
           finalidade="Faz a rua virar noventa graus sem cruzamento, fechando o contorno de um quarteirão.",
           sensacao="Calma de esquina arborizada, com a ideia de que a rua continua além do que se vê.", local="Esquina de quarteirão residencial.",
           placa=("Esquina L", "Oeste-Sul", "Rampa"))
def infra_008(l):
    l.placa_x = 2
    e = Estilo(4, calcada="cinza", fio="branco", asfalto="novo", linha="tracejada")
    modulo(l, 0, 0, "WS", e)
