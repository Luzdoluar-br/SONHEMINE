# Madotsuki · bot do Discord do SONHE

Cópia do bot que atende o servidor SONHE (XP, Statz, perfil, Mines, casamento, tíquetes, sugestões, verificação, ponte com o mundo de Minecraft e a conversa com a Madotsuki). Mantida aqui para o SONHE subir **inteiro** pelo repositório SONHEMINE.

> Código idêntico ao do repositório de origem (`Projetos/bot`), com **uma** mudança: o banco `sonhe.db` agora fica em `DATA_DIR` (padrão: pasta atual), para morar no volume do Railway.

## Variáveis (Railway → Variables; nunca commite valores)
| Variável | Para quê |
| --- | --- |
| `BOT_TOKEN` | token do bot Madotsuki |
| `ANTHROPIC_API_KEY` | conversa da Madotsuki |
| `BRIDGE_SECRET` | assina as chamadas addon → bridge (string longa e aleatória; a mesma no addon) |
| `DATA_DIR` | pasta do banco, ex.: `/data` (monte um **Volume** nela) |
| `PORT` | o Railway define sozinho (a bridge HTTP escuta nela) |

## Subir no Railway
1. New Project → Deploy from GitHub → este repositório.
2. **Settings → Root Directory: `bot`** (o `railway.json` e o `requirements.txt` estão aqui dentro).
3. Cadastre as variáveis, crie o Volume em `/data` e faça o deploy.
4. No portal do Discord, deixe ligados os intents **Server Members** e **Message Content**.
5. Confira os logs: o bot deve registrar os comandos e a bridge deve subir na `PORT`.

## Estrutura do servidor
O servidor em si (categorias, canais, mensagens iniciais, organização) está descrito em `../discord/` e foi aplicado com as ferramentas do repositório ANÚBIS.

## Limites
Não foi testado ao vivo daqui: login no Discord, intents e Railway. Os módulos foram importados sem erro e o resto do código é o que já rodava.
