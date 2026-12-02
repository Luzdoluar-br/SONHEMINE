# Plano das 300 estruturas do Subúrbio de SONHE

Plano **slot a slot**: cada identificador tem uma ideia própria, uma assinatura de silhueta (o que o torna reconhecível de longe) e uma nota de estranheza. A coluna **Lote** diz em qual lote a peça será feita (0 = já existe). O que está de fato construído é o que aparece em `CATALOGO_GERAL.md`.

Este arquivo é lido por `ferramentas/coesao.py` (contagem por categoria, sequência de IDs, distribuição de estranheza, nomes das já construídas). **Mantenha o formato das linhas da tabela.**

## Regras que valem para todos os lotes

1. **Qualidade antes de quantidade.** Um lote só entra se cada peça passou: validação (`gerar.py ID --seco` sem erro), vista de fora, vista de perto, vista de fim de tarde e leitura da ficha. Peça fraca volta para a fila, não vira "enchimento".
2. **Sem repetição disfarçada.** Cada ideia tem silhueta própria. Variantes de cor ou de 1 bloco não contam. Antes de aceitar uma casa, comparar o volume e o telhado com todas as casas já feitas (`ver.py --folha HOUSE`).
3. **Orientação única.** x leste, z sul, y cima. FRENTE = NORTE. Placa em `z = 0`, virada para o norte. Nada é girado.
4. **Estranheza só por composição.** Escala, repetição, ausência, luz, simetria. Nada de sangue, caveiras, monstros, violência. **Não explicar nada**: a placa e a ficha descrevem o que se vê, nunca o motivo.
5. **Estranheza por nível (0 a 3):** 0 = totalmente familiar; 1 = um detalhe fora do lugar que só se percebe de perto; 2 = percebe-se de longe, mas continua plausível; 3 = claramente impossível, **só em `SPEC`**.
6. **Distribuição-alvo no conjunto:** nível 0 em 63% a 72%, nível 1 em 17% a 24%, nível 2 em 3% a 8%, nível 3 apenas em SPEC (até 4%). Conferida por `coesao.py`.
7. **Luz de fim de tarde é a luz da casa.** Nas vistas de revisão, usar `sunset`. Fonte de luz sempre visível ou escondida (`light_block`), nunca uniforme.
8. **Nada de lore central.** As pistas ambientais ficam em `docs/PISTAS.md` e só entram com aprovação do dono.
9. **Sem blocos problemáticos:** sem `bed`, sem baú com conteúdo, alçapão só fechado, folhas sempre persistentes, sem blocos experimentais.

## Ordem dos lotes

| Lote | Conteúdo | Por quê nessa ordem |
| --- | --- | --- |
| 1 (**entregue**) | Peças pequenas: FURN_001–006, AUX_001–004, VEG_001–005 | Categorias vazias; peças pequenas fixam paleta, escala e jeito de iluminar antes das grandes |
| 2 | FURN_007–025, AUX_005–015, LIGHT_007–020 | Fecha as peças pequenas |
| 3 | VEG_006–035, ARCH_005–035 | Vegetação e fechamentos que as casas vão usar |
| 4 | INFRA_002–035 | Ruas modulares (todas em 16x16, emendam entre si) |
| 5 | PLAZA_001–020 | Praças usam ruas, mobiliário e vegetação já prontos |
| 6 | SHOP_002–025 | Comércios de esquina e de rua |
| 7 | INST_001–015 | Instituições (maiores) |
| 8 | HOUSE_003–023 | Casas, primeira metade |
| 9 | HOUSE_026–045 | Casas, segunda metade |
| 10 | SPEC_005–030 | Especiais por último: dependem de tudo ter vocabulário comum |

## Tabela dos 300

Colunas: **ID** · ideia · assinatura de silhueta · **E** (estranheza) · **Lote** (0 = já construída).

### Residências (45)

