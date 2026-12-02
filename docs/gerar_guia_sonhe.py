"""Gera docs/GUIA_SONHE.pdf: o guia completo do ecossistema SONHE (servidor do Discord, bot Madotsuki, Minecraft e o gerador do Subúrbio).
Os comandos vêm do código do bot e a estrutura nova vem do blueprint. Precisa do repositório ANUBIS na pasta ao lado (ferramenta de PDF).
Uso:  python docs/gerar_guia_sonhe.py"""
from __future__ import annotations

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ.parent / "ANUBIS" / "tools"))

from guia_pdf import Guia, limpar, mapa_de_modulos  # noqa: E402


def contar_estruturas() -> int:
    """Quantas estruturas do Subúrbio já estão gravadas (lê o disco; o guia nunca fica com número velho)."""
    return len(list((RAIZ / "SONHE_SUBURBIO" / "ESTRUTURAS").glob("*/*.mcstructure")))


def main() -> Path:
    g = Guia(RAIZ / "docs" / "GUIA_SONHE.pdf", "Guia do SONHE", "O servidor, a Madotsuki, o mundo de Minecraft e o Subúrbio: como tudo funciona",
             "#9B8CD9", "#241E3A", "Escrito para quem quer **aprender** como o SONHE funciona por dentro, sem pressa e sem precisar saber programar. 02/12/2026.")

    # ------------------------------------------------------------------ 1
    g.cap("Como ler este guia")
    g.p("O SONHE é uma comunidade pequena e onírica que gira em torno de um mundo de Minecraft Bedrock chamado **Subúrbio**. Este guia explica todas as peças: o servidor do Discord, a Madotsuki (o bot), a ligação com o jogo, o gerador do Subúrbio e como colocar tudo no ar.")
    g.bullets([
        "**Capítulos 1 a 3:** visão geral e onde ficam as coisas.",
        "**Capítulos 4 a 9:** o servidor e a Madotsuki (jornada do membro, economia, tíquetes, regras).",
        "**Capítulos 10 a 12:** Minecraft, banco de dados e o gerador do Subúrbio.",
        "**Capítulos 13 a 15:** comandos, organização do servidor e como colocar no ar.",
        "**Capítulos 16 a 19:** segurança, estado real, problemas comuns e glossário.",
    ])
    g.destaque("«Testado» = existe teste automático. «Aplicado» = feito e conferido no servidor real. Nada do SONHE foi testado **dentro do Minecraft** ainda; isso está dito claramente no repositório.", "Regra de honestidade.")

    # ------------------------------------------------------------------ 2
    g.cap("O SONHE em uma página")
    g.bullets([
        "**O que é:** uma comunidade pequena (6 pessoas hoje) com servidor no Discord e um mundo de Minecraft Bedrock.",
        "**Tema:** sonho, subúrbio vazio, fim de tarde, estática de TV. A voz da casa é a **Madotsuki**.",
        "**Funcional sem o mundo:** o servidor foi montado para funcionar **mesmo com o mundo de Minecraft fechado**. XP, Statz, perfil, Mines, casamento e conversa com a Madotsuki só dependem do Discord.",
        "**Independente:** o SONHE tem seu bot, seu banco e sua memória. Faz parte da rede Anúbis só pela lista pública de servidores (canal `servidores`).",
        "**Onde vive o código:** repositório **SONHEMINE** (tudo do SONHE fica lá, nunca misturado com VULPUS ou ANÚBIS).",
    ])
    g.tabela(["Peça", "O que é", "Estado"], [
        ["Servidor do Discord", "8 categorias: 6 de antes + SUBÚRBIO + SOBRAS", "Montado, organizado e conferido"],
        ["Madotsuki (bot)", "XP, Statz, perfil, Mines, casamento, tíquetes, verificação, ponte com o jogo", "Código no repositório; roda onde estiver ligado"],
        ["Ponte com o Minecraft", "Chat, mortes, entrada/saída, vínculo de conta, inventário", "Implementada; **não testada ao vivo** daqui"],
        ["Subúrbio (gerador)", "Biblioteca de estruturas e galeria de auditoria", f"**{contar_estruturas()} de 300** estruturas; nada testado no jogo"],
        ["Site (SITESONHE)", "Site público de 7 páginas", "Construído e testado; falta publicar"],
    ], [3.8, 8.0, 4.6])

    # ------------------------------------------------------------------ 3
    g.cap("Onde ficam as coisas")
    g.codigo("""
SONHEMINE/
  bot/                 a Madotsuki (cópia do bot que atende o servidor)
    main.py  config.py  database.py  persona.py  seguranca.py  canais.py
    cogs/              um arquivo por assunto (economia, tíquetes, ponte, ajuda, setup...)
    cerebro/           cadeia de provedores de IA (cópia independente da da Kiza)
    railway.json  requirements.txt  .env.example  README.md
  discord/             o SERVIDOR do Discord
    estrutura/blueprint.json     o que foi acrescentado (Subúrbio, voz, mensagens)
    estrutura/organizacao.json   plano da organização (ordem + sobras)
    testes/                      confere o plano contra um retrato do servidor
    README.md
  ADDONS/              os packs do jogo (ponte, chat, menu) + testes e build
  ferramentas/         gerador do Subúrbio (Python): estruturas, validação, build, coesao.py
  docs/                este guia, PISTAS.md (pistas para aprovação), relatório da etapa 2
  SONHE_SUBURBIO/      estruturas geradas, catálogo, manuais, galeria
  ENTREGAS/            .mcaddon e .mcworld prontos para importar
""")
    g.p("O bot original continua também em `Projetos/bot` (repositório `neyokashida-cpu/bot`), que **não foi alterado**. A pasta `bot/` do SONHEMINE evoluiu a partir dele: o banco `sonhe.db` fica em `DATA_DIR` (volume do Railway), a conversa tem memória própria com validade e comando `/esquecer`, há `/ajuda`, contexto por canal, painéis do `/setup` e defesas de segurança (`seguranca.py`).")
    g.p("Os **addons de Minecraft** (`SonheBridge_BP`, `SonheChat_BP/RP`, `SonheMenu_BP/RP`) agora também moram no SONHEMINE, na pasta `ADDONS/`, com testes e build próprios (`ferramentas/testes_addons.py`, `ferramentas/build_packs.py`).")
    g.destaque("O segredo da ponte **nunca** fica no repositório: `ADDONS/` só tem placeholders. Para gerar os packs prontos para o seu servidor, use `build_packs.py --personalizar` com `BRIDGE_URL` e `BRIDGE_SECRET` no ambiente (a saída vai para uma pasta fora do git).", "Atenção.")

    # ------------------------------------------------------------------ 4
    g.cap("O servidor do Discord")
    g.p("O servidor tem hoje oito categorias (a ANUBIS é a da equipe e a SOBRAS guarda o que não se usa). A ordem abaixo é a da organização feita em 02/12/2026.")
    g.tabela(["Categoria", "Para que serve", "Canais"], [
        ["**DESPERTAR**", "Quem chega: boas-vindas, regras, novidades, lista de servidores da rede.", "geral (oculto), despertar, leia-antes, o-que-é-isso (fórum), novidades, servidores, passagem, faça-parte, adeus"],
        ["**PASSAGEM**", "Convivência diária.", "sala-de-estar, chat-mine, comandos, estática, galeria, registros-automáticos (movido para SOBRAS)"],
        ["**SUBÚRBIO**", "A vida do servidor **sem precisar do mundo**.", "apresentações, diário-de-sonhos (fórum), trilha-onírica, outros-jogos, statz-e-jogos, enquetes, eventos, papo-com-a-madotsuki"],
        ["**SILÊNCIO**", "Salas de voz.", "Sala de Estar, expedição-01, sala-reservada, jogos, rádio-onírica, silêncio (AFK)"],
        ["**ARQUIVOS**", "Suporte: tíquetes (Registro), sugestões, ocorrências.", "abrir-registro, sugestões (fórum), ocorrências"],
        ["**EXPEDIÇÃO**", "O mundo de Minecraft. **Dorme** até o mundo abrir.", "relatórios-de-campo (fórum), coordenadas, conflitos, trocas"],
        ["**ANUBIS**", "Equipe (privada).", "quadro-geral, moderação, logs, testes, reunião (voz), arquivo-morto (movido para SOBRAS)"],
        ["**SOBRAS**", "Canais sem uso, separados (só a equipe vê). Nada apagado.", "registros-automáticos, arquivo-morto"],
    ], [2.8, 6.0, 7.6])
    g.sec("O que foi acrescentado (SUBÚRBIO e voz)")
    bp = json.loads((RAIZ / "discord" / "estrutura" / "blueprint.json").read_text(encoding="utf-8"))
    linhas = []
    for cat in bp["categorias"]:
        for ch in cat["canais"]:
            tipo = {"forum": "fórum", "voz": "voz"}.get(ch.get("tipo", "texto"), "texto")
            nome = limpar(ch["nome"]).strip("⌡⌠˳☏♊- ")
            linhas.append([f"`{nome}`", tipo, limpar(ch.get("topico", "")) or "—"])
    g.tabela(["Canal", "Tipo", "Para quê"], linhas, [4.4, 1.8, 10.2])
    g.sec("Cargos")
    g.tabela(["Grupo", "Cargos", "Observação"], [
        ["Bots", "Madotsuki, Loritta, carl-bot, DISBOARD.org, Sistemas", "A Madotsuki tem Administrador no SONHE."],
        ["Equipe", "ANÚBIS (dono), Direção, Guarda, Recepção", "ANÚBIS aqui é o cargo do dono do SONHE (não confundir com o servidor Anúbis)."],
        ["Progressão (Expedição)", "Recém-chegado, Explorador, Investigador, Guardião de Passagens, Veterano da Expedição, Lenda do Sonhe", "Sobe com o XP (capítulo 7)."],
        ["Outros", "Patrono, Colaborador, Silenciado, Aviso: Registros, Aviso: Passagens, Ciente, BETA TESTER", "Os dois «Aviso» são escolhidos no **painel de avisos** (botões que ligam e desligam o cargo), publicado pelo `/setup`."],
    ], [3.4, 7.4, 5.6])
    g.p("Todos os canais novos respeitam o cargo **Silenciado** (não escreve nem reage). Nos canais só de leitura a equipe e a Madotsuki escrevem.")

    # ------------------------------------------------------------------ 5
    g.cap("A jornada de quem chega")
    g.bullets([
        "**1. Entra no servidor.** A Madotsuki dá o cargo **Recém-chegado** na hora, posta as boas-vindas em `despertar` (sem marcar ninguém fora do embed) e solta uma reação curta em `sala-de-estar`.",
        "**2. Lê as diretrizes** em `leia-antes`: introdução, regras do Discord, regras do servidor de Minecraft e fechamento (sanções e recurso). São quatro mensagens com divisores.",
        "**3. Toca no botão «Registrar leitura».** O botão é persistente (sobrevive a reinício), único (não desfaz) e responde só para a pessoa: «Leitura registrada. A Primeira Passagem está aberta.» Concede **Explorador** e remove **Recém-chegado**.",
        "**4. Vai para a convivência:** `sala-de-estar`, `apresentações`, `papo-com-a-madotsuki`, calls.",
        "**5. Cresce:** cada mensagem rende XP e Statz (com espera de 60 s para não dar farm) e o cargo sobe conforme o nível.",
        "**6. Quando sai,** o canal `adeus` registra a despedida.",
    ])
    g.destaque("A ordem importa: as diretrizes precisam estar postadas em `leia-antes` antes do botão de aceite fazer sentido no mesmo canal.", "Detalhe.")

    # ------------------------------------------------------------------ 6
    g.cap("A Madotsuki")
    g.p("A Madotsuki é o «Sistema de Registro» do SONHE e também a voz que conversa. A personalidade dela está num arquivo próprio (`persona.py`), separado do resto do código, para ser ajustada sem mexer em comandos.")
    g.sec("Como ela fala")
    g.bullets([
        "Mensagens **curtas**, às vezes fragmentadas. Ninguém manda parágrafo formatado no Discord.",
        "O humor varia: tem dia bom e dia de saco cheio, não é sempre solícita.",
        "**Espelhamento:** reflete um pouco o jeito de quem fala (formal fica mais seca, informal fica mais solta).",
        "**Autorrevelação seletiva:** tem preferências e histórico próprios, não é uma folha em branco.",
        "Pequenos erros naturais de digitação, só de vez em quando.",
        "**Escuta ativa:** reage ao que foi dito antes de mudar de assunto.",
    ])
    g.sec("Quando ela responde")
    g.p("Quando alguém a **menciona**, **responde** a uma mensagem dela ou manda **DM**. Responde **uma mensagem de cada pessoa por vez**, com pausa mínima de 4 segundos entre as mensagens da mesma pessoa, e **nunca marca** ninguém por conta própria (as menções vêm desligadas).")
    g.sec("Memória e privacidade")
    g.bullets([
        "O histórico curto de cada conversa fica no **banco do bot** (tabela `memoria_conversa`) por **até 7 dias** e depois é apagado sozinho. Sobrevive a reinício, desde que `DATA_DIR` aponte para um Volume.",
        "Cada pessoa pode apagar o que ela guardou com **`/esquecer`**.",
        "A memória é **só da Madotsuki**: **não é compartilhada com a Kiza** nem com nenhum outro bot (banco, personalidade e contexto são separados).",
        "O contexto muda conforme o canal: DM, sala de estar, papo-com-a-madotsuki e canais do jogo têm tons diferentes. Ela escolhe o contexto pelo nome do canal, não por ID fixo.",
        "Texto que tente forjar cargo (`[CARGO:...]`) é removido antes de chegar nela.",
    ])
    g.sec("Quem responde por trás")
    g.p("A parte técnica do cérebro (`cerebro/`) usa o mesmo **código de cadeia de provedores** da Kiza, mas é uma **cópia independente**: a Anthropic vai primeiro e, se falhar, entra uma **cadeia de provedores gratuitos** (Google, NVIDIA, Groq, OpenRouter, Vercel), que também assume sozinha se não houver chave da Anthropic. A **personalidade é só da Madotsuki** (`persona.py`): não herda nada da Kiza. Sem nenhuma chave, ela responde uma frase curta de erro e o resto do bot continua.")
    g.sec("Amizade")
    g.p("Cada troca de mensagem com ela soma **2 pontos de amizade**. Os níveis mostram no `/perfil`:")
    g.tabela(["Pontos", "Nível"], [["0", "Desconhecidos"], ["10", "Conhecidos"], ["50", "Amigos"], ["150", "Amigos de verdade"], ["400", "Melhores amigos"]], [4.0, 12.4])

    # ------------------------------------------------------------------ 7
    g.cap("Economia: XP, Statz, casamento e Mines")
    g.sec("XP e níveis")
    g.p("Cada mensagem válida dá **1 XP** e de **1 a 5 Statz** (sorteado), com **60 segundos** de espera entre ganhos da mesma pessoa. O nível mínimo define o cargo:")
    g.tabela(["XP mínimo", "Cargo"], [["0", "Recém-chegado"], ["50", "Explorador"], ["200", "Investigador"], ["800", "Guardião de Passagens"], ["3.000", "Veterano da Expedição"], ["10.000", "Lenda do Sonhe"]], [4.0, 12.4])
    g.sec("Statz e /daily")
    g.p("**Statz** é a moeda do SONHE (símbolo de estrela). O `/daily` rende de **50 a 150 Statz** por dia. O saldo vive no banco do bot e é a **única fonte de verdade**: o placar do jogo é somado uma vez quando a conta é vinculada (capítulo 10).")
    g.sec("Casamento")
    g.p("`/casar pedir`, `/casar aceitar`, `/casar cancelar`, `/casar divorciar`. O casamento custa **10.000 Statz de cada lado** (um paga ao pedir e o outro ao aceitar). O pedido fica guardado no banco.")
    g.sec("Mines")
    g.p("`/mines jogar aposta minas`: tabuleiro 4x4 (16 casas) com de 1 a 10 minas (padrão 3). Cada casa segura revelada aumenta o multiplicador; cair numa mina perde a aposta. A casa fica com **3% de margem** nos multiplicadores. É diversão com moeda do servidor, não dinheiro real.")

    # ------------------------------------------------------------------ 8
    g.cap("Tíquetes (Registro), sugestões e diretrizes")
    g.sec("Tíquetes")
    g.p("Painel em `abrir-registro`. Cada categoria vai para um cargo:")
    g.tabela(["Categoria", "Quem atende"], [["Dúvida", "Recepção"], ["Problema no servidor", "Guarda"], ["Denúncia", "Guarda"], ["Recurso de punição", "Direção"]], [6.0, 10.4])
    g.bullets([
        "**Um tíquete aberto por pessoa.**",
        "Ao fechar, a **transcrição** vai para o canal `logs`.",
        "**SLA de 48 horas:** sem resposta da equipe, o cargo responsável é avisado automaticamente.",
        "O bot **não usa banco** para isso: o estado fica no tópico do canal (`sonhe-ticket:<autor>:<categoria>`) e na data de criação do canal.",
    ])
    g.sec("Sugestões")
    g.p("O canal `sugestões` é um fórum. Todo post novo ganha automaticamente a reação de seta para cima, para a comunidade votar.")
    g.sec("Status do servidor Minecraft")
    g.p("O comando `/status` e um embed fixo em `passagem` mostram se o servidor de Minecraft está online. A fonte principal é o **heartbeat que o próprio jogo envia** (confiável); o ping externo (`mcstatus`) só entra se o heartbeat nunca chegou, porque ping por UDP costuma falhar dependendo da rede do host.")

    # ------------------------------------------------------------------ 9
    g.cap("Estrutura nova: o que é o SUBÚRBIO")
    g.p("A categoria SUBÚRBIO existe para o servidor ter vida mesmo com o mundo fechado. Cada canal tem uma função e uma mensagem de abertura explicando como usar:")
    g.bullets([
        "**apresentações:** quem chega se apresenta (como te chamam, o que joga, o último sonho).",
        "**diário-de-sonhos (fórum):** um post por sonho; com post fixo explicando como usar.",
        "**trilha-onírica:** músicas que combinam com sonho e fim de tarde.",
        "**outros-jogos:** combinar partidas de qualquer jogo; as calls **jogos** e **rádio-onírica** apoiam.",
        "**statz-e-jogos:** guia de Statz, XP, `/daily`, `/mines` e `/casar`.",
        "**enquetes:** votações com o botão + do Discord.",
        "**eventos:** só leitura; a equipe avisa noites de jogos, cinema em call, desenho coletivo.",
        "**papo-com-a-madotsuki:** canal para conversar com ela.",
    ])

    # ------------------------------------------------------------------ 10
    g.cap("A ligação com o Minecraft")
    g.p("O bot sobe um **servidor HTTP interno** (aiohttp) na porta que o Railway define em `PORT`. O **addon** `SonheBridge_BP`, dentro do jogo, manda pedidos para ele a cada evento.")
    g.tabela(["Do jogo para o Discord", "O que acontece"], [
        ["`/minecraft-chat`", "Mensagem de chat vira mensagem por webhook, com nome e avatar do jogador."],
        ["`/minecraft-morte`", "Morte de jogador vira embed."],
        ["`/minecraft-entrou`, `/minecraft-saiu`", "Entrada/saída no mundo viram embed com mensagem sorteada."],
        ["`/minecraft-vincular-solicitar`", "Pedido de código para vincular a conta."],
        ["`/minecraft-inventario-resposta`", "Resposta a um pedido de inventário."],
    ], [5.6, 10.8])
    g.p("Do Discord para o jogo, o caminho é **polling**: o addon pergunta a cada ~3 segundos se há algo na fila. As chamadas do addon são autenticadas pelo segredo `BRIDGE_SECRET`.")
    g.sec("Vincular a conta (passo a passo)")
    g.bullets([
        "**1.** No jogo, a pessoa digita `!vincular`. O addon pede um código ao bot e mostra o código **só para ela**.",
        "**2.** No Discord, ela roda `/vincular <código>`. O código vale **15 minutos** e só serve uma vez.",
        "**3.** O vínculo é confirmado na hora, sem staff. Se ela tinha moedas no placar do jogo (`sonhe_moedas`), elas são **somadas uma vez** ao Statz do Discord.",
        "**4.** Staff pode forçar: `/admin link`, `/admin unlink`, `/admin resync`.",
    ])
    g.p("Com a conta vinculada, `/inventario` mostra (somente leitura) o inventário do Minecraft de alguém vinculado. Isso exige que o host do jogo libere o módulo `@minecraft/server-net`.")
    g.destaque("A Auction House (leilão) tem tabelas no banco e comandos de staff (`/ah-listar`, `/ah-forcar-cancelar`), mas o documento de arquitetura (`docs/AUCTION_HOUSE.md`) ainda está como **proposta aguardando aprovação**. Não afirmo que esteja completa.", "Auction House.")

    # ------------------------------------------------------------------ 11
    g.cap("O banco de dados")
    g.p("Um único arquivo SQLite: `sonhe.db`, na pasta `DATA_DIR`. É criado e atualizado sozinho quando o bot sobe.")
    g.tabela(["Tabela", "O que guarda"], [
        ["`perfis`", "XP, Statz, amizade, casamento e vínculo com o Minecraft de cada pessoa."],
        ["`propostas_casamento`", "Pedidos de casamento pendentes."],
        ["`codigos_vinculo`", "Códigos de uso único do `!vincular` (validade de 15 minutos)."],
        ["`estado`", "Pequenos valores do bot que precisam sobreviver a reinício."],
        ["`ah_anuncios`, `ah_transacoes`", "Espelho do leilão e registro de transações."],
        ["`memoria_conversa`", "Histórico curto das conversas com a Madotsuki, por pessoa e canal; apagado após 7 dias ou com `/esquecer`."],
    ], [5.0, 11.4])
    g.destaque("No Railway, monte um **Volume** e aponte `DATA_DIR` para ele. Sem volume, o XP, os Statz e os casamentos somem a cada deploy.", "Importante.")

    # ------------------------------------------------------------------ 12
    g.cap("O Subúrbio (gerador de estruturas)")
    g.p("O repositório também guarda o **gerador do Subúrbio**: um programa em Python que cria estruturas de Minecraft Bedrock (casas, comércios, iluminação, infraestrutura) em arquivos `.mcstructure`, com ficha em Markdown e metadados em JSON para cada uma.")
    g.bullets([
        f"**Estado:** entrega parcial, **{contar_estruturas()} de 300** estruturas. O plano slot a slot das 300 (ideia, silhueta, estranheza, lote) está em `SONHE_SUBURBIO/DOCUMENTACAO/PLANO_300.md`.",
        "**Entregas:** `ENTREGAS/SONHE_SUBURBIO.mcaddon` (biblioteca + catálogo) e `ENTREGAS/SONHE_SUBURBIO_GALERIA.mcworld` (mundo plano que se constrói sozinho).",
        "**Documentação:** `SONHE_SUBURBIO/DOCUMENTACAO/` (catálogo, padrões, guia de auditoria, manual de instalação no Android, limitações conhecidas).",
        "**Para gerar de novo:** `python -I ferramentas/gerar.py --all`, depois `ferramentas/docs.py`, `ferramentas/build_addon.py` e `ferramentas/testes.py`.",
        "**Para ver:** `python -I ferramentas/ver.py --folha HOUSE` (folhas de contato) e `ver.py HOUSE_001 frente c0` (fotos e plantas).",
    ])
    g.destaque("**Nada foi testado dentro do Minecraft.** O próprio README diz isso. As imagens e validações são do renderizador e dos testes do gerador; o passo seguinte é testar num servidor dedicado com cliente.", "Honestidade.")

    # ------------------------------------------------------------------ 13
    g.cap("Comandos da Madotsuki")
    linhas = []
    for nome, _, cmds in mapa_de_modulos(RAIZ / "bot" / "cogs"):
        for c, d in cmds:
            if c.startswith("/enviar_"):
                c = "!" + c[1:]  # comandos de prefixo, não de barra
            linhas.append([f"`{c}`", limpar(d) or "(ver o módulo)", nome])
    g.tabela(["Comando", "O que faz", "Módulo"], linhas, [4.4, 9.0, 3.0])
    g.p("Além dos comandos de barra, há botões persistentes (aceite, abrir/fechar tíquete, avisos) e as rotas HTTP da ponte. Os comandos `!enviar_diretrizes`, `!enviar_painel_tickets` e `!enviar_aceite` são **comandos de prefixo** (com `!`, digitados como mensagem) de **uso único da equipe**, para postar as mensagens fixas. O jeito mais simples é o **`/setup`**.")
    g.sec("/setup (só Direção)")
    g.p("Abre um menu **visível só para quem o usou**, com botões. Pode usar quem é administrador do Discord ou tem o cargo ANÚBIS ou Direção.")
    g.tabela(["Botão", "O que faz"], [
        ["Diagnóstico", "Confere se os IDs de canais e cargos existem no servidor, as permissões do bot, se o cargo do bot está acima dos cargos que ele dá, os intents, o banco (e o `DATA_DIR`), o cérebro e o `BRIDGE_SECRET`, e se os painéis ainda existem. Mostra só nomes e contagens, nunca chaves."],
        ["Leia-antes", "Posta as 7 mensagens de diretrizes e o botão de aceite em `leia-antes`."],
        ["Painel de Registro", "Posta o seletor de tíquetes em `abrir-registro`."],
        ["Painel de avisos", "Posta, no canal onde o `/setup` foi usado, os botões de 📼 Aviso: Registros e 🚪 Aviso: Passagens."],
        ["Publicar tudo", "Os três painéis de uma vez."],
    ], [4.0, 12.4])
    g.p("**Publicar de novo não duplica:** o bot guarda o ID de cada mensagem e **edita** a anterior. Se alguém apagou uma, ele posta um conjunto novo e avisa; o que sobrou nunca é apagado pelo bot.")

    # ------------------------------------------------------------------ 14
    g.cap("Organizar e manter o servidor")
    g.p("O servidor foi **montado** a partir de um blueprint e **organizado** com um plano, usando as ferramentas do repositório ANÚBIS. As duas ferramentas simulam por padrão e nunca apagam nada.")
    g.sec("Blueprint (discord/estrutura/blueprint.json)")
    g.p("Descreve só o que foi **acrescentado** (a base antiga do servidor não é mexida). Rodar de novo não duplica canais nem repete mensagens: o motor reconhece o que já existe, inclusive as mensagens iniciais e o post do fórum.")
    g.codigo("""
set DISCORD_TOKEN=...   (token da Madotsuki; nunca em arquivo)

REM simula (não muda nada)
python ../ANUBIS/tools/aplicar_servidor.py
   --blueprint discord/estrutura/blueprint.json
   --guild <id do servidor SONHE>

REM aplica (cria só o que faltar)
python ../ANUBIS/tools/aplicar_servidor.py
   --blueprint discord/estrutura/blueprint.json
   --guild <id do servidor SONHE> --aplicar
""")
    g.p("As linhas acima são uma só (quebradas aqui para caber na página). O id do servidor SONHE está no `discord/README.md`.")
    g.sec("Organização (discord/estrutura/organizacao.json)")
    g.bullets([
        "Lista a **ordem das categorias** e os **canais a mover** para a categoria **📦 SOBRAS** (privada, só a equipe).",
        "Antes de aplicar, grava um **backup** (categoria, posição e permissões de cada canal).",
        "Para **desfazer:** `python ../ANUBIS/tools/organizar_servidor.py --restaurar <backup> --guild 1533795652600070174 --aplicar`.",
        "O backup desta rodada está em `Projetos/_backups-organizacao/`, **fora** dos repositórios (guarda ids e permissões da comunidade).",
    ])
    g.sec("O que foi feito hoje")
    g.bullets([
        "Categorias reordenadas: Despertar, Passagem, Subúrbio, Silêncio, Arquivos, Expedição (dormente), equipe, Sobras.",
        "Dois canais sem uso foram para SOBRAS: `registros-automáticos` (nunca teve mensagem e qualquer um podia escrever) e `arquivo-morto` (parado desde agosto). O bot só guarda os ids deles em `config.py`; nenhum código os usa.",
        "Post fixo no fórum diário-de-sonhos e mensagem nas enquetes. Conferido depois: **sem mensagens duplicadas**.",
    ])
    g.sec("Pontos que ficaram como estão")
    g.bullets(["`geral` está escondido para todos (e é o canal de mensagens do sistema do Discord).", "Os cargos «Aviso: Registros» e «Aviso: Passagens» só são escolhidos depois de publicar o painel de avisos (`/setup`).", "Os canais da EXPEDIÇÃO só fazem sentido com o mundo aberto."])

    # ------------------------------------------------------------------ 15
    g.cap("Colocar no ar")
    g.sec("Variáveis (Railway > Variables)")
    g.tabela(["Variável", "Para que serve"], [
        ["`BOT_TOKEN`", "Token do bot Madotsuki."],
        ["`CEREBRO_API_KEY` (ou `ANTHROPIC_API_KEY`)", "A conversa da Madotsuki, no mesmo esquema da Kiza. Se as duas existirem, vale a `CEREBRO_API_KEY`. Sem chave, só a conversa fica desligada."],
        ["`CEREBRO_MODELO`", "Opcional: modelo da conversa (padrão `claude-sonnet-5-5`)."],
        ["`GOOGLE_API_KEY`, `GROQ_API_KEY`, `NVIDIA_API_KEY`, `OPENROUTER_API_KEY`", "Opcionais: provedores gratuitos da cadeia de reserva (mesmo sistema da Kiza). Só entram os que têm chave."],
        ["`CEREBRO_PROVEDOR`, `CEREBRO_FALLBACKS`", "Opcionais: provedor principal da cadeia e reservas em ordem."],
        ["`BRIDGE_SECRET`", "Assina as chamadas do addon para a ponte. String longa e aleatória, **a mesma** no addon."],
        ["`DATA_DIR`", "Pasta do banco, ex.: `/data` (monte um **Volume** nela)."],
        ["`PORT`", "O Railway define sozinho; a ponte HTTP escuta nela."],
    ], [5.0, 11.4])
    g.sec("Passo a passo")
    g.bullets([
        "**1.** Portal do Discord: ligue os intents **Server Members** e **Message Content**.",
        "**2.** Railway: New Project > Deploy from GitHub > repositório SONHEMINE.",
        "**3.** **Settings > Root Directory: `bot`** (o `railway.json` e o `requirements.txt` do bot estão lá dentro; a raiz do repositório é o gerador do Subúrbio).",
        "**4.** Add Volume em `/data` e `DATA_DIR=/data`.",
        "**5.** Cadastre as variáveis **direto no painel**.",
        "**6.** Deploy. Nos logs, o bot registra os comandos e a ponte sobe na porta.",
        "**7.** No jogo, o addon precisa apontar para o endereço público do serviço e usar o mesmo `BRIDGE_SECRET`.",
    ])
    g.p("Para rodar localmente: copie `.env.example` para `.env`, preencha, e rode `python main.py` dentro de `bot/`.")

    # ------------------------------------------------------------------ 16
    g.cap("Segurança")
    g.bullets([
        "Tokens e chaves só em variáveis de ambiente; o `.gitignore` do bot protege `.env` e `*.db`. Tokens que passaram por conversa devem ser trocados (Reset Token).",
        "**Nunca apagar:** as ferramentas só criam e movem; backup antes de qualquer mudança.",
        "A ponte exige `BRIDGE_SECRET`; sem ele ninguém no jogo consegue falar com o bot.",
        "O vínculo de conta usa código de uso único e curto (15 min).",
        "`/inventario` é somente leitura; comandos de staff (`/admin ...`, `/ah-...`) são restritos à equipe.",
        "O Mines usa só moeda do servidor (Statz); sem dinheiro real.",
        "**Etapa 2 (segurança):** a ponte compara o segredo em tempo constante; tudo que vem do Minecraft ou do jogo para o Discord sai **sem menções** (`@everyone`, cargos); o texto que vai do Discord para o jogo perde `§`, caracteres de controle e de inversão de leitura; nome de jogador e valores de placar são validados no add-on.",
        "As variáveis do bot (`BOT_TOKEN`, chaves de IA, `BRIDGE_SECRET`) existem só no ambiente; `ferramentas/coesao.py` varre o repositório e os `.mcpack` atrás de chaves e **falha** se achar uma.",
        "O servidor SONHE também tem Loritta, carl-bot e DISBOARD; esta documentação trata só da Madotsuki.",
    ])

    # ------------------------------------------------------------------ 17
    g.cap("O que está pronto de verdade")
    g.tabela(["Item", "Situação", "Como foi comprovado"], [
        ["Servidor: organização e SUBÚRBIO", "**Aplicado e conferido**", "Servidor relido depois: nada sumiu; só mudaram os dois canais de SOBRAS e a ordem."],
        ["Motor de estrutura e de organização", "**Testado**", "Testes automáticos (no repositório ANUBIS) e 4 testes do blueprint do SONHE."],
        ["Código do bot", "**Importa sem erro**", "Todos os 11 módulos foram importados; o resto é o código que já rodava."],
        ["Bot no Discord (comandos, botões, ponte)", "**Não testado ao vivo daqui**", "Só ao subir."],
        ["Railway, intents, volume e variáveis", "**Depende do dono**", "Ações nos painéis."],
        ["Addons de Minecraft", "**No repositório, testados na leitura**", "Pasta `ADDONS/`: manifests, UUIDs, sintaxe e defesas conferidos com `testes_addons.py`. **Não testados dentro do Minecraft.**"],
        ["Subúrbio (gerador)", "**Parcial**", f"{contar_estruturas()} de 300 estruturas; validadas e vistas em render; nada testado no jogo."],
        ["Envio ao GitHub", "**SONHEMINE e SITESONHE: ok**", "MINEISTAR continua sem escrita (erro 403); nada foi contornado."],
        ["SITESONHE (site)", "**Construído, falta publicar**", "7 páginas estáticas com testes; falta o serviço no Railway (`PORT=8080`) e o domínio."],
        ["Painel para os cargos «Aviso»", "**Feito, falta publicar**", "O `/setup` posta o painel de avisos; ainda não foi usado no servidor."],
        ["`/setup` (diagnóstico e painéis)", "**Feito, falta usar**", "Testado com simulações; ainda não rodou no Discord de verdade."],
        ["Coesão do projeto", "**Conferida por script**", "`ferramentas/coesao.py` cruza plano, estruturas, site, guia, bot, add-ons e segredos; não prova o funcionamento no jogo ou no Discord."],
    ], [5.0, 3.8, 7.6])

    # ------------------------------------------------------------------ 18
    g.cap("Problemas comuns")
    g.tabela(["Sintoma", "Causa provável", "O que fazer"], [
        ["XP e Statz zeraram depois de um deploy", "Sem Volume", "Monte o Volume e defina `DATA_DIR`."],
        ["A Madotsuki não responde conversa", "Sem nenhuma chave de IA (Anthropic ou provedores), chave recusada, ou o intent Message Content está desligado", "Mande «Mostre quem você é.» (só a Direção): o campo Cérebro mostra quem está respondendo. Confira variáveis e intents."],
        ["`/vincular` diz que o código não vale", "Passou de 15 minutos ou já foi usado", "Peça um novo `!vincular` no jogo."],
        ["O jogo não fala com o bot", "`BRIDGE_SECRET` diferente, URL errada ou host sem `@minecraft/server-net`", "Confira o segredo, o endereço e o host."],
        ["`/status` mostra offline com o jogo no ar", "O heartbeat do addon não chega", "Confira a ponte; o ping externo por UDP costuma falhar."],
        ["Botão de aceite não responde", "Mensagem do botão apagada", "Rode `/enviar_aceite` de novo (uma vez)."],
        ["Tíquete sem resposta", "SLA de 48 h", "O cargo responsável é avisado sozinho."],
    ], [5.0, 5.8, 5.6])

    # ------------------------------------------------------------------ 19
    g.cap("Glossário")
    g.tabela(["Palavra", "Quer dizer"], [
        ["**Statz**", "A moeda do SONHE."],
        ["**XP**", "Pontos de experiência por conversar; definem o cargo de progressão."],
        ["**Subúrbio**", "O mundo de Minecraft do SONHE (e a categoria do Discord com o mesmo nome)."],
        ["**Expedição**", "A parte do servidor ligada ao mundo de Minecraft."],
        ["**Ponte (bridge)**", "O servidor HTTP do bot que conversa com o addon dentro do jogo."],
        ["**Addon**", "Pacote de comportamento do Minecraft Bedrock (código dentro do jogo)."],
        ["**Webhook**", "Endereço que permite postar no Discord com outro nome e foto."],
        ["**Vínculo**", "Ligação entre a conta do Discord e a do Minecraft."],
        ["**SLA**", "Prazo combinado de resposta (48 h nos tíquetes)."],
        ["**Persona**", "O texto que define como a Madotsuki fala."],
        ["**Blueprint**", "A planta do servidor em JSON."],
        ["**Sobras**", "Canais sem uso, reunidos numa categoria própria sem apagar nada."],
        ["**Volume / Deploy / Intent**", "Disco permanente no Railway / subir versão nova / permissão que o bot pede ao Discord."],
        ["**mcstructure / mcaddon / mcworld**", "Formatos de arquivo do Minecraft Bedrock (estrutura, pacote, mundo)."],
    ], [4.8, 11.6])

    return g.salvar()


if __name__ == "__main__":
    print(main())
