# SONHE · Etapa 2 — auditoria e plano

Data: 02/12/2026. Escopo: SONHEMINE (Minecraft + bot + Discord) e SITESONHE.
Regra deste documento: só afirmo o que li no código, rodei em teste ou vi em render. **Nada aqui prova funcionamento dentro do Minecraft ou do Discord**; os testes externos que o dono já fez não foram repetidos.

## 1. Estado atual por componente

### Minecraft
| Parte | Estado |
| --- | --- |
| Subúrbio (gerador) | 23 de 300 estruturas (HOUSE 4, SHOP 1, INFRA 4, LIGHT 6, ARCH 4, SPEC 4). **5 das 11 categorias estão vazias:** INST, PLAZA, FURN, VEG, AUX. Pipeline sólido: validação objetiva (peça solta, luz, alcance a pé, texto da placa), guia de construtor, padrão de orientação (frente = norte), fichas com 16 campos, `build_addon.py` que recusa a versão final antes dos 300. |
| Add-ons de jogo (Bridge, Chat, Menu BP/RP: leilão, casa, conquistas, diário, estatísticas, inventário) | **Estavam só no repositório de origem (`Projetos/bot/ADDONS`), fora do SONHEMINE.** O SONHEMINE tinha o Subúrbio e o bot, mas não o código que roda no jogo. |
| Dependências de API | Add-ons de jogo usam `@minecraft/server 2.10.0-beta`, `server-ui 2.2.0-beta`, `server-net 1.0.0-beta`; o add-on do Subúrbio usa a Script API estável 2.0.0. Dois níveis de API no mesmo mundo. |
| Segredo da ponte | O `BRIDGE_SECRET` precisa ser colado dentro do `main.js` do pack no servidor (placeholder no repositório, bom). Risco operacional: o segredo fica em arquivo no host do Minecraft. |

### Madotsuki (bot)
| Parte | Estado |
| --- | --- |
| Cérebro | Anthropic primeiro + cadeia de provedores gratuitos (igual à Kiza, **código** compartilhado, **dados** não). |
| Memória | Só em RAM, **sem limite de chaves** (cresce para sempre) e zera a cada deploy. |
| Persona | Texto genérico de «garota da internet», com **idade explícita de 17 anos**, sem ligação forte com a atmosfera do SONHE e sem regra para mistério, nem para canal. |
| Ponte Minecraft↔Discord | Autenticada, mas com falhas de borda (ver §2). |
| Comandos | `/perfil /daily /casar /mines /status /vincular /inventario /admin /ah-* /setup`. Faltava `/ajuda` e uma forma de apagar a memória. |
| Dependências | `>=` sem teto. |

### Site
7 páginas estáticas, CSP restritiva, sem JS de terceiros, 32 testes, dados vindos do código. Visual correto (roxo-crepúsculo, serifa), mas **genérico**: o herói é só gradiente, não há nenhuma imagem do Subúrbio na primeira dobra, nem pistas ou fragmentos que façam o visitante sentir o SONHE.

### Discord
Estrutura montada e organizada só com acréscimos (backup fora do repositório). O `config.py` do bot **não conhece os canais novos** (apresentações, diário, papo, eventos, enquetes, servidores...), então o diagnóstico não os confere e a Madotsuki não distingue o canal dela dos outros. A mensagem de boas-vindas só aponta para os 5 canais antigos.

## 2. Problemas encontrados (com prioridade)

**P0 — segurança**
1. Ponte: `@everyone` digitado **no jogo** podia virar ping no Discord (envio por webhook sem `allowed_mentions`). *Corrigido.*
2. Ponte: texto do Discord ia cru para o chat do jogo (`§` permite formatar/forjar linha). *Corrigido.*
3. Madotsuki respondia sem `allowed_mentions` (resposta da IA ou prompt injection podia pingar cargo). *Corrigido.*
4. Segredo da ponte comparado com `!=` (tempo não constante). *Corrigido.*
5. `.gitignore` da raiz do SONHEMINE não cobria `.env` e `*.db`. *Corrigido.*
6. Persona com idade de menor explícita e sem regra contra flerte/romance. *Corrigido.*

**P1 — essenciais**
7. Memória só em RAM e sem teto. *Corrigido: memória curta persistente, com validade, teto e `/esquecer`.*
8. Sem limite por pessoa: qualquer um gasta a API (e farma amizade, +2 por mensagem). *Corrigido: uma resposta por vez e intervalo mínimo por pessoa.*
9. Código dos add-ons fora do SONHEMINE. *Corrigido: importados em `ADDONS/`, endurecidos e com script de build.*
10. Add-on da ponte: `rank`/`tag`/nome entravam direto num comando `scoreboard`. *Corrigido: validação.*
11. Marcador `[CARGO:...]` podia ser digitado dentro da fala. *Corrigido: removido do texto da pessoa.*
12. Dependências sem teto. *Corrigido.*
13. Diagnóstico não conhecia os canais novos. *Corrigido: confere por nome, sem ID chumbado.*