| ID | Ideia | Assinatura | E | Lote |
| --- | --- | --- | --- | --- |
| HOUSE_001 | Residência familiar de dois andares | duas águas, empena frontal | 0 | 0 |
| HOUSE_002 | Casa térrea de esquina azul-pálido | quatro águas baixas | 0 | 0 |
| HOUSE_003 | Sobrado geminado | dois telhados em V colados, cores diferentes | 0 | 8 |
| HOUSE_004 | Casa de enxaimel de esquina | vigas escuras e empena escalonada | 0 | 8 |
| HOUSE_005 | Chalé de pedra | chaminé alta de pedra | 0 | 8 |
| HOUSE_006 | Casa A-frame | triângulo alto até o chão | 0 | 8 |
| HOUSE_007 | Casa de telhado borboleta | V invertido, calha central | 0 | 8 |
| HOUSE_008 | Casa sobre pilotis | caixa elevada com escada externa | 0 | 8 |
| HOUSE_009 | Casa colonial de varanda contínua | beiral longo e janelas altas | 0 | 8 |
| HOUSE_010 | Bangalô de tijolo aparente | alpendre baixo de pilares curtos | 0 | 8 |
| HOUSE_011 | Sobrado com torre de esquina | torre cilíndrica com chapéu cônico; detalhe: janela redonda do sótão sem cortina e com luz | 1 | 8 |
| HOUSE_012 | Duas casas ligadas por passarela coberta | dois volumes e um corredor aéreo | 0 | 8 |
| HOUSE_013 | Casa com garagem integrada | porta de enrolar em primeiro plano | 0 | 8 |
| HOUSE_014 | Casa-ateliê com claraboia | água única voltada para o norte, vidro | 0 | 8 |
| HOUSE_015 | Casa com mirante no telhado | pequena cabine sobre o telhado | 0 | 8 |
| HOUSE_016 | Casa de vila (corredor de portas) | fachada estreita repetida em fila | 1 | 8 |
| HOUSE_017 | Casa de esquina com loja fechada embaixo | térreo com marquise e persiana | 0 | 8 |
| HOUSE_018 | Casa de varanda em L com rede | varanda envolve duas faces | 0 | 8 |
| HOUSE_019 | Casa modernista de cobogó | caixa horizontal com parede vazada | 0 | 8 |
| HOUSE_020 | Casa de uma água inclinada | rampa única de telhado | 0 | 8 |
| HOUSE_021 | Casa de madeira verde-menta | tábuas horizontais e frontão simples | 0 | 8 |
| HOUSE_022 | Casa com estufa anexa | volume de vidro encostado | 0 | 8 |
| HOUSE_023 | Casa pequena de quintal fundo | casa curta e lote comprido com varal | 0 | 8 |
| HOUSE_024 | Casa cubo branco com balanço | cubo suspenso sobre a entrada | 0 | 0 |
| HOUSE_025 | Casa-pátio de concreto e madeira | anel em volta de um pátio | 1 | 0 |
| HOUSE_026 | Casa com escada externa e lavanderia | escada lateral até o segundo andar | 0 | 9 |
| HOUSE_027 | Casa de fachada de azulejo | painel azul e branco | 0 | 9 |
| HOUSE_028 | Casa rosa de portão baixo | cor forte, portão de ferro curto | 0 | 9 |
| HOUSE_029 | Casa de muro alto e ipê | só o telhado aparece sobre o muro | 0 | 9 |
| HOUSE_030 | Casa de beco | quatro blocos de frente, muito funda | 1 | 9 |
| HOUSE_031 | Casa de cortinas sempre fechadas | todas as janelas vedadas, luz por trás | 1 | 9 |
| HOUSE_032 | Casa de portão azul-céu | portão da cor exata do céu da tarde | 1 | 9 |
| HOUSE_033 | Duplex de varandas sobrepostas | duas varandas empilhadas | 0 | 9 |
| HOUSE_034 | Casa de telhado verde | grama no telhado | 0 | 9 |
| HOUSE_035 | Casa com oficina anexa | galpão baixo ao lado | 0 | 9 |
| HOUSE_036 | Casa de campo de cerca branca | cerca baixa e caixa de correio | 0 | 9 |
| HOUSE_037 | Casa em declive | meio-nível, escada interna visível | 0 | 9 |
| HOUSE_038 | Casa de esquina chanfrada | canto cortado a 45 graus | 0 | 9 |
| HOUSE_039 | Casa de pé-direito alto e rede | varanda funda de pé-direito duplo | 0 | 9 |
| HOUSE_040 | Casa de janelas de guilhotina | persianas de madeira | 0 | 9 |
| HOUSE_041 | Casa de tijolo vermelho e duas águas coloridas | telhado de duas cores | 0 | 9 |
| HOUSE_042 | Casa de dois quintais | quintal de frente e de fundo com portão | 0 | 9 |
| HOUSE_043 | Casa com o número da vizinha | a placa de número mostra o da casa ao lado | 1 | 9 |
| HOUSE_044 | Casarão de vitral | janela de vitral no frontão | 0 | 9 |
| HOUSE_045 | Casa de piscina vazia | piscina seca com escada e uma boia | 1 | 9 |

