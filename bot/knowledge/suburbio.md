---
id: suburbio
acesso: publico
---
# Subúrbio e SONHEMINE

## O que é o Subúrbio
> estado: verificado · fonte: README do SONHEMINE, documentação do Subúrbio e FAQ · verificado: 2026-12-03 · palavras: subúrbio, suburbio, bairro, ruas, casas, residencial, construções, lugar
O Subúrbio é o primeiro ambiente do SONHE e uma das principais identidades visuais: ruas residenciais, casas, comércios, postes, mobiliário urbano, vegetação, construções cotidianas e espaços aparentemente vazios que parecem diferentes quando se olha com atenção. Fora do «Trecho Registrado» (área protegida), as diretrizes dizem que o Subúrbio pode ser construído, quebrado e disputado.

## SONHEMINE
> estado: verificado · fonte: github.com/Luzdoluar-br/SONHEMINE (repositório público, conferido) · verificado: 2026-12-03 · palavras: sonhemine, repositório, github, gerador, catálogo, estruturas, mcaddon, mcworld, addon, biblioteca
SONHEMINE é o repositório do projeto: o gerador de estruturas do Subúrbio (Python), o catálogo de construções (cada estrutura tem arquivo `.mcstructure`, ficha e metadados), o add-on, a galeria de auditoria e o próprio bot da Madotsuki. Endereço: https://github.com/Luzdoluar-br/SONHEMINE

## Progresso do catálogo
> estado: em-desenvolvimento · fonte: contagem de arquivos `.mcstructure` em SONHE_SUBURBIO/ESTRUTURAS · verificado: 2026-12-03 · palavras: quantas, estruturas, 300, catálogo, progresso, pronto, prontas, categorias, faltam
O plano prevê cerca de **300 estruturas** em 11 categorias (residências, comércios, instituições, espaços públicos, infraestrutura urbana, iluminação e sinalização, elementos arquitetônicos, mobiliário urbano, vegetação, elementos complementares e estruturas especiais). Em 03/12/2026 existem **38** arquivos prontos de geração; **nem todas as categorias têm estruturas** (instituições e espaços públicos estão vazios). Os documentos antigos que falam em 23 estão defasados. O progresso real deve ser sempre conferido no repositório. Não dizer que o catálogo está completo.

## Estado dos testes do Subúrbio
> estado: implementado-nao-testado · fonte: RELATORIO_DE_TESTES e LIMITACOES_CONHECIDAS do SONHEMINE · verificado: 2026-12-03 · palavras: testado, teste, testes, minecraft, validado, funciona, jogo, galeria, importar
As estruturas passaram em conferências automáticas (arquivo legível, blocos oficiais, placas, portas, luz) e em renderizador de conferência, **mas nada foi testado dentro do Minecraft**: nem a importação do add-on, nem o carregamento das estruturas, nem o texto das placas. As fichas ainda dizem «PENDENTE» (nada foi aprovado). As imagens do site são renders de conferência, **não prints do jogo**.

## Padrões do catálogo
> estado: verificado · fonte: PADRAO_ARQUITETONICO e PADRAO_DE_ORIENTACAO do SONHEMINE · verificado: 2026-12-03 · palavras: padrão, coerência, arquitetura, variedade, orientação, placa, lote, ficha
As estruturas seguem um padrão arquitetónico comum, entrada voltada ao norte e placa de lote na borda norte, para manter coerência visual entre construções diferentes. O catálogo busca variedade (cada estrutura é diferente das outras) sem perder a identidade de subúrbio.

## Galeria
> estado: implementado-nao-testado · fonte: README do SONHEMINE · verificado: 2026-12-03 · palavras: galeria, mundo plano, mcworld, lotes, construir sozinho
Existe um mundo plano de galeria que se constrói sozinho com os lotes, para auditar as estruturas. Não foi aberto no Minecraft ainda.