**P2 — experiência e expansão**
14. Persona sem identidade própria nem regra de mistério. *Reescrita (§3).*
15. Falta `/ajuda`. *Criado.*
16. Boas-vindas sem o caminho do SUBÚRBIO. *Ajustado.*
17. Site sem a atmosfera do SONHE. *Herói com imagem do Subúrbio em tom de fim de tarde, fragmentos e pistas (§3).*
18. Catálogo: 5 categorias vazias e **duas quase-repetições de silhueta** (HOUSE_001 ≈ SPEC_001; HOUSE_002 ≈ SPEC_002: mesma massa e telhado, fachada/estado diferentes). *Plano de 300 com «assinatura de silhueta» por vaga; primeiro lote nas categorias vazias.*
19. Asfalto das INFRA com manchas pretas muito contrastadas (parecem buracos). *Registrado; ajustar no lote de infraestrutura.*
20. LIGHT_006: os fios aparecem soltos no render (pedaços finos flutuando no topo). Pode ser só o renderizador; **precisa conferir no jogo**. *Registrado.*
21. Renders mostram céu azul de dia; a identidade pede luz de fim de tarde. *Padrão: renderizar também no pôr do sol nas revisões.*

**P3 — refinamentos**
22. Duas listas de «tags» (Chat e Bridge) duplicadas nos add-ons. *Registrado.*
23. `@minecraft/server-admin` (`secrets`) em vez de segredo no JS, se o host permitir. *Registrado; depende do host.*
24. Painel de eventos/anúncios semanal pelo bot. *Registrado.*

## 3. Identidade e narrativa (decisões)
- **Madotsuki:** quieta, atenta, humor seco, um pouco sonolenta; vez ou outra repara num detalhe estranho do bairro (luz acesa de dia, porta virada para a parede). **Nunca explica o SONHE, nunca confirma teoria, nunca inventa fato** (regra, coordenada, evento, pessoa). Se não sabe, diz que não sabe e aponta o canal certo. Sem flerte. Diz que é bot se perguntarem sério. Tom muda por canal (DM, sala de estar, canal dela, chat do jogo).
- **Narrativa da ANÚBIS:** não foi tocada. Nenhuma explicação definitiva foi escrita; os «fragmentos» do site e as pistas são **ambientais e ambíguas**, no mesmo registro da escala de estranheza que já existe no `PADRAO_ARQUITETONICO.md` (0 a 3).
- **Pistas ficam num registro curado** (`docs/PISTAS.md`), para o dono aprovar, cortar ou ampliar. Nada foi plantado no servidor sem passar por ali.

## 4. Plano do Subúrbio (300)
Distribuição oficial mantida: 45 / 25 / 15 / 20 / 35 / 20 / 35 / 25 / 35 / 15 / 30 (soma 300). O detalhamento vaga a vaga está em `SONHE_SUBURBIO/DOCUMENTACAO/PLANO_300.md`, com **uma ideia distinta por vaga** (nada de «mesma peça com cor trocada»), estranheza de 0 a 3 na proporção do padrão (≈65% / 20% / poucas / só SPEC), assinatura de silhueta e prioridade de lote.
Estratégia: lotes de 10 a 20, **sempre começando pelas categorias vazias**, com validação, folha de contato e foto de perto antes de entrar no catálogo; o lote só conta se for visto em render.

## 5. Integrações que valem a pena (e as que não)
- **Já resolvem problema real:** chat do jogo ↔ Discord, vínculo de conta (rank/tag), `/status` pelo heartbeat, painéis do `/setup`, dados do site gerados do código.
- **Adicionadas agora:** `/ajuda` lê os comandos reais; diagnóstico confere canais por nome; catálogo → site (já gerado do repositório) e verificação de coesão automática.
- **Não criei:** sincronização contínua de moedas, eventos automáticos sem dono, ranking público. Não resolvem problema que existe hoje.

## 6. Coesão (verificação contínua)
`ferramentas/coesao.py` roda sem rede e confere: comandos do bot × guia × site; contagens do catálogo × docs × site; IDs de canal/cargo do `config.py` × blueprint (por nome onde não há ID); packs do `ADDONS/` (UUIDs únicos, versões, placeholder de segredo); segredos no repositório. Roda com `python ferramentas/coesao.py`.

## 7. Riscos técnicos
- Add-ons dependem de módulos **beta**: uma atualização do Bedrock pode quebrar `server-net`/`server-ui`.
- Memória persistente guarda texto de conversa: por isso tem validade (7 dias), teto (12 mensagens) e `/esquecer`.
- Muitas estruturas pequenas aumentam o tempo de construção da galeria; limite de 64×256×64 por módulo continua valendo.
- Tudo que depende do Discord real ou do Minecraft real **continua sem prova daqui**.

## 8. Ordem de implementação e arquivos afetados
1. Segurança (P0): `bot/seguranca.py`, `bot/cogs/bridge.py`, `bot/cogs/chat.py`, `.gitignore`, `bot/persona.py`.
2. Memória e limites (P1): `bot/database.py`, `bot/cogs/chat.py`.
3. Add-ons no repositório: `ADDONS/**`, `ferramentas/build_packs.py`.
4. `/ajuda`, boas-vindas, diagnóstico por nome: `bot/cogs/ajuda.py`, `greet.py`, `setup.py`.
5. Verificação de coesão: `ferramentas/coesao.py`.
6. Subúrbio: plano de 300 e primeiro lote: `PLANO_300.md`, `ferramentas/sonhe/construtores/*`, catálogo e fichas.
7. Site: herói, fragmentos, estado, dados: `SITESONHE/**`.
8. Documentação e guia em PDF.

Repositórios afetados: SONHEMINE e SITESONHE. VULPUS, ANÚBIS, ISTAR e PCTC **não foram tocados**; o repositório de origem `Projetos/bot` também não (os add-ons foram **copiados**).

## 9. Registro de execução
(preenchido ao final de cada bloco, abaixo)