### Comércios (25)

| ID | Ideia | Assinatura | E | Lote |
| --- | --- | --- | --- | --- |
| SHOP_001 | Mercadinho do Seu Zé | toldo e caixotes de fruta | 0 | 0 |
| SHOP_002 | Padaria de esquina | toldo listrado e chaminé | 0 | 6 |
| SHOP_003 | Banca de jornal | quiosque de revistas; detalhe: todas as revistas com a mesma capa | 1 | 6 |
| SHOP_004 | Farmácia de cruz luminosa | cruz verde no alto | 0 | 6 |
| SHOP_005 | Barbearia de poste listrado | cilindro vermelho e branco; detalhe: a cadeira virada para a parede | 1 | 6 |
| SHOP_006 | Lanchonete de balcão | letreiro e balcão aberto | 0 | 6 |
| SHOP_007 | Papelaria e armarinho | vitrine em degraus | 0 | 6 |
| SHOP_008 | Floricultura de vitrine em arco | arco de vidro e vasos | 0 | 6 |
| SHOP_009 | Sorveteria do cone | cone gigante no telhado | 0 | 6 |
| SHOP_010 | Videolocadora | prateleiras todas com o mesmo título | 1 | 6 |
| SHOP_011 | Lavanderia self-service | fileira de portinholas redondas | 0 | 6 |
| SHOP_012 | Loja de TVs | vitrine de telas em chuvisco | 1 | 6 |
| SHOP_013 | Açougue de azulejo | fachada branca de azulejo | 0 | 6 |
| SHOP_014 | Sapataria de conserto | bota gigante como placa | 0 | 6 |
| SHOP_015 | Livraria de sebo | estantes até o teto, escada rolante de mão; detalhe: lombadas todas em branco | 1 | 6 |
| SHOP_016 | Relojoaria dos relógios diferentes | relógio na fachada, todos em horas diferentes | 1 | 6 |
| SHOP_017 | Loja de brinquedos | fachada de cubos coloridos; detalhe: todos os brinquedos virados para a rua | 1 | 6 |
| SHOP_018 | Feira de barracas | linha de toldos de cores | 0 | 6 |
| SHOP_019 | Lotérica | cabine e fila de grades | 0 | 6 |
| SHOP_020 | Salão de beleza | espelhos e cadeiras na vitrine | 0 | 6 |
| SHOP_021 | Loja de discos | vitrine de capas quadradas; detalhe: capas viradas para dentro | 1 | 6 |
| SHOP_022 | Quiosque de caldo de cana | engenho e toldo | 0 | 6 |
| SHOP_023 | Bar de esquina | mesas na calçada | 0 | 6 |
| SHOP_024 | Loja de fotografia | vitrine de retratos de ruas sem ninguém | 1 | 6 |
| SHOP_025 | Conveniência 24 horas | luz acesa, nunca com cliente | 1 | 6 |

### Instituições (15)

| ID | Ideia | Assinatura | E | Lote |
| --- | --- | --- | --- | --- |
| INST_001 | Escola municipal de dois pavilhões | pátio coberto e bandeira | 0 | 7 |
| INST_002 | Creche de fachada colorida | formas geométricas na parede | 0 | 7 |
| INST_003 | Posto de saúde | cruz e rampa de acesso | 0 | 7 |
| INST_004 | Biblioteca de bairro | janelas altas de leitura; detalhe: uma mesa de leitura posta e iluminada | 1 | 7 |
| INST_005 | Igrejinha de torre sineira | torre estreita com sino | 0 | 7 |
| INST_006 | Capela de rua | cabana com banco e vela | 0 | 7 |
| INST_007 | Quartel de bombeiros pequeno | porta alta de garagem e torre de mangueira | 0 | 7 |
| INST_008 | Agência dos correios | fachada amarela e caixa de correio; detalhe: todas as caixas postais com o mesmo número | 1 | 7 |
| INST_009 | Salão comunitário | telhado de duas águas e varanda | 0 | 7 |
| INST_010 | Subestação de energia | cerca e transformadores | 1 | 7 |
| INST_011 | Terminal de ônibus pequeno | marquise longa e bancos | 0 | 7 |
| INST_012 | Cinema de rua | marquise e cartaz | 1 | 7 |
| INST_013 | Centro cultural | átrio e rampa | 0 | 7 |
| INST_014 | Subprefeitura | escada e bandeiras | 0 | 7 |
| INST_015 | Escola de aula vazia | salas com lousa preenchida e carteiras arrumadas | 1 | 7 |

