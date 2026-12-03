# Limitações conhecidas

1. **Entrega parcial: 38 de 300 estruturas** (inclui o lote 1: HOUSE, SHOP, INFRA, LIGHT, ARCH, SPEC, FURN, VEG e AUX). INST e PLAZA seguem vazias; conferir sempre pelo disco. A distribuição oficial (45/25/15/20/35/20/35/25/35/15/30) continua sendo a meta; o `build_addon.py` **recusa** montar a versão final enquanto faltar alguma (só `--parcial` monta o que existe).
2. **Nada testado dentro do Minecraft** (ver `RELATORIO_DE_TESTES.md`). Os testes executados são estáticos e com API simulada.
3. **O servidor dedicado da Mojang foi baixado, mas a execução foi bloqueada** pelo sistema de permissões do ambiente. Com permissão, o plano é: subir o servidor com a Biblioteca, carregar as estruturas com `/structure load`, ler de volta blocos e placas por script e rodar a construção da galeria dentro do motor real.
4. **Camas simuladas** (lã), **alçapões só fechados**, **sem estandartes, cabeças ou baús com conteúdo** (entidades de bloco não provadas).
5. O **renderizador de conferência** usa texturas oficiais, mas é aproximação: não prova o jogo. Folhas, cobre e lã coloridos podem parecer mais cinza de longe.
6. **A galeria se constrói sozinha** na primeira entrada (alguns minutos). Se o jogo fechar no meio, ela continua de onde parou; lotes com problema aparecem no chat e podem ser reconstruídos pelo Guia.
7. **Revisão visual incompleta**: só uma amostra foi vista em render por mim (HOUSE_001, HOUSE_002 e folhas de contato). As outras passaram na validação automática e foram feitas por agentes de apoio, **sem revisão do responsável**; alguns agentes foram interrompidos no meio (fichas de INFRA_007 e INFRA_008 foram completadas depois).
8. Catálogo e galeria dependem da **Script API estável 2.0.0**; o catálogo coloca por `structure load`, que exige a área carregada.
9. Todas as fichas dizem **Estado: PENDENTE**: nada foi aprovado.
