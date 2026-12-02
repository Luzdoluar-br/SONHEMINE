# Guia de auditoria

Nenhuma estrutura é considerada aprovada por ter sido gerada. **A aprovação é do responsável pelo projeto**, depois de ver a estrutura no jogo.

## 1. Estados
| Estado | Significado |
|---|---|
| **PENDENTE** | Gerada e validada por código; ninguém olhou ainda. É o estado de todas as 300 na entrega. |
| **EM REVISÃO** | O responsável está olhando ou pediu ajuste. |
| **APROVADA** | Aprovada pelo responsável: pode ser usada na construção definitiva. |
| **REJEITADA** | Não serve; ver *Problemas encontrados* e *Modificações necessárias*. |

## 2. Onde registrar
* **`CATALOGO_AUDITORIA.csv`** (abre no Excel/LibreOffice/Google Planilhas; separador `;`, UTF-8): uma linha por estrutura com **Identificador, Nome, Categoria, Estado da auditoria, Problemas encontrados, Modificações necessárias, Observações, Versão da estrutura**.
* O mesmo registro existe no `.json` de cada estrutura (`auditoria.estado`, `problemas`, `modificacoes`, `observacoes`) e na ficha (`OBSERVAÇÕES DE AUDITORIA`).
* Ao mudar uma estrutura, **suba a versão** (campo `versao`: 1.0.0 → 1.0.1 para ajuste, 1.1.0 para mudança de forma) e anote o motivo.

## 3. Como inspecionar na galeria (`SONHE_SUBURBIO_GALERIA.mcworld`)
1. Entre no mundo; ele se **constrói sozinho** na primeira vez (barra de progresso; ver `MANUAL_INSTALACAO_ANDROID.md`).
2. Toque com o **relógio “Guia da Galeria”**: lote seguinte/anterior, ir a uma categoria ou a um ID, reconstruir o lote.
3. Cada lote tem: **marcador na rua** (dois pilares da cor da categoria + placa com ID e nome) e a **placa da própria estrutura** na entrada. A rua ao norte do lote é por onde se chega: de lá se vê a **fachada**.
4. Inspecione por **fora** (as 4 faces, o telhado, o jardim) e por **dentro** (portas abrem; escadas sobem). O mundo é criativo: voe com duplo toque em pular. O mapa completo com coordenadas está em `GALERIA_DE_AUDITORIA/MAPA_DA_GALERIA.md`.

## 4. Checklist por estrutura
- [ ] **Placa** legível, com ID certo, sem texto cortado.
- [ ] **Frente** para o norte; entrada/uso voltados para a frente.
- [ ] **Silhueta** reconhecível; telhado/altura interessantes; sem “caixa”.
- [ ] **Profundidade** nas paredes; materiais variados (sem parede de um bloco só).
- [ ] **Proporções** (portas, janelas, pé-direito, escadas, degraus) e **escala humana**.
- [ ] **Nada flutuando**, nada sem apoio; sem buracos no terreno; sem blocos de erro (roxo/preto).
- [ ] **Portas** abrem, escadas sobem, dá para andar por dentro, sem cômodos fechados por engano.
- [ ] **Luz**: entrada e ambientes iluminados; nada escuro que gere mobs.
- [ ] **Coerência com o Subúrbio**: paleta, nostalgia, estranheza no nível anunciado (campo `estranheza`).
- [ ] **Diferente das irmãs** (não é a mesma peça com outra cor).
- [ ] A **ficha** descreve o que se vê.

## 5. Depois de aprovar
Use `/structure load` (ou o Catálogo) para colocar as aprovadas no mundo definitivo — ver `MANUAL_DE_UTILIZACAO.md`. Os arquivos continuam independentes e reutilizáveis: a galeria é só um ambiente de desenvolvimento.

## 6. O que a validação automática já cobre (e o que não cobre)
Cobre: arquivo íntegro, IDs/estados de bloco oficiais, orientação, placa, caixa/origem, peças soltas, portas, acesso às salas a partir da entrada, luz nas salas, duplicatas. **Não cobre**: beleza, proporção percebida, “jeito de Minecraft”, comportamento real no jogo — por isso a auditoria humana.