### Espaços públicos (20)

| ID | Ideia | Assinatura | E | Lote |
| --- | --- | --- | --- | --- |
| PLAZA_001 | Pracinha do coreto | coreto octogonal | 0 | 5 |
| PLAZA_002 | Praça de fonte | fonte em camadas | 0 | 5 |
| PLAZA_003 | Quadra poliesportiva | cercado de alambrado | 0 | 5 |
| PLAZA_004 | Parquinho clássico | balanços, gangorra, escorregador | 0 | 5 |
| PLAZA_005 | Campinho de terra | traves de madeira | 0 | 5 |
| PLAZA_006 | Praça de bancos em círculo | anel de bancos; detalhe: todos os bancos de costas para o centro | 1 | 5 |
| PLAZA_007 | Jardim de roseiras com pérgola | pérgola longa | 0 | 5 |
| PLAZA_008 | Largo da árvore grande | uma árvore e um banco circular | 0 | 5 |
| PLAZA_009 | Mirante de bairro | plataforma elevada | 0 | 5 |
| PLAZA_010 | Pista de skate rasa | curvas de concreto | 0 | 5 |
| PLAZA_011 | Horta comunitária | canteiros alinhados | 0 | 5 |
| PLAZA_012 | Calçadão de quiosques | fileira de quiosques | 0 | 5 |
| PLAZA_013 | Praça do relógio de sol | gnômon no centro | 1 | 5 |
| PLAZA_014 | Parquinho de um balanço só | um balanço alto no meio do nada | 1 | 5 |
| PLAZA_015 | Praça de piso xadrez | piso xadrez sem bancos | 1 | 5 |
| PLAZA_016 | Campo de várzea com arquibancada | arquibancada baixa de um lado | 0 | 5 |
| PLAZA_017 | Passarela sobre córrego | ponte pequena de madeira | 0 | 5 |
| PLAZA_018 | Praça de feira vazia | toldos abertos sem barraca | 1 | 5 |
| PLAZA_019 | Jardim de topiaria | arbustos em formas | 1 | 5 |
| PLAZA_020 | Anfiteatro de gramado | degraus de terra em arco; detalhe: um palco com uma única cadeira | 1 | 5 |

### Infraestrutura urbana (35)

Todas em módulo de **16x16**, pista em z = 4..12 (leste-oeste) e x = 4..12 (norte-sul), para emendar.

| ID | Ideia | Assinatura | E | Lote |
| --- | --- | --- | --- | --- |
| INFRA_001 | Rua local reta leste-oeste | pista reta | 0 | 0 |
| INFRA_002 | Rua local reta norte-sul | pista reta | 0 | 4 |
| INFRA_003 | Rua com estacionamento paralelo | baias marcadas | 0 | 4 |
| INFRA_004 | Rua sem saída com retorno | bolsão circular | 0 | 4 |
| INFRA_005 | Rua de paralelepípedo | piso de pedras irregulares | 0 | 4 |
| INFRA_006 | Cruzamento em X | quatro bocas, faixas | 0 | 0 |
| INFRA_007 | Cruzamento em T (ramal sul) | T deitado | 0 | 0 |
| INFRA_008 | Esquina em L (oeste-sul) | curva | 0 | 0 |
| INFRA_009 | Esquina em L (oeste-norte) | curva | 0 | 4 |
| INFRA_010 | Esquina em L (leste-sul) | curva | 0 | 4 |
| INFRA_011 | Esquina em L (leste-norte) | curva | 0 | 4 |
| INFRA_012 | Cruzamento em T (ramal norte) | T | 0 | 4 |
| INFRA_013 | Cruzamento em T (ramal oeste) | T | 0 | 4 |
| INFRA_014 | Cruzamento em T (ramal leste) | T | 0 | 4 |
| INFRA_015 | Cruzamento com canteiro central | canteiro e arvoreta | 0 | 4 |
| INFRA_016 | Rua com ciclovia | faixa verde de bicicleta | 0 | 4 |
| INFRA_017 | Faixa elevada de pedestres | lombada larga | 0 | 4 |
| INFRA_018 | Rotatória pequena | ilha central | 0 | 4 |
| INFRA_019 | Beco de pedestres | passagem estreita de degraus | 0 | 4 |
| INFRA_020 | Escadaria pública | lance longo com corrimão | 0 | 4 |
| INFRA_021 | Ponte sobre córrego | arco baixo e mureta | 0 | 4 |
| INFRA_022 | Bueiro e sarjeta | grelhas e meio-fio | 0 | 4 |
| INFRA_023 | Passagem de nível | cancela listrada e trilho; detalhe: a cancela sempre abaixada | 1 | 4 |
| INFRA_024 | Trilho de trem urbano | dois trilhos e dormentes | 0 | 4 |
| INFRA_025 | Plataforma de estação sem trem | plataforma e banco | 1 | 4 |
| INFRA_026 | Viaduto pequeno | pilares e vão | 0 | 4 |
| INFRA_027 | Túnel curto sob a ferrovia | boca de arco | 1 | 4 |
| INFRA_028 | Terreno baldio cercado | cerca e mato | 0 | 4 |
| INFRA_029 | Estacionamento de terra | baias de pedra | 0 | 4 |
| INFRA_030 | Calçada arborizada | árvores em canteiros quadrados | 0 | 4 |
| INFRA_031 | Rua de terra batida | sulcos de roda | 0 | 4 |
| INFRA_032 | Rua com remendos e tampas | asfalto remendado | 0 | 4 |
| INFRA_033 | Rua de faixa apagada | faixa quase sumida | 1 | 4 |
| INFRA_034 | Rua que termina em muro pintado | muro com a rua desenhada | 2 | 4 |
| INFRA_035 | Escada que sobe a um poste | degraus até uma luminária | 2 | 4 |

