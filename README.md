# SONHEMINE — Subúrbio de SONHE

Biblioteca de estruturas do primeiro ambiente de SONHE (Minecraft Bedrock), com add-on e galeria de auditoria.

## Estado: ENTREGA PARCIAL (38 de 300 estruturas)
Veja `SONHE_SUBURBIO/DOCUMENTACAO/LIMITACOES_CONHECIDAS.md`. **Nada foi testado dentro do Minecraft ainda.**

* **`ENTREGAS/SONHE_SUBURBIO.mcaddon`**: Biblioteca de estruturas + Catálogo (abrir com o Minecraft para importar).
* **`ENTREGAS/SONHE_SUBURBIO_GALERIA.mcworld`**: mundo plano que se constrói sozinho com os lotes.
* Instalação no Android: `SONHE_SUBURBIO/DOCUMENTACAO/MANUAL_INSTALACAO_ANDROID.md`.

## Estrutura
```
SONHE_SUBURBIO/DOCUMENTACAO/          catálogo, padrões, guia de auditoria, manuais, relatórios
SONHE_SUBURBIO/ESTRUTURAS/            11 categorias; cada estrutura = .mcstructure + .md (ficha) + .json (metadados)
SONHE_SUBURBIO/GALERIA_DE_AUDITORIA/  mapa dos lotes
SONHE_SUBURBIO/ADDON/                 código-fonte dos pacotes (Biblioteca, Catálogo, Galeria)
SONHE_SUBURBIO/TESTES/                resultados e testes dos scripts
ferramentas/                          gerador (Python), validação, build do add-on, testes
ENTREGAS/                             .mcaddon e .mcworld
```

## Próximos passos
1. Completar as 277 estruturas restantes (módulos em `ferramentas/sonhe/construtores/`; guia em `ferramentas/sonhe/LEIA-ME.md`).
2. Testar no motor real (servidor dedicado + cliente): placas, orientação, construção da galeria.
3. `python -I ferramentas/gerar.py --all`, depois `ferramentas/docs.py`, `ferramentas/build_addon.py` e `ferramentas/testes.py`.

Úteis: `python -I ferramentas/ver.py --folha HOUSE` (folhas de contato) e `python -I ferramentas/ver.py HOUSE_001 frente c0` (fotos e plantas).
