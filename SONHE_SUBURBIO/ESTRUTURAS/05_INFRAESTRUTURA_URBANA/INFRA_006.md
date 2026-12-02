# INFRA_006 — CRUZAMENTO EM X COM FAIXAS DE PEDESTRES

**IDENTIFICADOR:** INFRA_006
**NOME:** Cruzamento em X com faixas de pedestres
**CATEGORIA:** INFRAESTRUTURA URBANA
**SUBCATEGORIA:** Cruzamento
**TIPO DE UTILIZAÇÃO:** MODULAR
**DIMENSÕES:** 16 (leste–oeste, x) × 2 (altura, y) × 16 (norte–sul, z) blocos
**ORIENTAÇÃO:** Frente: NORTE (lado de menor z) · Traseira: SUL · Lateral direita: LESTE · Lateral esquerda: OESTE. Carregar sempre com `0_degrees`.
**PONTO DE ORIGEM:** canto noroeste da camada de terreno: x=0, y=0, z=0 (y=0 é a superfície do lote; a construção começa em y=1). Ao carregar, o canto indicado nas coordenadas do comando é o noroeste.
**MATERIAIS PRINCIPAIS:** liso pedra laje (20), pedra tijolo laje (15), tijolo laje (8), de chão placa (1)
**FINALIDADE:** Nó de encontro de ruas.
**DESCRIÇÃO ARQUITETÔNICA:** Cruzamento de duas ruas de mão dupla em um módulo 16x16: quatro cantos de calçada com meio-fio arredondado, faixas de pedestres brancas nas quatro bocas e linhas de retenção. As quatro pistas entram nas bordas em z = 4..12 (oeste/leste) e x = 4..12 (norte/sul).
**CARACTERÍSTICAS VISUAIS:** Ver descrição arquitetônica; paleta de 12 estados de bloco distintos e 44 blocos construídos.
**SENSAÇÃO QUE DEVE TRANSMITIR:** Esquina movimentada que nunca está movimentada.
**LOCAL RECOMENDADO:** Centro de quadras.
**COMPATIBILIDADE:** Minecraft Bedrock Edition (formato `.mcstructure`, sem Script API, sem experimentos); carregável por `/structure load sonhe:infra_006 x y z 0_degrees`.
**OBSERVAÇÕES DE AUDITORIA:** Estado: PENDENTE (aguardando auditoria do responsável). Validação automática: aprovada. Placa em x=1, z=0 (borda norte), texto: INFRA_006 / Cruzamento X / 4 bocas / Faixas. Sem entrada (elemento externo). Nível de estranheza: 0/3. 