### Iluminação e sinalização (20)

| ID | Ideia | Assinatura | E | Lote |
| --- | --- | --- | --- | --- |
| LIGHT_001 | Poste pescoço de ganso | curva sobre a calçada | 0 | 0 |
| LIGHT_002 | Poste de lanterna em madeira | gaiola de vidro | 0 | 0 |
| LIGHT_003 | Poste duplo | travessa em T | 0 | 0 |
| LIGHT_004 | Poste de concreto moderno | haste reta e cabeça plana | 1 | 0 |
| LIGHT_005 | Balizadores de jardim | fila baixa | 0 | 0 |
| LIGHT_006 | Poste de madeira com fiação | travessas e transformador | 0 | 0 |
| LIGHT_007 | Semáforo de esquina | caixa de três luzes | 0 | 2 |
| LIGHT_008 | Placa de pare | octógono vermelho | 0 | 2 |
| LIGHT_009 | Placa de nome de rua | placa horizontal em haste | 0 | 2 |
| LIGHT_010 | Poste moderno de LED | cabeça longa | 0 | 2 |
| LIGHT_011 | Arandela externa de parede | luminária de parede | 0 | 2 |
| LIGHT_012 | Poste baixo de jardim | cogumelo de luz | 0 | 2 |
| LIGHT_013 | Letreiro luminoso de bar | caixa luminosa | 0 | 2 |
| LIGHT_014 | Placa de ponto de ônibus | disco no alto da haste; detalhe: placa sem número de linha | 1 | 2 |
| LIGHT_015 | Pisca amarelo de cruzamento | cabeça amarela | 0 | 2 |
| LIGHT_016 | Poste com fios cruzados | fios nos dois sentidos | 0 | 2 |
| LIGHT_017 | Poste de lâmpada apagada | uma apagada entre acesas | 1 | 2 |
| LIGHT_018 | Placa de zona escolar | losango amarelo | 0 | 2 |
| LIGHT_019 | Relógio de rua com luminária | relógio de coluna | 0 | 2 |
| LIGHT_020 | Poste de número repetido | placas de série iguais | 1 | 2 |

### Elementos arquitetônicos (35)

