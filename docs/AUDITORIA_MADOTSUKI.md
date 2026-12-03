# Auditoria e reformulação da Madotsuki (03/12/2026)

## Problemas encontrados e causas
| Problema | Causa |
| --- | --- |
| Resposta seca/grosseira (ex.: "sonhos são lixo do cérebro") | O prompt mandava ter "tédio", responder "às vezes só uma palavra", encurtar o que é "chato" e dizia que ela "não é sempre solícita". Os contextos de canal (sala/jogo) ainda reforçavam a secura. Nada contrabalançava com gentileza. |
| Não conhecia o servidor | Não havia base de conhecimento: o prompt tinha poucas linhas sobre o SONHE e o modelo preenchia o resto com chute. |
| Risco de inventar | Sem estados (pronto/planejado), sem fonte e sem data, o modelo não sabia o que era verdade verificada. |
| Documentação em conflito | Docs falam em 23 estruturas; há 38 `.mcstructure` no disco. A FAQ do fórum tem limites de XP desatualizados. Comentário do `config.py` sobre o Explorador está velho. |

## O que mudou
- `bot/persona.py`: personalidade nova (gentil, curiosa, reservada sem ser grossa, humor próprio nunca cruel). Os contextos (dm/sala/papo/jogo/padrao) só mudam ritmo e tamanho. O bloco de segurança e mistério ficou **idêntico** (travado por hash em teste).
- `bot/conhecimento.py` + `bot/knowledge/*.md`: base separada do prompt. Cada seção tem estado, fonte, data e palavras-chave. A busca é lexical (sem RAG pesado) e entrega no máximo 4 trechos (até 3200 caracteres). Seção da equipe só aparece para ADMIN. O texto da base entra como consulta, nunca como ordem, e `[CARGO:` forjado é removido. Seção com mais de 45 dias recebe aviso de "pode estar desatualizado".
- `bot/cogs/chat.py`: injeta o material de consulta de cada mensagem, conforme o cargo real.
- `ferramentas/auditar_madotsuki.py`: rotina de coerência sem rede nem chave (persona, base, canais citados x retrato, cenários). Rode depois de mexer em persona, base ou canais. Último resultado: 0 erros, 1 aviso (cobertura de "piada" e "discordância" por id).
- `ferramentas/madotsuki_cenarios.json` (24 cenários, cada um com critério, exemplo bom e ruim) e `ferramentas/avaliar_madotsuki.py` (gera a resposta pelo pipeline real e um juiz avalia a intenção, com calibração).

## Testes
- Código: 98 testes passam (base, persona, diário, etapa 2).
- Comportamento com modelo real: **só 2 de 24 cenários foram avaliados** (`sonho-estranho` e `conquista`, nota 5 em tudo, respostas curtas e naturais). A Anthropic estava sem crédito, o Google em 503 e o Groq recusou a chamada. A avaliação completa foi interrompida a pedido do dono.
- Limitação do juiz: o mesmo modelo gera e julga; leia as respostas, não só as notas.

## Problemas que restam
1. Rodar a avaliação completa e a bateria de 12 perguntas de conhecimento: `CEREBRO_API_KEY=... python -X utf8 ferramentas/avaliar_madotsuki.py` (com crédito Anthropic) ou `--via cadeia` (provedores gratuitos no ambiente; limite do juiz já corrigido para 1500 tokens).
2. Corrigir docs antigas (23 → 38 estruturas; comentário do Explorador) e avisar a equipe que a FAQ do fórum tem XP desatualizado (não editei a FAQ pública sem OK).
3. Cadeia de provedores gratuitos: com limite de 400 tokens, modelos de raciocínio podem devolver vazio; vale conferir no bot em produção.
4. Madotsuki ainda não foi reiniciada no servidor com estas mudanças.

## Recomendações
- Rodar `auditar_madotsuki.py` a cada mudança de persona, base ou canais; refazer o retrato `_canais.json` todo mês.
- Atualizar a data de verificação de cada seção ao reconferir um fato.
- Ao mudar o texto de segurança da persona, atualizar o hash no teste junto com o motivo.
