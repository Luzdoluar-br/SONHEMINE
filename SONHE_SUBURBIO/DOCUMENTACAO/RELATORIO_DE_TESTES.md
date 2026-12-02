# Relatório de testes

**Estado na entrega: ENTREGA PARCIAL — 23 das 300 estruturas.** Os pacotes foram montados com as estruturas prontas; as demais ainda serão feitas.

## O que foi testado AUTOMATICAMENTE (por código, sem abrir o Minecraft)
Resultado completo e atualizável: `SONHE_SUBURBIO/TESTES/RESULTADOS_AUTOMATIZADOS.md` (rodar `python -I ferramentas/testes.py --parcial`).
Última execução: **135 verificações, 135 aprovadas, 0 reprovadas**.

| Grupo | O que confere |
|---|---|
| Estruturas (23 arquivos `.mcstructure` relidos do disco) | arquivo legível; dimensões = metadados; origem (0,0,0); terreno completo em y=0; IDs e estados de bloco oficiais; peças soltas; portas; placa na borda norte virada ao norte (`ground_sign_direction=8`), texto = metadado, ≤ 4 linhas, ≤ 15 caracteres e ≤ 84 px por linha; porta de entrada `north`; folhas persistentes; sem `bed`; sem duplicatas nem quase-duplicatas |
| Geração (ao criar cada estrutura) | acesso a pé a todas as salas a partir da entrada; luz em cada sala; auditoria E-01…E-31 |
| Documentação | 16 campos obrigatórios em cada ficha; sem texto genérico |
| Pacotes | `.mcaddon` e `.mcworld` com zip íntegro; sem caminhos absolutos; estruturas idênticas (SHA-256) às da biblioteca; uma função por estrutura; manifests (UUIDs válidos e únicos, versão, dependências resolvidas, módulos estáveis); `level.dat` relido (mundo plano, criativo, cheats, sem experimentos); `db/` vazio com checksum CRC32C do registro do MANIFEST |
| Galeria | lotes sem sobreposição; cada estrutura dentro do lote de 48×48; IDs únicos |
| Scripts | `tsc` contra os tipos OFICIAIS de `@minecraft/server` 2.0.0 e `@minecraft/server-ui` 2.0.0 (zero erros); 12 testes de lógica com a API **simulada** (comandos emitidos, coordenadas, `0_degrees`, desfazer, progresso, retomada, falha de carregamento) |

## O que NÃO foi testado (e por quê)
**Nada foi testado dentro do Minecraft.** Em especial **não** foram verificados no jogo:
1. Importação do `.mcaddon` e do `.mcworld` (no Android ou em qualquer outro dispositivo).
2. Carregamento real das estruturas (`/structure load sonhe:...`) e a orientação depois de carregar.
3. Texto das placas (entidade de bloco `Sign` gravada no arquivo) e se cabe na largura da placa no jogo.
4. Comportamento da Script API (bússola, menus, teleporte, construção automática da galeria): só foi testada com API simulada e tipos.
5. Abertura do `level.dat`/`db` gerados para o mundo da galeria.
6. Compatibilidade com Android (nenhum aparelho disponível).

O servidor dedicado oficial da Mojang (Bedrock Dedicated Server 1.26.66.1) foi baixado para testar no motor real, mas **a execução foi bloqueada pelo sistema de permissões do ambiente**. Fica como o primeiro passo da próxima etapa (ver `LIMITACOES_CONHECIDAS.md`).
