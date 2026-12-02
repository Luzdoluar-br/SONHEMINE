# SONHE · Etapa 2 — auditoria e plano

Data: 02/12/2026. Escopo: SONHEMINE (Minecraft + bot + Discord) e SITESONHE.
Regra deste documento: só afirmo o que li no código, rodei em teste ou vi em render. **Nada aqui prova funcionamento dentro do Minecraft ou do Discord**; os testes externos que o dono já fez não foram repetidos.

## 1. Estado atual por componente

### Minecraft
| Parte | Estado |
| --- | --- |
| Subúrbio (gerador) | **Na auditoria:** 23 de 300 (HOUSE 4, SHOP 1, INFRA 4, LIGHT 6, ARCH 4, SPEC 4) e **5 das 11 categorias vazias:** INST, PLAZA, FURN, VEG, AUX. **Depois do lote 1:** 38 de 300 (FURN, VEG e AUX deixaram de estar vazias; INST e PLAZA seguem vazias). Pipeline sólido: validação objetiva (peça solta, luz, alcance a pé, texto da placa), guia de construtor, padrão de orientação (frente = norte), fichas com 16 campos, `build_addon.py` que recusa a versão final antes dos 300. |
| Add-ons de jogo (Bridge, Chat, Menu BP/RP: leilão, casa, conquistas, diário, estatísticas, inventário) | **Estavam só no repositório de origem (`Projetos/bot/ADDONS`), fora do SONHEMINE** (hoje copiados para `ADDONS/`, o original intacto). |
| Dependências de API | Add-ons de jogo usam `@minecraft/server 2.10.0-beta`, `server-ui 2.2.0-beta`, `server-net 1.0.0-beta`; o add-on do Subúrbio usa a Script API estável 2.0.0. Dois níveis de API no mesmo mundo. |
| Segredo da ponte | O `BRIDGE_SECRET` precisa ser colado dentro do `main.js` do pack no servidor (placeholder no repositório, bom). Risco operacional: o segredo fica em arquivo no host do Minecraft. |

### Madotsuki (bot)
| Parte | Estado |
| --- | --- |
| Cérebro | Anthropic primeiro + cadeia de provedores gratuitos (igual à Kiza, **código** compartilhado, **dados** não). |
| Memória | **Na auditoria:** só em RAM, sem limite de chaves, zerava a cada deploy. **Hoje:** tabela `memoria_conversa` (7 dias), teto de 300 conversas em RAM, `/esquecer`. |
| Persona | **Na auditoria:** texto genérico de «garota da internet», com **idade explícita de 17 anos**, sem regra para mistério nem para canal. **Hoje:** reescrita (§3), com contexto por canal. |
| Ponte Minecraft↔Discord | Autenticada, mas com falhas de borda (ver §2). |
| Comandos | `/perfil /daily /casar /mines /status /vincular /inventario /admin /ah-* /setup`. Faltava `/ajuda` e uma forma de apagar a memória. |
| Dependências | `>=` sem teto. |

### Site
7 páginas estáticas, CSP restritiva, sem JS de terceiros, dados vindos do código. **Na auditoria:** visual correto (roxo-crepúsculo, serifa), mas **genérico** (herói só gradiente, nenhuma imagem do Subúrbio na primeira dobra). **Hoje:** herói com render do Subúrbio em duotone de fim de tarde, seção de placas reais, números dinâmicos, 34 testes.

