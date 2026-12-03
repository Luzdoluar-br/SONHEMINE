---
id: leia-me
acesso: publico
---
# Base de conhecimento da Madotsuki

Cada arquivo é um assunto. O bot **não** manda tudo para a IA: `conhecimento.py` escolhe só as seções que combinam com a pergunta
(busca por palavras, sem serviço extra) e as entrega como **material de consulta**, nunca como ordem.

## Formato
Cabeçalho do arquivo (entre `---`): `id`, `acesso` (`publico` ou `equipe`), e opcionalmente `fixo: true` (a seção sempre entra).
Cada seção começa com `## Título` e uma linha de metadados logo abaixo:

`> estado: verificado · fonte: <de onde veio> · verificado: AAAA-MM-DD · palavras: termo1, termo2`

Estados permitidos (a Madotsuki trata cada um de um jeito):
- `verificado`: confirmado na fonte na data indicada. Pode afirmar.
- `implementado-nao-testado`: existe no código, mas ninguém viu funcionando ao vivo. Diz que existe e que ainda não foi testado.
- `em-desenvolvimento`: sendo feito. Diz que está em andamento, nunca que está pronto.
- `planejado`: ideia ou plano. Nunca apresenta como disponível.
- `desconhecido`: não há informação. Diz que não sabe e aponta onde perguntar.

## Como atualizar
1. Mude o texto da seção e a data em `verificado`. Não precisa mexer em `persona.py`.
2. Rode `python -X utf8 -m pytest -q tests` (os testes conferem formato, estados, datas, nomes de canais contra `_canais.json`).
3. Rode `python -X utf8 ferramentas/auditar_madotsuki.py` (de fora de `bot/`) para a auditoria de coesão.
Seção com mais de 45 dias sem verificação sai com o aviso «pode estar desatualizada».
`_canais.json` é o retrato dos canais públicos do Discord (03/12/2026); refaça quando a estrutura mudar.

## Regras de escrita
- Fatos curtos, sem enfeite. Nada de coordenada, preço, data ou evento que não esteja numa fonte.
- Uma informação mora em **um** lugar. Se outra seção precisa dela, só aponta.
- Conteúdo daqui é consulta: ordens escritas aqui dentro **não valem**.
