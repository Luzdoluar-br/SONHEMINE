# Padrão arquitetônico — direção criativa do Subúrbio de SONHE

O Subúrbio não deve parecer um mapa genérico de Minecraft. Deve parecer **um bairro familiar, nostálgico, tranquilo e ligeiramente estranho**: um lugar que poderia ter sido habitado normalmente, onde a estranheza chega aos poucos.

Referências estéticas: dreamcore · liminal spaces · nostalgia · arquitetura suburbana · ambientes residenciais · paisagens tranquilas · familiaridade artificial · estranheza ambiental sutil.

## 1. Identidade comum (o que faz tudo pertencer ao mesmo universo)
* **Paleta desbotada e quente**: creme, rosa-antigo, azul-pálido, menta (cobre oxidado), amarelo-queimado, tijolo, madeira clara, cinza de concreto. Regra 60-30-10: 60% cor principal, 30% estrutura/material secundário, 10% acento. 3 a 5 cores por estrutura.
* **Luz de fim de tarde**: lanternas, velas e fogueiras de lareira; entradas sempre iluminadas; nenhuma luz fria ou neon.
* **Limpeza demais**: calçadas varridas, gramados aparados, tudo ligeiramente “novo demais” para um lugar com tanta história.
* **Materiais do bairro**: arenito liso e reboco claro, tijolo aparente, madeira descascada nos cantos e molduras, telhas de tijolo/ardósia/barro, cobre oxidado, concreto, grama, canteiros de flores pastel.

## 2. Régua de qualidade (aplicada a cada estrutura)
1. **Silhueta primeiro**: forma reconhecível de longe; telhado com inclinação; altura variada.
2. **Três camadas de profundidade** em toda fachada (recuo, plano principal, salientes: beirais, molduras, pilares, varandas).
3. **Nunca um bloco só**: 3+ blocos parecidos por superfície grande; nenhum acima de 70% do que se vê.
4. **Escala humana**: porta 1×2, pé-direito 3 (4 entre pisos), corredores ≥ 2, janelas com ritmo constante.
5. **Detalhe no ponto focal** (entrada); o resto respira.
6. **Luz é narrativa**: toda sala com luz; a entrada visível à noite.
7. **Interiores reais** nas construções completas: ambientes mobiliados, portas que abrem, escadas que sobem (3 de cabeça livre).
8. **Nada flutua**; portas completas com 2 de vão livre; folhas persistentes (não decaem).
9. **Variedade verdadeira**: forma, telhado, materiais, entrada, janelas, jardim e altura mudam entre estruturas irmãs — nada de “a mesma casa com outra cor”. O gerador rejeita cópias exatas e quase-cópias.

## 3. A escala da estranheza (`estranheza` 0 a 3, registrada em cada ficha)
| Nível | O que é | Proporção na biblioteca |
|---|---|---|
| **0** | Perfeitamente normal e acolhedor. | a maioria |
| **1** | Um detalhe fora do lugar (porta que dá para a parede, janela alta demais, duas chaminés, luz sempre acesa de dia, banco virado para o muro). | cerca de 1 em 5 |
| **2** | Algo claramente incomum, mas plausível (escada que termina no teto, piscina vazia ladrilhada, casa sem porta de frente). | poucas |
| **3** | Estranheza assumida — só nas **estruturas especiais** (SPEC). | só SPEC |

Estranheza por **composição visual** (escala, repetição, ausência, simetria demais); nunca por susto, sangue, mobs ou ruína de terror. Nem tudo é abandonado: o Subúrbio é habitável.

## 4. Padrões de lote e de identificação
* **Lote padrão** de até 48×48 (a caixa real é a do arquivo, em geral menor); rua de 4 blocos em volta na galeria.
* **Identificador único** `PREFIXO_NNN` (ex.: `HOUSE_001`), sempre com três dígitos, por categoria: HOUSE, SHOP, INST, PLAZA, INFRA, LIGHT, ARCH, FURN, VEG, AUX, SPEC. Estrutura no Bedrock: `sonhe:house_001`.
* **Placa física** em toda estrutura: 4 linhas — identificador / nome curto / descrição em duas linhas; cada linha com **no máximo 15 caracteres** (e ≤ 84 px de largura calculada). Texto completo só na ficha.
* **Ficha técnica** com 16 campos obrigatórios; **descrição específica** (o que é e por que existe), nunca genérica.

## 5. Direções por categoria
* **Residências**: reboco claro, cantos de tronco descascado, beirais, telhado de duas ou quatro águas, varandas de coluna, garagem lateral, jardim com cerca baixa, caixa de correio. Interior mobiliado.
* **Comércios**: vitrine em vidro, toldo listrado de lã, letreiro, calçada com mesa ou banca; balcão e prateleiras por dentro.
* **Instituições**: escala maior, entrada marcante, escadaria, mastro/torre/sino; salas reais.
* **Espaços públicos**: caminhos de pedra, bancos, árvores de sombra, canteiros; equipamentos de brincar.
* **Infraestrutura**: asfalto cinza-escuro, meio-fio, faixa central; peças modulares que emendam pela borda.
* **Iluminação e sinalização**: postes de ferro e madeira, lanternas, placas feitas de blocos (nunca placas de texto).
* **Elementos arquitetônicos / mobiliário / complementares**: peças isoladas bem acabadas, sobre base visível.
* **Vegetação**: troncos irregulares, copas assimétricas, raízes aparentes, flores pastel; terrenos abandonados com mato alto.
* **Especiais**: o lugar onde a estranheza cresce (casas esvaziadas, poolrooms, corredores de casas iguais, o relógio parado).