| ID | Ideia | Assinatura | E | Lote |
| --- | --- | --- | --- | --- |
| ARCH_001 | Muro de tijolo com pilares | pilares a cada 4 | 0 | 0 |
| ARCH_002 | Muro de reboco com telha | cobertura de telha | 0 | 0 |
| ARCH_003 | Muro de pedra seca | passadiço | 0 | 0 |
| ARCH_004 | Muro de cobogó | vazados | 0 | 0 |
| ARCH_005 | Portão de ferro duplo | duas folhas e lança | 0 | 3 |
| ARCH_006 | Portão de madeira baixo | folha única baixa | 0 | 3 |
| ARCH_007 | Cerca de ripas brancas | ponta de ripa | 0 | 3 |
| ARCH_008 | Cerca de arame e mourão | fio e poste | 0 | 3 |
| ARCH_009 | Grade de ferro com lança | barras e ponta | 0 | 3 |
| ARCH_010 | Muro baixo com vasos | vaso a cada 3 | 0 | 3 |
| ARCH_011 | Muro com buganvília | flor rosa subindo | 0 | 3 |
| ARCH_012 | Escada externa de concreto | lance encostado | 0 | 3 |
| ARCH_013 | Rampa de garagem | rampa e calha | 0 | 3 |
| ARCH_014 | Marquise de entrada | laje em balanço | 0 | 3 |
| ARCH_015 | Varanda módulo | piso, pilares e guarda-corpo | 0 | 3 |
| ARCH_016 | Pérgola de entrada | vigas cruzadas | 0 | 3 |
| ARCH_017 | Chaminé de tijolo | fuste e boné | 0 | 3 |
| ARCH_018 | Janela saliente | bay window | 0 | 3 |
| ARCH_019 | Platibanda decorada | friso | 0 | 3 |
| ARCH_020 | Escada de ferro espiral | helicoidal | 0 | 3 |
| ARCH_021 | Toldo de loja | toldo inclinado | 0 | 3 |
| ARCH_022 | Beiral de telha | ponta de telha | 0 | 3 |
| ARCH_023 | Caixa de correio no muro | nicho e fenda; detalhe: o número da casa não bate com o da rua | 1 | 3 |
| ARCH_024 | Portão de garagem de enrolar | painel horizontal | 0 | 3 |
| ARCH_025 | Colunata de arcos | arcos em fila | 0 | 3 |
| ARCH_026 | Pilar com número | número em azulejo | 0 | 3 |
| ARCH_027 | Mureta de contenção | patamar | 0 | 3 |
| ARCH_028 | Canteiro elevado | caixa de pedra | 0 | 3 |
| ARCH_029 | Caixa d'água de telhado | cilindro azul | 0 | 3 |
| ARCH_030 | Antena de TV de telhado | espinha de peixe | 0 | 3 |
| ARCH_031 | Janela com grade florida | grade e floreira | 0 | 3 |
| ARCH_032 | Porta sozinha em um muro | só a porta, sem casa | 2 | 3 |
| ARCH_033 | Janela pintada em parede cega | janela só desenhada | 1 | 3 |
| ARCH_034 | Escada que termina na parede | degraus até o muro | 2 | 3 |
| ARCH_035 | Corredor de muros paralelos | beco longo sem fim visível | 1 | 3 |

### Mobiliário urbano (25)

| ID | Ideia | Assinatura | E | Lote |
| --- | --- | --- | --- | --- |
| FURN_001 | Banco de praça de ripas | encosto inclinado, pés de ferro | 0 | 0 |
| FURN_002 | Ponto de ônibus coberto | telhado em laje e banco | 0 | 0 |
| FURN_003 | Telefone público (orelhão) | concha alaranjada | 0 | 0 |
| FURN_004 | Caixa de correio de rua | pilar azul com boca | 0 | 0 |
| FURN_005 | Bebedouro de coluna | coluna com bica | 0 | 0 |
| FURN_006 | Lixeira dupla de calçada | duas lixeiras e painéis cinza e azul | 0 | 0 |
| FURN_007 | Bicicletário | arcos de ferro | 0 | 2 |
| FURN_008 | Mesa de piquenique | mesa e bancos presos | 0 | 2 |
| FURN_009 | Banco de pedra de jardim | pedra lisa | 0 | 2 |
| FURN_010 | Barraca de feira | toldo e caixotes | 0 | 2 |
| FURN_011 | Hidrante | corpo vermelho | 0 | 2 |
| FURN_012 | Floreira urbana | caixa de flores | 0 | 2 |
| FURN_013 | Parquímetro | poste e visor; detalhe: visor marcando 00:00 | 1 | 2 |
| FURN_014 | Bicicleta amarrada a um poste | bicicleta e corrente | 0 | 2 |
| FURN_015 | Cavalete de obra | listras | 0 | 2 |
| FURN_016 | Balanço de pneu | corda e pneu | 0 | 2 |
| FURN_017 | Banco com guarda-chuva esquecido | guarda-chuva aberto ao lado | 1 | 2 |
| FURN_018 | Cabine de foto instantânea | cortina e banquinho | 1 | 2 |
| FURN_019 | Bica pública | pedra e cano | 0 | 2 |
| FURN_020 | Mural de avisos | cortiça e telhadinho; detalhe: só avisos em branco | 1 | 2 |
| FURN_021 | Varal comunitário | postes e fios | 0 | 2 |
| FURN_022 | Banco duplo de costas | dois bancos em um | 0 | 2 |
| FURN_023 | Relógio de calçada | relógio de coluna | 0 | 2 |
| FURN_024 | Máquina de refrigerante de rua | caixa iluminada | 1 | 2 |
| FURN_025 | Cadeira de praia solitária | uma cadeira na calçada | 1 | 2 |

