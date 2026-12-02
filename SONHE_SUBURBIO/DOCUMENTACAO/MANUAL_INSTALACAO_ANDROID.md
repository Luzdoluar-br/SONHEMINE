# Manual de instalação no Android

Você vai instalar **duas coisas**: o **add-on** (biblioteca das 300 estruturas + catálogo) e, se quiser auditar, o **mundo da galeria**.

Arquivos (pasta `ENTREGAS/` do repositório):
* `SONHE_SUBURBIO.mcaddon` — biblioteca de estruturas + catálogo (menu).
* `SONHE_SUBURBIO_GALERIA.mcworld` — mundo plano de demonstração que **se constrói sozinho** com as 300 estruturas.

## 1. Levar os arquivos para o celular
Envie os dois arquivos para o Android por cabo USB, Google Drive, Telegram/WhatsApp (“como documento”) ou e-mail. Guarde em **Downloads**.

## 2. Instalar o add-on
1. Abra o app **Arquivos** (ou Drive), toque em `SONHE_SUBURBIO.mcaddon` e escolha **abrir com Minecraft**.
2. O Minecraft abre e mostra “Importando…”, depois “Importação concluída”. Foram importados **dois pacotes de comportamento**: *SONHE Subúrbio · Biblioteca de Estruturas* e *SONHE Subúrbio · Catálogo*.
3. Se o toque não abrir o Minecraft: abra o Minecraft e use **Configurações › Armazenamento › Importar** (ou compartilhe o arquivo para o Minecraft pelo menu “Compartilhar”).

## 3. Usar o add-on em um mundo seu
1. Crie um mundo (ou edite um existente: lápis ao lado do mundo) e ative **Ativar trapaças** (cheats) se quiser usar comandos. O catálogo funciona mesmo sem cheats.
2. **Pacotes de comportamento** › *Meus pacotes* › ative **SONHE Subúrbio · Biblioteca de Estruturas** e **SONHE Subúrbio · Catálogo**. (O Catálogo depende da Biblioteca e a ativa junto.)
3. Entre no mundo. Em ~3 segundos você recebe a **bússola “Catálogo SONHE”**. Segure e toque: abre o menu.
4. Sem o Catálogo, as estruturas continuam acessíveis por comando: `/structure load sonhe:house_001 ~ ~-1 ~ 0_degrees` ou `/function sonhe/house_001`. Veja `MANUAL_DE_UTILIZACAO.md`.

## 4. Instalar e entrar na galeria
1. Toque em `SONHE_SUBURBIO_GALERIA.mcworld` › abrir com Minecraft. Ele aparece em **Jogar** como **SONHE Galeria de Auditoria** (já traz os pacotes dentro dele; se você importou antes o `.mcaddon`, a versão é a mesma e não há conflito).
2. Abra o mundo e **espere**: na primeira vez a galeria se constrói sozinha, lote por lote (aviso no chat e contador na barra de ação “Construindo a galeria n/300”). Leva alguns minutos; **não feche o jogo** durante a construção. Se fechar, ao reabrir ela **continua de onde parou**.
3. Terminado (“Galeria pronta!”), toque com o **relógio “Guia da Galeria”** para ir ao lote seguinte/anterior, a uma categoria ou a um ID.
4. Para ver as coordenadas na tela, o mundo já vem com “mostrar coordenadas” ligado.

## 5. Se algo não funcionar
| Sintoma | O que fazer |
|---|---|
| “Importação falhou” | Reenvie o arquivo (pode ter vindo corrompido); confirme que a extensão é `.mcaddon`/`.mcworld` e que o arquivo tem o tamanho esperado; atualize o Minecraft. |
| Pacote aparece, mas o menu/bússola não | Confira que *Catálogo* está ativo no mundo e que a versão do Minecraft é recente (o catálogo usa a Script API estável 2.0.0). As estruturas ainda funcionam por comando. |
| `/structure load` diz que a estrutura não existe | A Biblioteca não está ativa no mundo; ative-a em *Pacotes de comportamento*. |
| Estrutura aparece incompleta | A área não carregou; chegue perto, espere e repita. |
| Galeria não se constrói | Veja o chat (aviso com o motivo). Use o Guia › *Continuar a construção*, ou `/scriptevent sonhe_gal:construir`. Confirme que a *Biblioteca* está ativa no mundo. |
| Tela de erro de pacote “requer outro pacote” | Ative a Biblioteca antes do Catálogo/Guia. |

## 6. Versão do Minecraft
Alvo: Minecraft Bedrock **1.26.x** (a versão atual na data de entrega). Pacotes declaram `min_engine_version 1.21.100` e Script API estável 2.0.0. Veja `RELATORIO_DE_COMPATIBILIDADE.md` para o que foi e o que não foi verificado.
