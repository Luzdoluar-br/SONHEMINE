"""Registro das 300 estruturas do Subúrbio de SONHE.

Cada construtor se registra com o decorador `@estrutura(...)`. O gerador (`gerar.py`) cria o `Lote`, chama o construtor, coloca a placa,
finaliza, valida e exporta `.mcstructure` + `.json` + ficha `.md`.
"""
from dataclasses import dataclass, field

# prefixo: (pasta, nome da categoria, quantidade obrigatória)
CATEGORIAS = {
    "HOUSE": ("01_RESIDENCIAS", "RESIDÊNCIAS", 45),
    "SHOP": ("02_COMERCIOS", "COMÉRCIOS", 25),
    "INST": ("03_INSTITUICOES", "INSTITUIÇÕES", 15),
    "PLAZA": ("04_ESPACOS_PUBLICOS", "ESPAÇOS PÚBLICOS", 20),
    "INFRA": ("05_INFRAESTRUTURA_URBANA", "INFRAESTRUTURA URBANA", 35),
    "LIGHT": ("06_ILUMINACAO_SINALIZACAO", "ILUMINAÇÃO E SINALIZAÇÃO", 20),
    "ARCH": ("07_ELEMENTOS_ARQUITETONICOS", "ELEMENTOS ARQUITETÔNICOS", 35),
    "FURN": ("08_MOBILIARIO_URBANO", "MOBILIÁRIO URBANO", 25),
    "VEG": ("09_VEGETACAO", "VEGETAÇÃO", 35),
    "AUX": ("10_ELEMENTOS_COMPLEMENTARES", "ELEMENTOS COMPLEMENTARES", 15),
    "SPEC": ("11_ESTRUTURAS_ESPECIAIS", "ESTRUTURAS ESPECIAIS", 30),
}
USOS = ("COMPLETA", "MODULAR", "AMBIENTAL", "INDIVIDUAL")
TOTAL = sum(v[2] for v in CATEGORIAS.values())      # 300
VERSAO = "1.0.0"


@dataclass
class Spec:
    id: str
    nome: str                     # nome completo (ficha e catálogo)
    sub: str                      # subcategoria
    uso: str                      # COMPLETA | MODULAR | AMBIENTAL | INDIVIDUAL
    W: int                        # largura do lote (x, leste)
    D: int                        # profundidade do lote (z, sul)
    desc: str                     # descrição arquitetônica: o que é, forma, materiais, detalhes (2 a 4 frases, específica)
    finalidade: str               # por que existe
    sensacao: str                 # sensação que deve transmitir
    local: str                    # local recomendado
    placa: tuple                  # (nome curto, descrição linha 1, descrição linha 2) — até 15 caracteres cada
    semente: int = 1
    estranheza: int = 0           # 0 = totalmente familiar ... 3 = claramente estranha
    caracteristicas: str = ""     # características visuais extras (opcional)
    notas: str = ""               # observações de auditoria (opcional)
    fn: object = None
    pedra: str = ""               # preenchido pelo gerador (materiais principais)

    @property
    def prefixo(self):
        return self.id.split("_")[0]

    @property
    def numero(self):
        return int(self.id.split("_")[1])

    @property
    def pasta(self):
        return CATEGORIAS[self.prefixo][0]

    @property
    def categoria(self):
        return CATEGORIAS[self.prefixo][1]


ESTRUTURAS: dict = {}


def estrutura(id, nome, sub, uso, tam, desc, finalidade, sensacao, local, placa, semente=None, estranheza=0, caracteristicas="", notas=""):
    """Decorador. `tam` = (W, D). O construtor recebe o `Lote` já criado (terreno em y=0) e deve construir a estrutura inteira;
    a placa é colocada pelo gerador (use `l.placa_x = x` para escolher o ponto; padrão x=1)."""
    assert id.split("_")[0] in CATEGORIAS, id
    assert uso in USOS, (id, uso)
    assert len(placa) == 3, id

    def deco(fn):
        if id in ESTRUTURAS:
            raise ValueError("ID duplicado: " + id)
        ESTRUTURAS[id] = Spec(id, nome, sub, uso, tam[0], tam[1], desc, finalidade, sensacao, local, tuple(placa),
                              semente if semente is not None else (sum(map(ord, id)) * 7919) % 100000, estranheza, caracteristicas, notas, fn)
        return fn
    return deco


def carregar_todos(estrito=False):
    """Importa todos os módulos de construtores (cada um se registra). Fora do modo estrito, um módulo quebrado vira aviso
    (permite que várias pessoas editem módulos diferentes ao mesmo tempo)."""
    import importlib
    import pkgutil
    import sys
    from . import construtores
    for m in sorted(pkgutil.iter_modules(construtores.__path__), key=lambda m: m.name):
        try:
            importlib.import_module("%s.%s" % (construtores.__name__, m.name))
        except Exception as e:                                   # noqa: BLE001
            if estrito:
                raise
            print("[aviso] módulo %s não carregou: %r" % (m.name, e), file=sys.stderr)
    return ESTRUTURAS


def conferir_contagem():
    """Devolve lista de problemas de contagem por categoria (vazia = exatamente 300 na distribuição oficial)."""
    prob = []
    for pre, (_, nome, n) in CATEGORIAS.items():
        ids = sorted(k for k in ESTRUTURAS if k.startswith(pre + "_"))
        if len(ids) != n:
            prob.append("%s: %d de %d" % (nome, len(ids), n))
        esperados = ["%s_%03d" % (pre, i) for i in range(1, n + 1)]
        faltam = [e for e in esperados if e not in ESTRUTURAS]
        if faltam and len(ids) == n:
            prob.append("%s: IDs fora de sequência (faltam %s)" % (nome, faltam[:5]))
    return prob