### Vegetação (35)

| ID | Ideia | Assinatura | E | Lote |
| --- | --- | --- | --- | --- |
| VEG_001 | Carvalho de rua | copa larga e raízes aparentes | 0 | 0 |
| VEG_002 | Ipê amarelo | copa dourada e tronco reto | 0 | 0 |
| VEG_003 | Ipê rosa | copa rosa ampla | 0 | 0 |
| VEG_004 | Cerejeira de calçada | copa em camadas rosa | 0 | 0 |
| VEG_005 | Mangueira de quintal | copa densa e baixa | 0 | 0 |
| VEG_006 | Bétula dupla | dois troncos claros | 0 | 3 |
| VEG_007 | Pinheiro de esquina | cone alto | 0 | 3 |
| VEG_008 | Palmeira-imperial em fileira | quatro palmeiras alinhadas | 0 | 3 |
| VEG_009 | Árvore de outono | copa laranja | 0 | 3 |
| VEG_010 | Jabuticabeira | tronco coberto de frutos escuros | 0 | 3 |
| VEG_011 | Árvore de inverno | galhos nus e folhas no chão | 1 | 3 |
| VEG_012 | Sebe podada | muro verde reto | 0 | 3 |
| VEG_013 | Roseiral | arbustos de rosas | 0 | 3 |
| VEG_014 | Canteiro de hortênsias | bolas azuis e lilás | 0 | 3 |
| VEG_015 | Gramado de margaridas | tapete branco e verde | 0 | 3 |
| VEG_016 | Bambuzal | colunas finas altas | 0 | 3 |
| VEG_017 | Samambaias de sombra | folhagem baixa | 0 | 3 |
| VEG_018 | Girassóis | caules altos amarelos | 0 | 3 |
| VEG_019 | Lavanda | faixas lilás | 0 | 3 |
| VEG_020 | Horta de quintal | fileiras de canteiros | 0 | 3 |
| VEG_021 | Pomar pequeno | seis árvores baixas | 0 | 3 |
| VEG_022 | Parreira | videira em estrutura de madeira | 0 | 3 |
| VEG_023 | Buganvília em arco | arco florido | 0 | 3 |
| VEG_024 | Salgueiro | galhos caídos até o chão | 0 | 3 |
| VEG_025 | Árvore do balanço de pneu | carvalho e corda | 0 | 3 |
| VEG_026 | Casa na árvore | plataforma e escada de corda; detalhe: escada de corda recolhida | 1 | 3 |
| VEG_027 | Mata de fundo de quintal | árvores amontoadas | 0 | 3 |
| VEG_028 | Moita de capim alto | capim ao nível da cintura | 0 | 3 |
| VEG_029 | Jardim de pedras e musgo | pedras e musgo | 0 | 3 |
| VEG_030 | Cerejeira em chuva de pétalas | pétalas no chão | 0 | 3 |
| VEG_031 | Árvore de tronco muito claro | tronco e copa pálidos | 1 | 3 |
| VEG_032 | Alameda de árvores idênticas | seis árvores exatamente iguais | 1 | 3 |
| VEG_033 | Árvore de folhas caídas em círculo | círculo perfeito de folhas | 2 | 3 |
| VEG_034 | Canteiro de uma flor só | todas iguais, sem erro | 1 | 3 |
| VEG_035 | Árvore de copa quadrada | cubo de folhas perfeito | 2 | 3 |

### Complementares (15)

| ID | Ideia | Assinatura | E | Lote |
| --- | --- | --- | --- | --- |
| AUX_001 | Varal de quintal | duas hastes e fios de lã; detalhe: só lençóis brancos, todos do mesmo tamanho | 1 | 0 |
| AUX_002 | Balanço de quintal | pórtico de cerca com dois assentos e areia | 0 | 0 |
| AUX_003 | Casinha de cachorro | telhado em pirâmide e tigela | 0 | 0 |
| AUX_004 | Caixa d'água elevada | torre de quatro pés | 0 | 0 |
| AUX_005 | Churrasqueira de tijolo | forno e chaminé | 0 | 2 |
| AUX_006 | Galinheiro | cercado e poleiro | 0 | 2 |
| AUX_007 | Poço de pedra | anel e guincho | 0 | 2 |
| AUX_008 | Fusca de blocos | carro compacto | 0 | 2 |
| AUX_009 | Tanque de lavar roupa | pia e tábua | 0 | 2 |
| AUX_010 | Piscina inflável | anel colorido | 1 | 2 |
| AUX_011 | Lenha empilhada | pilha e cobertura | 0 | 2 |
| AUX_012 | Antena parabólica de quintal | prato inclinado | 0 | 2 |
| AUX_013 | Estufa de horta | arco de vidro | 0 | 2 |
| AUX_014 | Bicicleta encostada | bicicleta no muro | 0 | 2 |
| AUX_015 | Tenda de festa montada | tenda e mesas sem convidados | 1 | 2 |

