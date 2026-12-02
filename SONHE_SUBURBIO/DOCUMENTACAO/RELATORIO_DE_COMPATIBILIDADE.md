# Relatório de compatibilidade

| Item | Valor | Confiança |
|---|---|---|
| Alvo | Minecraft Bedrock **1.26.x** (estável em 27/11/2026: 1.26.66.1) | planejado, **não testado no jogo** |
| `min_engine_version` dos pacotes | 1.21.100 | declarado |
| Formato das estruturas | `.mcstructure`, `format_version 1`, paleta `version 18161159`, camada de blocos + camada de líquidos (`-1`) | formato que o jogo do dono já carregou (Vila Pedra-Musgo, 62×33×59) |
| Entidade de bloco das placas | `Sign` com `FrontText/BackText`, `IsWaxed` | **não provado no jogo**; a galeria confere e corrige o texto pela Script API |
| Blocos | somente IDs e estados da lista oficial de 1.466 blocos (bedrock-samples) | verificado por código |
| Experimentos | nenhum necessário (sem blocos de "vanilla shapes", sem beta) | verificado por código |
| Script API | `@minecraft/server` **2.0.0** e `@minecraft/server-ui` **2.0.0** (estáveis) | tipos conferidos com `tsc`; **não executado no jogo** |
| Pacotes | Biblioteca (dados), Catálogo (script, depende da Biblioteca), Galeria (script, só no mundo) | manifests validados |
| Mundo da galeria | superflat (bedrock, 2 de terra, grama; terreno em y = −61), criativo, cheats ligados; `level.dat` com os tipos NBT de um mundo real do jogo 1.26.63 | **não aberto no jogo** |
| Android | sem aparelho para testar; os arquivos não dependem de caminhos do computador | não testado |
| Windows (cliente) | instalado nesta máquina, mas não pôde ser operado automaticamente | não testado |
| Servidor | a Biblioteca deve servir a qualquer Bedrock Dedicated Server 1.21.100+ | não testado |

Riscos conhecidos: (a) a Script API 2.0.0 precisa estar disponível na versão instalada (se não estiver, a Biblioteca continua funcionando por comando e função); (b) a escrita da entidade de bloco das placas; (c) a construção automática da galeria depende de `tickingarea` e `structure load` dentro do jogo.
