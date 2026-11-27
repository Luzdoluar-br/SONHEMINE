# Guia do construtor — Subúrbio de SONHE

Como escrever e testar estruturas da biblioteca (300 no total). Leia inteiro antes de começar.

## 1. Rodar, validar e ver
Sempre com `python -I` (isola o `sys.path`) e `PYTHONIOENCODING=utf-8`. A raiz do repositório é `SONHEMINE/`.

```
python -I ferramentas/gerar.py HOUSE_001 --seco          # constrói + valida (não grava). Tem que dar "OK" e nenhum ERRO
python -I ferramentas/gerar.py --cat HOUSE --seco         # uma categoria inteira
python -I ferramentas/gerar.py HOUSE_001                  # grava .mcstructure/.json/.md em SONHE_SUBURBIO/ESTRUTURAS/
python -I ferramentas/ver.py HOUSE_001 frente ne so topo  # fotos em _render/HOUSE_001/  (≈25 s cada; abra com Read)
python -I ferramentas/ver.py HOUSE_001 c0 c1              # planta do andar (corta o telhado/andares de cima)
python -I ferramentas/ver.py HOUSE_001 o:12,2,9,sul       # primeira pessoa: pé em (x,y,z), olhando norte|sul|leste|oeste
python -I ferramentas/ver.py --folha HOUSE                # folhas de contato (6 por imagem) de uma categoria — use isto para a revisão geral
```
**Você precisa olhar as imagens (Read nos PNG) e criticar como arquiteto antes de dar por pronto.** Cores muito afastadas: a vista
de longe lava a cor; confirme cor/forma com foto de perto. O renderizador não mostra entidades de bloco reais nem prova o jogo.

## 2. Convenção oficial (vale para as 300, sem exceção)
* Coordenadas locais: **x = leste, z = sul, y = cima**. Origem (0,0,0) = canto **noroeste**, camada de terreno.
* **FRENTE = NORTE (z menor).** Porta/fachada principal no lado z baixo. Traseira = sul. Nunca gire nada.
* **y = 0 é o terreno** (superfície do lote); a construção começa em y = 1. O lote é `W` (x) por `D` (z) e **cada coluna (x,z) do lote
  tem bloco em y=0** (o `Lote` já preenche com grama; sobrescreva com calçada, asfalto, terra... à vontade).
* Limites: **W ≤ 48, D ≤ 48, altura ≤ 40**. Estruturas pequenas usam lote pequeno (ex.: banco 7×7). O lote é a caixa exata do arquivo.
* **Placa de identificação**: o gerador coloca sozinho em (`l.placa_x`, y=1, z=0), de pé, virada para o norte. Escolha `l.placa_x` num ponto
  livre da borda norte (sobre calçada/grama, sem bloquear caminho; a célula (x,1,0) precisa estar vazia). Textos da placa vêm do decorador.
  Cada linha: **≤ 15 caracteres** e ≤ 84 px (o `validar` confere). Sem acento é mais seguro. Linha 1 é sempre o ID (automático).
* Entrada/acesso: em edifícios, `l.pontos["entrada"] = (x, 2, z_da_porta)` com a porta na parede norte; `l.salas` lista os ambientes
  `(nome, x1, z1, x2, z2, y_do_pé)` — o validador confere se todos são alcançáveis a pé a partir da entrada e se têm luz.

## 3. Como registrar uma estrutura
```python
from ..registro import estrutura
@estrutura("SHOP_001", "Mercadinho do Seu Zé", "Mercadinho", "COMPLETA", (30, 28),      # id, nome completo, subcategoria, uso, (W, D)
           desc="...2 a 4 frases ESPECÍFICAS: forma, materiais, detalhes, o que se vê...",
           finalidade="por que existe, o que faz no bairro",
           sensacao="sensação desejada", local="onde usar",
           placa=("Mercadinho", "Seu Ze", "Aberto 7h-19h"),          # (nome curto, linha 3, linha 4) — ≤ 15 chars cada
           estranheza=0)                                             # 0 familiar … 3 claramente estranha
def shop_001(l):
    ...   # l é um Lote; construa tudo aqui
```
`uso` ∈ COMPLETA (construção independente) · MODULAR (peça que combina com outras) · AMBIENTAL (composição visual) · INDIVIDUAL (elemento isolado).
**Proibido** texto genérico ("casa bonita", "estrutura decorativa"). A ficha tem que dizer o que a coisa é e por que existe.
Cada módulo de construtores cria um arquivo `ferramentas/sonhe/construtores/<nome>.py` (já criado como módulo vazio, se for o seu) e só ele.

## 4. API do `Lote` e do kit (leia o código; são arquivos curtos)
* `nucleo.py` — `Lote` (`ponto/p`, `caixa`, `piso`, `parede`, `ar`, `n(x,y,z)` nome do bloco, `vazio`, `dentro`, `entidade`, `finalizar`),
  helpers de bloco: `esc(nome,dir,inv)` escada (dir = lado para onde SOBE: `L,O,S,N` = leste, oeste, sul, norte), `laj(nome,topo)`, `tronco(nome,eixo)`,
  `folha(nome)` (**sempre use `folha()`: persistente, não decai**), `lanterna(pendurada)`, `bloco_porta(madeira,fora,superior)`, `portao`, `maq` (forno/defumador:
  frente), `cerca_nome`, `pal([(bloco,peso)...], semente)` mistura ponderada, `B()`. Nomes sem prefixo (`"oak_planks"`) valem.
