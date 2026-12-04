# SONHE · servidor do Discord

Tudo o que é do **servidor do Discord do SONHE** e não é do gerador do Subúrbio fica aqui, separado de `ferramentas/` e dos outros projetos (VULPUS, ANÚBIS, ISTAR, PCTC).

## Conteúdo
- `estrutura/blueprint.json`: o que foi acrescentado ao servidor (modelo declarativo: categorias, canais, mensagens iniciais).
- `testes/test_estrutura_sonhe.py`: confere o blueprint contra um retrato do servidor real (precisa do repositório `ANUBIS` na pasta ao lado; sem ele o teste é pulado).

## O que foi feito no servidor real (02/12/2026)
Só **acréscimos**. Nenhum canal, categoria ou cargo existente foi alterado, movido ou apagado, e a hierarquia dos 27 cargos ficou intacta.

| Onde | Novo | Para quê |
| --- | --- | --- |
| 𝗗𝗘𝗦𝗣𝗘𝗥𝗧𝗔𝗥 (depois de novidades) | `♊☏-servidores-☏♊` (só leitura) | lista da rede de comunidades |
| 𝗦𝗨𝗕𝗨𝗥𝗕𝗜𝗢 (categoria nova, depois de PASSAGEM) | `🪪˳⌡apresentações` | quem chega se apresenta |
| | `🌙˳⌡diário-de-sonhos` (fórum) | sonhos e histórias, o tema do SONHE |
| | `🎵˳⌡trilha-onírica` | músicas |
| | `🎮˳⌡outros-jogos` | combinar partidas de qualquer jogo |
| | `🎲˳⌡statz-e-jogos` | guia de Statz, XP, `/daily`, `/mines`, `/casar` |
| | `🗳️˳⌡enquetes` | votações |
| | `🎟️˳⌡eventos` (só leitura) | avisos de eventos da equipe |
| | `🌙˳⌡papo-com-a-madotsuki` | conversar com a Madotsuki |
| 𝗦𝗜𝗟𝗘𝗡𝗖𝗜𝗢 (voz) | `🎮˳⌡jogos`, `🎧˳⌡rádio-onírica` | calls sem depender do mundo de Minecraft |

Todos respeitam o cargo **🔇 Silenciado** (não escreve nem reage) e os de leitura deixam a equipe (👑 ANÚBIS, 🛡️ Direção, ⚙️ Guarda) e a Madotsuki escreverem.

A ideia: o servidor funciona **mesmo com o mundo fechado**. XP, Statz, perfil, Mines, casamento e a conversa com a Madotsuki só dependem do Discord.

## Como foi aplicado (e como repetir)
Com o token da Madotsuki em `DISCORD_TOKEN` e o motor do repositório ANUBIS (`tools/aplicar_servidor.py`, que por padrão só **simula**):

```
python ../ANUBIS/tools/aplicar_servidor.py --blueprint estrutura/blueprint.json --guild 1533795652600070174          # simula
python ../ANUBIS/tools/aplicar_servidor.py --blueprint estrutura/blueprint.json --guild 1533795652600070174 --aplicar  # cria o que faltar
```
Rodar de novo não duplica nada e não repete mensagens iniciais (o motor reconhece o que já existe).

## Organização (02/12/2026, plano `estrutura/organizacao.json`)
Ordem das categorias hoje: **DESPERTAR → PASSAGEM → SUBÚRBIO → SILÊNCIO** (voz) **→ AJUDA** (suporte, antes ARQUIVOS) **→ EXPEDIÇÃO** (mundo fechado, dorme até abrir) **→ ANUBIS** (equipe).  Desde 04/12/2026 a categoria SOBRAS e os canais testes, quadro-geral, arquivo-morto e registros-automáticos foram arquivados na Matriz e retirados.

A categoria nova **📦 SOBRAS** (só a equipe vê) recebeu dois canais sem uso: `🎲˳⌡registros-automáticos` (nunca teve mensagem e qualquer membro podia escrever) e `🗂˳⌡arquivo-morto` (parado desde agosto). Nada foi apagado ou renomeado, e o bot só guarda os ids deles em `config.py` (não usa em código), então segue tudo funcionando.

O servidor ganhou também dois textos de abertura: o **post fixo do fórum 📖 Como usar o diário** e a mensagem de `🗳️˳⌡enquetes`.

Antes de aplicar, o motor grava um backup (categoria, posição e permissões de cada canal). Para **desfazer**:
```
python ../ANUBIS/tools/organizar_servidor.py --restaurar <backup>.json --guild 1533795652600070174 --aplicar
```
(O backup desta aplicação está em `Projetos/_backups-organizacao/`, fora dos repositórios de propósito.)

## Pontos que ficaram como estão
- `geral` está escondido para o @everyone (e é o canal de mensagens do sistema do servidor).
- `coordenadas`, `conflitos`, `trocas` e `relatórios-de-campo` só fazem sentido com o mundo aberto.
- Os cargos `📼 Aviso: Registros` e `🚪 Aviso: Passagens` são escolhidos num painel de botões que o comando `/setup` do bot publica (botão «Painel de avisos»). Até alguém usar o `/setup`, continuam sem onde ser escolhidos.
