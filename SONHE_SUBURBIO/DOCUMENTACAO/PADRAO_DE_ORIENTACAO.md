# Padrão de orientação — regra obrigatória

Vale para **todas as 300 estruturas**, sem exceção. Nenhuma estrutura é gerada com orientação aleatória e **nenhuma é girada ao carregar**.

## 1. A regra
| Lado | Direção | Eixo |
|---|---|---|
| **Frente** | **NORTE** | z menor |
| Traseira | SUL | z maior |
| Lateral direita (olhando de frente, de fora) | LESTE | x maior |
| Lateral esquerda | OESTE | x menor |

No Minecraft, **leste = +x, sul = +z, norte = −z**. Quem está de pé no lado norte, olhando para o sul, vê a fachada.

## 2. Origem, coordenadas e altura de referência
* **Origem (0, 0, 0)** = canto **noroeste** da estrutura, na **camada de terreno**. É o canto que o jogo usa como âncora no `/structure load`.
* **y = 0 é a camada de terreno** (a superfície do lote: grama, calçada, asfalto…). A construção começa em **y = 1**. Ao colocar, o `y` do comando é o do **bloco de superfície** onde a estrutura deve assentar (o chão onde você pisa, um bloco abaixo dos seus pés).
* **Dimensões** = caixa exata do arquivo: `x` (leste–oeste) × `y` (altura) × `z` (norte–sul), registradas na ficha, no `.json` e no catálogo. Limites do lote padrão: 48 × 40 × 48.
* **Cada coluna (x, z) tem bloco em y = 0.** Por isso a caixa do arquivo é exatamente a pegada declarada e o canto noroeste é sempre o ponto (0,0,0).
* **Limites**: a estrutura nunca passa da própria caixa; a vegetação e os telhados ficam dentro dela.

## 3. Como a orientação é registrada
* Metadado `.json` → `orientacao`: `{frente: NORTE, traseira: SUL, direita: LESTE, esquerda: OESTE, rotacao_ao_carregar: "0_degrees"}`, mais `entrada` (porta principal, quando há) e `placa` (posição e direção).
* Ficha `.md` → campos ORIENTAÇÃO e PONTO DE ORIGEM.
* No próprio mundo: a **placa de identificação** fica sempre na **borda norte** (z = 0) e é virada para o **norte** (`ground_sign_direction = 8`). Onde se vê a placa, está a frente.

## 4. A frente de cada construção está identificada
* Edificações: a **porta principal** (e a fachada com varanda/vitrine/entrada) fica na parede norte; a porta tem `minecraft:cardinal_direction = north` (o lado de fora olha para o norte).
* Elementos sem frente evidente (postes, bancos, árvores, canteiros, módulos de rua): **convenção** — a frente é o lado norte; a placa fica no lado norte; peças com “lado de uso” (bancos, abrigos, caixas de correio, orelhões) têm o uso voltado para o norte, salvo indicação na ficha. Peças simétricas ou radiais (fonte, rotatória, árvore): a convenção vale apenas para a placa e para a caixa do arquivo.
* Peças modulares de rua: a pista cruza as bordas leste/oeste/norte/sul do lote sempre na mesma posição, para emendar (descrito na ficha).

## 5. Orientação visual ≠ orientação do arquivo
A orientação **visual** é o que se vê (a fachada para o norte). A orientação **do arquivo** é como os blocos estão gravados: o arquivo guarda os blocos em ordem x→y→z a partir do canto de menor x, y, z. **Nada é espelhado nem girado na exportação.** Ao colocar com `0_degrees`, o arquivo é copiado sem rotação, então os dois coincidem. Usar `90_degrees`, `180_degrees` ou `270_degrees` gira a estrutura inteira (inclusive a placa e as portas) e **quebra o padrão** — o catálogo e as funções nunca fazem isso.

## 6. Como é validado
Automático (por arquivo, **relido do disco depois da exportação**): origem em (0,0,0); caixa = pegada declarada; terreno completo em y=0; placa na borda norte com `ground_sign_direction=8`; porta de entrada `north`; posições do arquivo iguais às do metadado. Automático (nos pacotes): o `.mcstructure` dentro do `.mcaddon` é idêntico (SHA-256) ao arquivo da biblioteca; todo comando emitido pelo catálogo/galeria usa `0_degrees` (teste com API simulada).
Dentro do Minecraft: ver `RELATORIO_DE_TESTES.md` (o que foi e o que não foi possível testar no jogo).

## 7. Armadilhas
* `/structure load` com rotação ou espelho altera a orientação — não use.
* Se a estrutura aparecer “um bloco afundada/levantada”, o `y` do comando não era o do bloco de superfície.
* Se faltar um pedaço, o terreno ao redor ainda não tinha carregado: chegue perto e repita.
