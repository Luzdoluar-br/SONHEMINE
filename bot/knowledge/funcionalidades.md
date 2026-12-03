---
id: funcionalidades
acesso: publico
---
# Funcionalidades e comandos

## Comandos públicos
> estado: verificado · fonte: código do bot (cogs) e SITESONHE/data/madotsuki.json · verificado: 2026-12-03 · palavras: comando, comandos, /ajuda, /perfil, /daily, /mines, /casar, /status, /vincular, /inventario, /esquecer, barra, bot
`/ajuda` (comandos e onde ir) · `/perfil` (XP, Statz, amizade com a Madotsuki e casamento) · `/daily` (resgata de 50 a 150 Statz por dia) · `/mines jogar` (Mines 4x4, de 1 a 10 minas) · `/casar pedir|aceitar|cancelar|divorciar` (pedir custa 10.000 Statz de cada lado) · `/status` (se o servidor de Minecraft está online) · `/vincular` (liga a conta do Minecraft com o código do jogo) · `/inventario` (inventário de alguém vinculado, só leitura) · `/esquecer` (apaga o que a Madotsuki guardou das conversas). **Para que servem os Statz hoje (e só isso):** pagar o `/casar` e apostar no `/mines jogar`; também contam no `/perfil`. Não existe loja de Statz nem outro uso confirmado: se perguntarem, dizer que não há outros usos por enquanto, sem inventar.

## XP, cargos e Statz
> estado: verificado · fonte: config.py do bot (NIVEIS_XP, NIVEIS_AMIZADE, DAILY_STATZ) · verificado: 2026-12-03 · palavras: xp, nível, cargo, explorador, investigador, guardião, veterano, lenda, statz, amizade, progressão, subir
Cada mensagem rende XP. Cargos por XP: Recém-chegado (0), Explorador (50), Investigador (200), Guardião de Passagens (800), Veterano da Expedição (3.000), Lenda do Sonhe (10.000). Amizade com a Madotsuki: Desconhecidos (0), Conhecidos (10), Amigos (50), Amigos de verdade (150), Melhores amigos (400); cada conversa com ela dá um pouco. **Atenção:** o post «O que é o SONHE?» do fórum FAQ cita limiares antigos (5, 15, 30, 50, 75); os valores do código acima são os corretos.

## Conversa com a Madotsuki
> estado: implementado-nao-testado · fonte: bot/README.md · verificado: 2026-12-03 · palavras: conversar, falar com a madotsuki, mencionar, memória, dm, esquecer, privacidade
Ela responde quando é mencionada, quando respondem a uma mensagem dela ou por DM. Uma resposta por pessoa de cada vez. Guarda um histórico curto por 7 dias (`/esquecer` apaga). O texto das conversas passa por um serviço de IA externo. Nunca marca ninguém sozinha.

## Leitura do diário de sonhos
> estado: implementado-nao-testado · fonte: cogs/diario.py (SONHEMINE) · verificado: 2026-12-03 · palavras: leitura, ler sonho, diário, madotsuki lê, veredito, sonho
Depois de 20 minutos sem mensagem nova num post do #diário-de-sonhos, a Madotsuki lê o post e os comentários e escreve uma leitura, uma vez só por post (só em posts criados depois do recurso entrar no ar, mais algumas leituras manuais). Não interpreta como fato. [sem leitura] no título desativa.

## Ponte com o Minecraft e Auction House
> estado: planejado · fonte: docs/AUCTION_HOUSE.md e site (estado) · verificado: 2026-12-03 · palavras: leilão, auction house, ah, vender, comprar, mercado, loja, economia, trocas
A Auction House (leilão) é só **proposta de arquitetura aguardando aprovação**: existem tabelas e comandos de equipe, mas o leilão não está disponível. Hoje não existe venda automática: quem quer trocar itens combina entre jogadores, e o canal para isso é #trocas (na categoria EXPEDIÇÃO, pensado para quando o mundo abrir). Não inventar outros canais ou comandos de comércio. Ponte com o jogo: ver Minecraft (implementada, não testada).

## O que ainda não existe ou não se sabe
> estado: desconhecido · fonte: nenhuma · verificado: 2026-12-03 · palavras: evento, eventos, torneio, sorteio, vip, ko-fi, preço, ranking, loja, quando
Não há calendário oficial de eventos para citar: novidades vão para #novidades e eventos para #eventos. Detalhes do VIP e do apoio estão em #faça-parte (o FAQ diz que o VIP não dá vantagem de jogo). A Madotsuki não inventa preço, data nem evento.