### Discord
Estrutura montada e organizada só com acréscimos (backup fora do repositório). **Na auditoria:** o `config.py` do bot não conhecia os canais novos, então o diagnóstico não os conferia e a Madotsuki não distinguia o canal dela; a boas-vindas só apontava os 5 canais antigos. **Hoje:** diagnóstico e `/ajuda` localizam canais por **nome** (sem ID chumbado) e a boas-vindas aponta apresentações, diário e papo. **Nada foi alterado direto no Discord** (sem token neste computador): falta rodar `/setup`.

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
17. Site sem a atmosfera do SONHE. *Corrigido: herói com render do Subúrbio em duotone de fim de tarde com grão e seção «Placas do Subúrbio» (só o texto que já está nas placas das estruturas).*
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
- **Narrativa da ANÚBIS:** não foi tocada. Nenhuma explicação definitiva foi escrita; as «Placas do Subúrbio» do site são **só o texto que já existe nas placas das estruturas**, e as pistas novas ficam no registro para aprovação, **ambientais e ambíguas**, no mesmo registro da escala de estranheza que já existe no `PADRAO_ARQUITETONICO.md` (0 a 3).
- **Pistas ficam num registro curado** (`docs/PISTAS.md`, 10 propostas, todas **PROPOSTA**), para o dono aprovar, cortar ou ampliar. **Nada foi plantado** no mundo, no site ou no bot a partir dele.

## 4. Plano do Subúrbio (300)
Distribuição oficial mantida: 45 / 25 / 15 / 20 / 35 / 20 / 35 / 25 / 35 / 15 / 30 (soma 300). O detalhamento vaga a vaga está em `SONHE_SUBURBIO/DOCUMENTACAO/PLANO_300.md`, com **uma ideia distinta por vaga** (nada de «mesma peça com cor trocada»), estranheza de 0 a 3 na proporção do padrão (≈65% / 20% / poucas / só SPEC), assinatura de silhueta e prioridade de lote.
Estratégia: lotes de 10 a 20, **sempre começando pelas categorias vazias**, com validação, folha de contato e foto de perto antes de entrar no catálogo; o lote só conta se for visto em render.

## 5. Integrações que valem a pena (e as que não)
- **Já resolvem problema real:** chat do jogo ↔ Discord, vínculo de conta (rank/tag), `/status` pelo heartbeat, painéis do `/setup`, dados do site gerados do código.
- **Adicionadas agora:** `/ajuda` lê os comandos reais; diagnóstico confere canais por nome; catálogo → site (já gerado do repositório) e verificação de coesão automática.
- **Não criei:** sincronização contínua de moedas, eventos automáticos sem dono, ranking público. Não resolvem problema que existe hoje.

## 6. Coesão (verificação contínua)
`ferramentas/coesao.py` roda sem rede e confere: plano dos 300 × registro (contagem, sequência, estranheza, lotes); estruturas em disco × catálogo × site; comandos do bot × site × guia × README; variáveis de ambiente lidas × documentadas; packs do `ADDONS/`; varredura de segredos (arquivos versionados e `.mcpack`). Roda com `python -X utf8 -I ferramentas/coesao.py`.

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

### Contradições achadas pela coesão e corrigidas
| Onde | Contradição | Correção |
| --- | --- | --- |
| Site `/madotsuki/` | dizia que o histórico «fica só na memória e some ao reiniciar», mas o bot guarda 7 dias em banco | texto novo («Memória e privacidade», `/esquecer`) |
| Site `/madotsuki/` | «histórico próprio» da Madotsuki, contra a regra de não inventar fatos | trocado por «gostos próprios» e «não inventa fatos» |
| Site `/suburbio/` | «Faltam 277…» e categorias vazias escritas à mão | vêm do dado (`faltam`, `categorias_vazias`) |
| Site `/estado/` | «não há painel para os cargos de aviso» | o painel existe (`/setup`); falta publicar |
| Site (comandos) | `/ajuda` e `/esquecer` não apareciam | descrições adicionadas |
| Guia em PDF | «addons não foram copiados», «23 de 300», «SITESONHE não construído», memória «só em RAM» | gerador reescrito, número lido do disco, PDF refeito (26 páginas) |
| `bot/README.md` | tabela de variáveis quebrada; sem memória, `/esquecer`, `/ajuda`, segurança | reescrito |
| `bot/.env.example` | faltavam `DISCORD_TOKEN`, `ANTHROPIC_API_KEY`, `VERCEL_AI_GATEWAY_KEY`, `PORT` | documentadas (comentadas, sem valores) |
| Plano × código | `HOUSE_025`, `LIGHT_004` e `SPEC_004` com estranheza diferente da planejada | plano alinhado ao que já existia |
| Teste do site | afirmava «23 de 300» fixo | passa a ler o dado |

