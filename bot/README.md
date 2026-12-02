# Madotsuki · bot do Discord do SONHE

Bot que atende o servidor SONHE: XP, Statz, perfil, Mines, casamento, tíquetes, sugestões, verificação, ponte com o mundo de Minecraft e a conversa com a Madotsuki. Vive no repositório SONHEMINE para o SONHE subir **inteiro** por ele.

> Nasceu do repositório de origem (`Projetos/bot`, que **não foi alterado**) e evoluiu aqui: banco em `DATA_DIR`, conversa com memória própria, `/ajuda`, `/esquecer`, painéis do `/setup`, defesas de segurança. A **Madotsuki é independente da Kiza**: personalidade, memória, banco e contexto são só dela. O que é igual é o código da cadeia de provedores de IA (`cerebro/`), copiado, não compartilhado.

## Variáveis (Railway → Variables; nunca commite valores)
| Variável | Para quê |
| --- | --- |
| `BOT_TOKEN` (ou `DISCORD_TOKEN`) | token do bot Madotsuki. Sem ele o bot encerra com a mensagem «Falta a variável BOT_TOKEN» |
| `CEREBRO_API_KEY` (ou `ANTHROPIC_API_KEY`) | conversa da Madotsuki (se as duas existirem, vale `CEREBRO_API_KEY`). Sem chave, só a conversa fica desligada |
| `CEREBRO_MODELO` | opcional: modelo da conversa (padrão `claude-sonnet-5-5`; `claude-haiku-5-5` é bem mais barato) |
| `GOOGLE_API_KEY`, `NVIDIA_API_KEY`, `GROQ_API_KEY`, `OPENROUTER_API_KEY`, `VERCEL_AI_GATEWAY_KEY` | opcionais: provedores gratuitos da **cadeia de reserva**. Só entram os que têm chave |
| `CEREBRO_PROVEDOR`, `CEREBRO_FALLBACKS` | opcionais: provedor principal da cadeia e reservas em ordem (`provedor:modelo,provedor,...`) |
| `BRIDGE_SECRET` | assina as chamadas addon → bridge (string longa e aleatória, a mesma no add-on) |
| `DATA_DIR` | pasta do banco, ex.: `/data` (monte um **Volume** nela) |
| `PORT` | o Railway define sozinho (a bridge HTTP escuta nela) |

**Como a conversa escolhe quem responde:** a Anthropic vai primeiro (se há chave viva); se falha, entra a cadeia de provedores. Sem chave da Anthropic, a cadeia é o cérebro todo. Sem nenhuma chave, a Madotsuki manda uma frase curta de erro. Chave recusada, limite de uso ou falta de crédito pausam a Anthropic sozinhos, e a cadeia segue.

**Dica (Railway):** para não colar a mesma chave duas vezes, use referência de variável entre serviços do mesmo projeto, por exemplo `GOOGLE_API_KEY=${{NomeDoServico.GOOGLE_API_KEY}}`.

## Subir no Railway
1. New Project → Deploy from GitHub → este repositório.
2. **Settings → Root Directory: `bot`** (o `railway.json` e o `requirements.txt` estão aqui dentro).
3. Cadastre as variáveis, crie o Volume em `/data` e faça o deploy.
4. No portal do Discord, deixe ligados os intents **Server Members** e **Message Content**.
5. Confira os logs: o bot deve registrar os comandos e a bridge deve subir na `PORT`.

## Comandos
Públicos (de barra):
`/ajuda` (lista tudo o que existe, montada do código, e «Onde ir» com os canais) · `/perfil` · `/daily` · `/casar pedir|aceitar|cancelar|divorciar` · `/mines jogar` · `/status` · `/vincular` · `/inventario` · `/esquecer`.
Só equipe: `/setup`, `/admin link|unlink|...`, `/ah-listar` e correlatos, e os de prefixo `!enviar_diretrizes`, `!enviar_aceite`, `!enviar_painel_tickets`.

## A conversa com a Madotsuki
- Responde quando a **mencionam**, **respondem** a uma mensagem dela ou mandam **DM**.
- **Uma resposta por pessoa de cada vez**, pausa mínima de 4 s entre mensagens da mesma pessoa, e **nunca marca** ninguém sozinha (`allowed_mentions` desligado).
- **Contexto por canal** (`cogs/chat.py`, `canais.py`): DM, sala de estar, papo-com-a-madotsuki, canais do jogo e padrão, escolhidos pelo **nome** do canal. Personalidade e regras em `persona.py` (sem idade declarada, sem confirmar nem inventar mistério, sem flerte, CVV 188 em sofrimento).
- **Memória:** o histórico curto de cada conversa fica na tabela `memoria_conversa` por **7 dias** (apagado sozinho) e some com **`/esquecer`**. Em RAM há um teto de 300 conversas. Não é compartilhada com nenhum outro bot.
- Texto que forje `[CARGO:...]` é removido antes de chegar nela.

## Segurança (`seguranca.py`)
- `BRIDGE_SECRET` comparado em tempo constante (`hmac.compare_digest`).
- Tudo que vai do jogo para o Discord sai sem menções (`@everyone`, cargos) e com nome de webhook sanitizado.
- Tudo que vai do Discord para o jogo perde `§`, caracteres de controle e de inversão de leitura, vira uma linha e tem tamanho limitado.
- Versões das dependências com teto; `.gitignore` protege `.env`, `*.db`, chaves e dumps.

## /setup (só Direção)
Menu efêmero com botões (administrador do Discord, cargo ANÚBIS ou Direção):
- **🔎 Diagnóstico:** canais e cargos de `config.py` existem?, permissões do bot, cargo do bot acima dos cargos que ele dá, intents, banco/`DATA_DIR`, cérebro, `BRIDGE_SECRET`, painéis ainda no lugar, canais da comunidade (por nome). Só nomes e contagens; nenhuma chave.
- **📖 Leia-antes** (diretrizes + aceite), **🎫 Painel de Registro**, **📼 Painel de avisos** (botões dos cargos Aviso: Registros / Aviso: Passagens) e **🚀 Publicar tudo**.
- **Idempotente:** o ID de cada mensagem fica na tabela `estado` (`setup:*`); publicar de novo **edita** a anterior. Se uma foi apagada, posta um conjunto novo e avisa; o bot nunca apaga o que sobrou.
- O painel de avisos vai para `CHANNEL_AUTOCARGO_ID` (config) ou, se for 0, para o canal onde o `/setup` foi usado.

## Testes
`python -X utf8 -m pytest -q tests` (usa fakes, sem Discord). De fora do `bot/`: `python -X utf8 -I ferramentas/coesao.py` cruza este bot com o site, o guia, as variáveis e os segredos.

## Estrutura do servidor
O servidor em si (categorias, canais, mensagens iniciais, organização) está descrito em `../discord/` e foi aplicado com as ferramentas do repositório ANÚBIS.

## Limites
Não foi testado ao vivo daqui: login no Discord, intents e Railway. Os testes provam a lógica com simulações, **não** o comportamento dentro do Discord.
