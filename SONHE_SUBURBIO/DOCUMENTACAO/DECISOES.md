# Registro de decisões técnicas

Decisões tomadas por critério profissional durante o projeto (nenhuma altera a identidade artística/narrativa).

| # | Decisão | Motivo |
|---|---|---|
| 1 | **Repositório SONHEMINE** estava vazio: a organização (`SONHE_SUBURBIO/…`, `ferramentas/`, `ENTREGAS/`) foi definida aqui seguindo o modelo pedido. A base de construção foi **vendorizada** do repositório do próprio dono (*Buildskillminecraft*). | Nada a respeitar/sobrescrever; reaproveitar o que o dono já validou no jogo (exportador `.mcstructure`, lista oficial de blocos, auditoria E-xx). |
| 2 | **Estruturas geradas por código** (Python, paramétrico), uma função por estrutura, `.mcstructure` formato 1. | 300 estruturas reproduzíveis, auditáveis e corrigíveis em lote; é o formato que o jogo do dono já carregou (Vila Pedra-Musgo). |
| 3 | **Frente = NORTE, origem noroeste, y=0 = terreno com coluna cheia.** | Caixa do arquivo = pegada declarada; ponto (0,0,0) previsível; fácil emendar peças de rua. |
| 4 | **Camas simuladas** (lã) em vez do bloco `bed`. | `bed` precisa de entidade de bloco e a orientação do estado `direction` nunca foi provada no jogo; a cama some se mal formada. |
| 5 | **Placa de identificação = `standing_sign` + entidade de bloco `Sign`** (4 linhas, ≤15 caracteres, ≤84 px). A galeria **confere e corrige o texto** pela Script API depois de carregar. | A escrita de entidades de bloco em `.mcstructure` ainda não tinha sido provada pelo dono no jogo; o passo de conferência cobre o risco. |
| 6 | **Folhas sempre persistentes**; **alçapões só fechados**; **sem estandartes/cabeças/baús com conteúdo**; **sem blocos experimentais** (escadas de concreto/lã etc.). | Evitar decaimento, orientações não provadas e dependência de experimentos. |
| 7 | **Três pacotes**: *Biblioteca* (só dados: estruturas + funções, sem script), *Catálogo* (script, depende da Biblioteca), *Galeria* (script, só no mundo da galeria). | Se o script falhar por versão, a Biblioteca continua funcionando por comando e por função. A galeria não contamina o pacote principal. |
| 8 | **Script API estável 2.0.0** (`@minecraft/server` e `@minecraft/server-ui`), sem beta. Tipos conferidos com `tsc` contra os tipos oficiais. | Pedido: não depender de APIs experimentais sem necessidade; 2.0.0 é a primeira estável da série 2.x. |
| 9 | **Item de acesso = bússola nomeada** (sem item customizado). | Item customizado exigiria JSON de item + resource pack e textura; a bússola nomeada não depende de nada além de script. |
| 10 | **Colocação por `structure load` (comando)**, não por `structureManager.place`. | É o caminho já provado no jogo do dono (funções do pacote da Vila). |
| 11 | **Galeria = mundo plano que se constrói sozinho** na primeira entrada (comandos `structure load` por lote, em áreas de carregamento temporárias), em vez de um mundo com chunks pré-gravados. | Gravar chunks (LevelDB) à mão, sem poder abrir o jogo para conferir, seria mais arriscado que usar os comandos oficiais; o `level.dat` vem de um modelo real do jogo (1.26.63), com os tipos NBT exatos. |
| 12 | **Lote 48×48 + rua de 4**, 10 colunas por categoria, marcador de identificação na rua ao norte de cada lote. | Terrenos padronizados, espaço entre construções, fácil achar qualquer ID. |
| 13 | **Estranheza em escala 0–3 registrada em cada ficha**, concentrada nas estruturas especiais. | Atende “a estranheza deve aparecer gradualmente”. |
| 14 | **Testes automatizados separados dos testes dentro do jogo**; nada estático é apresentado como teste no Minecraft. | Exigência do projeto. |