### Bloco 1 (commit `c6215b5`): segurança, identidade, memória
Feito: P0 1–6, P1 7–13, P2 14–16. **Verificado:** 65 testes do bot passam; `testes_addons.py` «tudo certo» (`node --check` nos scripts e defesas rodando em node); o segredo não entra em `ENTREGAS/`.

### Bloco 2 (commit `ece0eee`): plano dos 300, pistas, coesão, lote 1
Feito: `PLANO_300.md` (300 linhas, 1 ideia por vaga, estranheza ≈70/21/6/3%), `docs/PISTAS.md` (10 propostas, todas aguardando o dono), `ferramentas/coesao.py`, lote 1.
**Lote 1 (15 peças):** FURN_001–006, AUX_001–004, VEG_001–005. **Verificado:** `gerar.py` sem erro nas 15 (peça solta, apoio, estados de bloco, placa); folhas de contato vistas e peças refeitas (balanço, casinha, caixa de correio, bebedouro, lixeira). Vista de pôr do sol do Creator Tools só em FURN_003 (ficou escura: serve para checar luz, não cor). `testes.py`: 153 de 165; as 12 reprovações são só «contagem = 300», esperadas até completar.
**Não verificado:** nada foi carregado no Minecraft. A cor das folhas (o ipê amarelo parece oliva no render) precisa de olho no jogo.

### Bloco 3: site, guia e documentação
Site (commit `6227e82`): herói com render de SPEC_001 em duotone (só carrega na página inicial), seção de placas, dados dinâmicos, galeria com 10 imagens. **Verificado:** 34 testes do site. Guia em PDF refeito e copiado para `Projetos/_guias-pdf/`. `coesao.py` fecha com **0 erro e 0 aviso**.

### Discord (só proposta; nada alterado ao vivo)
- Estrutura, cargos e permissões: não reorganizei nem apaguei nada. O bot passa a **conferir** (diagnóstico do `/setup`) em vez de presumir.
- Proposta: depois do `/setup` → Publicar tudo, conferir no Discord se a boas-vindas, o painel de Registro e o painel de avisos aparecem nos canais certos.
- Proposta: um canal curto de «placas» (só o texto das placas do Subúrbio, uma por semana) como pista ambiental, **se** o dono aprovar `docs/PISTAS.md`.

### O que **não** foi feito (e por quê)
| Item | Motivo |
| --- | --- |
| 262 estruturas restantes | planejadas por lote em `PLANO_300.md`; cada lote precisa de revisão visual |
| Asfalto das INFRA e fios de LIGHT_006 | previsto no lote de infraestrutura; não alterei peça já aprovada sem render novo |
| Separar HOUSE_001/SPEC_001 e HOUSE_002/SPEC_002 | decisão de design do dono (qual das duas muda); anotado no plano |
| Mudar o Discord ao vivo | sem token neste computador |
| Testar no Minecraft ou no Discord | impossível daqui |
| `@minecraft/server-admin` (`secrets`) | depende do host do jogo |
| MINEISTAR | push continua 403 (não contornado) |

### Do lado do dono
1. Railway (SONHEMINE): `BOT_TOKEN`, chaves de IA, `BRIDGE_SECRET`, `DATA_DIR=/data` com Volume; Root Directory `bot`.
2. Railway (SITESONHE): `PORT=8080` e domínio; depois o convite em `src/config.json` (`convite_discord`) e `site_url`.
3. No Discord: `/setup` → Publicar tudo.
4. Packs do jogo: `BRIDGE_URL` e `BRIDGE_SECRET` no ambiente e `python -I ferramentas/build_packs.py --personalizar`.
5. Aprovar ou cortar as pistas de `docs/PISTAS.md`.
6. Trocar os tokens que já passaram por conversa.