* `paletas.py` — `PAREDES` (18 identidades), `TELHADOS` (14), `PISOS`, `paleta_parede(nome, seed)`, `telhado(nome)`.
* `telhados.py` — `duas_aguas`, `suave` (1:2), `quatro_aguas`, `uma_agua`, `plano` (platibanda).
* `plantas.py` — `arvore(l,x,z,especie)` (carvalho, betula, pinheiro, cerejeira, ipe, ipe_rosa, mangueira, palida, palmeira, jovem, outono, acacia),
  `arbusto`, `canteiro`, `gramado`, `cerca_viva`, `flor`.
* `mobilia.py` — `Sala` + peças (sofá, mesa, cozinha, quarto...) que se encostam nas paredes; `mobiliar(l, sala, estilo)`.
* `casa.py` / `casas.py` — blocos de construção de edificações (corpo com andares, janelas, porta, escada interna, telhado, varanda, garagem, chaminé,
  carro) e `montar_casa(l, **cfg)`: uma casa completa por configuração (ver `PADRAO` em casas.py). Serve para residências e vários comércios/instituições.
* `construcao/` (base vendorizada) — `Cena` tem `cilindro`, `esfera`, `cupula`, `arco_redondo`, `linha`, etc. (o `Lote` herda).
* Níveis em edifícios: piso do térreo em y=1 (pé em y=2); cada andar 4 de pé-direito (forro em y=1+4k); janelas em y=fy+2..fy+3.
* Pode criar helpers próprios em `ferramentas/sonhe/apoio_<seumodulo>.py`. **Não edite os arquivos compartilhados** (nucleo, casa, casas, mobilia,
  paletas, telhados, plantas, validar, ficha, registro, gerar); se achar um bug neles, contorne localmente e descreva no relatório final.

## 5. Regras de bloco (Bedrock) que já deram erro
* Use só IDs de `ferramentas/construcao/blocos_validos.txt` (sem `minecraft:`). Ex.: carvalho = `wooden_door`, `trapdoor`, `fence_gate`, `wooden_pressure_plate`;
  demais madeiras `spruce_door`, `spruce_trapdoor`... Terracota lisa = `hardened_clay`. Tijolo = `brick_block`. Nether brick = `nether_brick`.
  Caminho de terra = `grass_path`. `light_block_N` = luz invisível (evite). **Sem blocos experimentais** (escadas/lajes de concreto ou lã, etc.).
* Estados: ver `ferramentas/construcao/estados_validos.json`. Booleanos são `True/False`. `esc()`, `laj()`, `bloco_porta()` já fazem certo.
* **Nada de `bed`** (exige entidade): cama = lã. Sem baús com conteúdo, sem placas além da de identificação, sem estandartes/cabeças (entidades).
* Alçapões abertos e trapdoor `direction` não foram provados no jogo: use só **fechados** (decoração plana). Cerca, vidraça, muro e escada de telhado:
  o `finalizar()` completa as conexões. Lanterna pendurada precisa de bloco em cima. Folha persistente (`folha()`). Água só selada nos 4 lados.
* Nada flutua: peça sem encostar no resto = erro (`PEÇA SOLTA`). Portas completas (2 blocos), com 2 de vão livre dos dois lados.
* Escada de telhado/degrau: confira no render para onde sobe. Escada interna com 3 de cabeça livre.

## 6. Qualidade (a régua)
1. **Silhueta primeiro**: forma reconhecível de longe; telhado com inclinação (nunca laje, exceto estilo moderno); altura variada.
2. **Três camadas de profundidade** em toda fachada (recuo, plano, salientes: beirais, molduras, pilares, floreiras, marquises).
3. **Nunca um bloco só**: 3+ blocos parecidos por superfície grande, nenhum acima de 70%. Paleta 60-30-10, 3 a 5 cores por estrutura.
4. **Escala humana**: porta 1×2, pé-direito 3, corredor ≥ 2, degraus de 1. **Detalhe no ponto focal** (entrada); o resto respira.
5. **Luz é narrativa**: lanterna/vela onde há informação; todo ambiente interno com luz; entrada visível à noite.
6. Interior real nas edificações "COMPLETA": ambientes mobiliados, porta que abre, escada que sobe. Elementos pequenos podem ser só a peça, bem acabada.
7. **Variedade de verdade**: cada estrutura diferente das irmãs em forma E materiais (nada de mesma peça com cor trocada). O gerador rejeita cópias exatas.
8. Funcional: dá para andar, abrir, entrar, sentar-se perto, ver a placa.

## 7. Direção criativa (não altere a identidade)
SONHE = **bairro familiar, nostálgico, tranquilo e levemente estranho** (dreamcore, liminal, arquitetura suburbana, familiaridade artificial).
Tudo no mesmo universo: pastéis desbotados, tijolo, madeira clara, cobre oxidado, calçadas limpas, luz quente de fim de tarde. **Não** transformar tudo
em ruína nem em terror. A estranheza é **sutil e gradual**: `estranheza=0` (maioria, ~65%): perfeitamente normal e acolhedor; `1`: um detalhe fora do lugar
(porta que dá para a parede, janela alta demais, duas chaminés, luz sempre acesa de dia, cadeira de praia no telhado); `2`: algo claramente
incomum mas plausível (escada que termina no teto, cômodo sem saída, casa sem porta de frente, piscina vazia ladrilhada); `3` (só em SPEC): estranheza assumida.
Estranheza por **composição visual**, não por susto: nada de sangue, caveiras, mobs. Mantenha a placa e a ficha sinceras sobre o que é estranho.

## 8. Entrega do módulo
Ao terminar: todas as suas estruturas com `--seco` sem ERRO; revisadas em folhas de contato E em fotos de perto das mais complexas (frente + um 3/4 + planta se
tiver interior); corrigidas; relatório curto (≤ 25 linhas): quantas feitas, o que ficou fraco, bugs do kit encontrados, o que foi realmente visto em render.
Não declare que "funciona no Minecraft": só dá para afirmar o que foi validado por código e visto em render.
