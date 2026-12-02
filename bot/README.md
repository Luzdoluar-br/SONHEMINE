# Madotsuki · bot do Discord do SONHE

Cópia do bot que atende o servidor SONHE (XP, Statz, perfil, Mines, casamento, tíquetes, sugestões, verificação, ponte com o mundo de Minecraft e a conversa com a Madotsuki). Mantida aqui para o SONHE subir **inteiro** pelo repositório SONHEMINE.

> Código quase idêntico ao do repositório de origem (`Projetos/bot`). Mudanças: o banco `sonhe.db` fica em `DATA_DIR` (padrão: pasta atual), para morar no volume do Railway; e as variáveis são lidas **como na Kiza** (tolerando espaço sobrando ao colar no painel, chave da IA em `CEREBRO_API_KEY` ou `ANTHROPIC_API_KEY`, modelo em `CEREBRO_MODELO`). Sem chave da IA o bot sobe e só a conversa fica desligada.

## Variáveis (Railway → Variables; nunca commite valores)
| Variável | Para quê |
| --- | --- |
| `BOT_TOKEN` (ou `DISCORD_TOKEN`) | token do bot Madotsuki. Sem ele o bot encerra com a mensagem «Falta a variável BOT_TOKEN» |
| `CEREBRO_API_KEY` (ou `ANTHROPIC_API_KEY`) | conversa da Madotsuki (mesmo esquema da Kiza; se as duas existirem, vale `CEREBRO_API_KEY`) |
| `CEREBRO_MODELO` | opcional: modelo da conversa (padrão `claude-sonnet-5-5`; `claude-haiku-5-5` é bem mais barato). Se começar com outra coisa que não `claude-`, vale só para o provedor principal da cadeia |
| `GOOGLE_API_KEY`, `NVIDIA_API_KEY`, `GROQ_API_KEY`, `OPENROUTER_API_KEY`, `VERCEL_AI_GATEWAY_KEY` | opcionais: provedores gratuitos da **cadeia de reserva**, o mesmo sistema da Kiza (pasta `cerebro/`). Só entram os que têm chave |
| `CEREBRO_PROVEDOR`, `CEREBRO_FALLBACKS` | opcionais: provedor principal da cadeia e reservas em ordem (`provedor:modelo,provedor,...`) |

**Como a conversa escolhe quem responde:** a Anthropic vai primeiro (se há chave viva); se falha, entra a cadeia de provedores. Sem chave da Anthropic, a cadeia é o cérebro todo. Sem nenhuma chave, a Madotsuki manda uma frase curta de erro. Chave recusada, limite de uso ou falta de crédito pausam a Anthropic sozinhos, e a cadeia segue.

**Dica (Railway):** para não colar a mesma chave duas vezes, use referência de variável entre serviços do mesmo projeto, por exemplo `GOOGLE_API_KEY=${{NomeDoServiçoDaKiza.GOOGLE_API_KEY}}`.
| `BRIDGE_SECRET` | assina as chamadas addon → bridge (string longa e aleatória; a mesma no addon) |
| `DATA_DIR` | pasta do banco, ex.: `/data` (monte um **Volume** nela) |
| `PORT` | o Railway define sozinho (a bridge HTTP escuta nela) |

## Subir no Railway
1. New Project → Deploy from GitHub → este repositório.
2. **Settings → Root Directory: `bot`** (o `railway.json` e o `requirements.txt` estão aqui dentro).
3. Cadastre as variáveis, crie o Volume em `/data` e faça o deploy.
4. No portal do Discord, deixe ligados os intents **Server Members** e **Message Content**.
5. Confira os logs: o bot deve registrar os comandos e a bridge deve subir na `PORT`.

## /setup (só Direção)
Menu efêmero com botões (administrador do Discord, cargo ANÚBIS ou Direção):
- **🔎 Diagnóstico:** canais e cargos de `config.py` existem?, permissões do bot, cargo do bot acima dos cargos que ele dá, intents, banco/`DATA_DIR`, cérebro, `BRIDGE_SECRET`, painéis ainda no lugar. Só nomes e contagens; nenhuma chave.
- **📖 Leia-antes** (diretrizes + aceite), **🎫 Painel de Registro**, **📼 Painel de avisos** (botões dos cargos Aviso: Registros / Aviso: Passagens) e **🚀 Publicar tudo**.
- **Idempotente:** o ID de cada mensagem fica na tabela `estado` (`setup:*`); publicar de novo **edita** a anterior. Se uma foi apagada, posta um conjunto novo e avisa; o bot nunca apaga o que sobrou.
- O painel de avisos vai para `CHANNEL_AUTOCARGO_ID` (config) ou, se for 0, para o canal onde o `/setup` foi usado.
- Os comandos `!enviar_diretrizes`, `!enviar_aceite` e `!enviar_painel_tickets` continuam funcionando.

Testes: `python -m pytest -q tests` (usa fakes, sem Discord).

## Estrutura do servidor
O servidor em si (categorias, canais, mensagens iniciais, organização) está descrito em `../discord/` e foi aplicado com as ferramentas do repositório ANÚBIS.

## Limites
Não foi testado ao vivo daqui: login no Discord, intents e Railway. Os módulos foram importados sem erro e o resto do código é o que já rodava.
