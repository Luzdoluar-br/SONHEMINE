# ADDONS · packs do jogo (SONHE)

Código que roda **dentro do Minecraft Bedrock**. Copiado do repositório de origem do bot (`Projetos/bot/ADDONS`) para o SONHEMINE na etapa 2, para o projeto inteiro viver num lugar só. O repositório de origem não foi alterado.

| Pack | O que faz |
| --- | --- |
| `SonheBridge_BP` | Ponte com o Discord: chat, mortes, entrada/saída, `!vincular`, rank/tag vindos do cargo, pedido de inventário, heartbeat do mundo. Precisa de `@minecraft/server-net`. |
| `SonheChat_BP` + `SonheChat_RP` | Boas-vindas com contagem de jogadores e chat com Rank e Tag. Roda sem internet. |
| `SonheMenu_BP` + `SonheMenu_RP` | Menu do jogador: perfil, estatísticas, conquistas, diário, casa, inventário e **Auction House** (`docs/AUCTION_HOUSE.md`). |

Os packs do **Subúrbio** (biblioteca de estruturas, catálogo e galeria) ficam em `SONHE_SUBURBIO/ADDON/` e têm build próprio.

## Segredo da ponte (importante)
`SonheBridge_BP/scripts/main.js` e `SonheMenu_BP/scripts/auction.js` precisam de `BRIDGE_URL` e `BRIDGE_SECRET`. **No repositório ficam só os placeholders**, e `ferramentas/testes_addons.py` falha se alguém commitar um valor real.

Para gerar os packs já prontos, **sem editar JavaScript** e sem deixar o segredo no repositório:

```
set BRIDGE_URL=https://seu-app.up.railway.app
set BRIDGE_SECRET=o mesmo valor da variável BRIDGE_SECRET do Railway
python -I ferramentas/build_packs.py --personalizar
```
Sai em `_saida/jogo/` (ignorada pelo git): um `.mcpack` por pack e o `SONHE_JOGO.mcaddon` com tudo. Sem `--personalizar`, o build vai para `ENTREGAS/` com os placeholders.

## Conferir sem abrir o jogo
```
python -I ferramentas/testes_addons.py
```
Confere manifests (UUIDs únicos, dependências entre packs, entradas de script), a sintaxe de todo o JavaScript (`node --check`), que o segredo é só placeholder e roda as defesas do pack da ponte em node. **Isso não prova que funciona no Minecraft.**

## Defesas do pack da ponte (etapa 2)
Tudo que chega da fila do bot é validado antes de virar mensagem ou comando: sem `§`, sem caracteres de controle ou de inversão de leitura, tamanho limitado; nome de jogador só com `A-Z a-z 0-9 espaço . _ -`; rank/tag só inteiros de 0 a 20 e só nos dois objetivos conhecidos. O `SonheChat_BP` também tira `§` do que o jogador digita.

## Riscos conhecidos
- Os packs de jogo dependem de módulos **beta** (`@minecraft/server 2.10.0-beta`, `server-ui 2.2.0-beta`, `server-net 1.0.0-beta`). Uma atualização do Bedrock pode quebrá-los; o pack da ponte é separado de propósito para que só ele falhe se `server-net` não estiver liberado.
- O segredo fica no JavaScript do pack no host do Minecraft. Se o host permitir, `@minecraft/server-admin` (`secrets`) é o caminho melhor; fica como melhoria futura.