### Estruturas especiais (30)

A "alma estranha". Nível 3 só aqui. Tudo por composição, sem explicar.

| ID | Ideia | Assinatura | E | Lote |
| --- | --- | --- | --- | --- |
| SPEC_001 | Sobrado abandonado de luz acesa | casa esvaziada, luz acesa | 1 | 0 |
| SPEC_002 | Casa de varanda esquecida | varanda coberta de lençóis | 1 | 0 |
| SPEC_003 | Chalé de madeira sob lençóis | móveis cobertos | 1 | 0 |
| SPEC_004 | Bangalô rosa e o carro sob o lençol | carro coberto | 2 | 0 |
| SPEC_005 | Rua sem saída de portões abertos | todos os portões abertos | 2 | 10 |
| SPEC_006 | Casa de número zero | placa de número 0 | 2 | 10 |
| SPEC_007 | Praça de bancos virados para a parede | bancos de frente para um muro | 2 | 10 |
| SPEC_008 | Alameda de postes acesos de dia | fila de luzes em plena claridade | 2 | 10 |
| SPEC_009 | Escola de lousa inacabada | lousa com a lição pela metade | 2 | 10 |
| SPEC_010 | Piscina vazia de luz acesa | luz azul no fundo seco | 2 | 10 |
| SPEC_011 | Casa de duas frentes iguais | fachada idêntica nos dois lados | 2 | 10 |
| SPEC_012 | Quarteirão de casas idênticas | cinco casas exatamente iguais | 2 | 10 |
| SPEC_013 | Banco e guarda-chuva sem chuva | guarda-chuva aberto | 1 | 10 |
| SPEC_014 | Ponto de ônibus sem rua | ponto no meio do gramado | 3 | 10 |
| SPEC_015 | Telefone que acende | orelhão com luz acesa | 2 | 10 |
| SPEC_016 | Escada para nada | lance que termina no ar | 3 | 10 |
| SPEC_017 | Porta no meio do gramado | batente sozinho | 3 | 10 |
| SPEC_018 | Sala de estar ao ar livre | sofá e tapete no gramado | 2 | 10 |
| SPEC_019 | Mesa posta no meio da rua | mesa para dois sem ninguém | 2 | 10 |
| SPEC_020 | Cinema de rua do cartaz vazio | marquise e cartaz branco | 1 | 10 |
| SPEC_021 | Casa sem janelas | caixa de paredes cegas e luz por baixo da porta | 2 | 10 |
| SPEC_022 | Casa só de janelas | paredes todas em vidraça | 3 | 10 |
| SPEC_023 | Praça de teto baixo | arcos que não deixam ficar de pé | 3 | 10 |
| SPEC_024 | Corredor de portas iguais | fila de portas ao ar livre | 3 | 10 |
| SPEC_025 | Varanda para o nada | varanda sem casa | 3 | 10 |
| SPEC_026 | Quarto montado na rua | cama simulada e abajur no asfalto | 3 | 10 |
| SPEC_027 | Rua que se repete | o mesmo trecho três vezes | 3 | 10 |
| SPEC_028 | Relógio parado no fim de tarde | torre com hora fixa | 1 | 10 |
| SPEC_029 | Casa de bonecas em escala real | móveis grandes demais | 3 | 10 |
| SPEC_030 | Casa onde sempre é fim de tarde | só luz baixa e quente por dentro | 1 | 10 |

## Como acompanhar

- `python -X utf8 -I ferramentas/coesao.py` confere este plano contra o registro (contagem, sequência, estranheza) e contra o que já existe.
- A coluna **Estado** não existe aqui de propósito: o que está construído é o que aparece em `CATALOGO_GERAL.md` (gerado por `docs.py`). Este arquivo só diz o que **deve** existir.
- Quando uma ideia mudar, edite a linha; não crie ID novo. Se uma peça do lote falhar na revisão, ela volta para o próximo lote, não é substituída por algo genérico.
