# Manual de utilização das estruturas

## 1. Princípios
* Toda estrutura é carregada com **`0_degrees`** — a frente fica para o **NORTE**. Não gire, não espelhe (ver `PADRAO_DE_ORIENTACAO.md`).
* A estrutura substitui **tudo** dentro da sua caixa (inclusive o ar). A camada **y = 0** da estrutura é o terreno e substitui o bloco de superfície.
* O identificador no jogo é `sonhe:<id em minúsculas>`: `HOUSE_001` → `sonhe:house_001`.

## 2. Pelo Catálogo (sem cheats)
1. Segure a **bússola “Catálogo SONHE”** e toque. (Se perder: `/scriptevent sonhe:item` ou `/scriptevent sonhe:catalogo`.)
2. Escolha a **categoria** (ou **Procurar por ID ou nome**), depois a estrutura. O texto mostra tamanho e resumo.
3. **Colocar à minha frente**: o canto noroeste fica 3 blocos ao sul de você, centralizada; você fica diante da fachada. **Colocar aqui**: o canto noroeste fica nos seus pés.
4. **Desfazer a última colocação**: restaura o que havia antes (vale até reiniciar o jogo).
5. Menu principal › **Remover a placa ao colocar**: apaga a placa de identificação nas próximas colocações (útil na construção definitiva).

## 3. Por comando (com cheats)
```
/structure load sonhe:house_001 ~ ~-1 ~ 0_degrees          canto noroeste nos seus pés, assentando no chão onde pisa
/structure load sonhe:house_001 120 64 -300 0_degrees      em coordenadas exatas (y = bloco de SUPERFÍCIE)
/function sonhe/house_001                                  à sua frente, centralizada (mesmo efeito do Catálogo)
/function sonhe/ajuda                                      lembrete no chat
/give @s sonhe...  (não existe: as estruturas não aparecem no inventário criativo)
```
Observação: **os arquivos `.mcstructure` não aparecem no inventário criativo** — por isso existem o Catálogo e as funções.
`~ ~-1 ~` porque `~` é a altura dos seus pés e a estrutura deve assentar no bloco de baixo (o terreno).

## 4. Onde ficam as peças
`SONHE_SUBURBIO/ESTRUTURAS/<categoria>/<ID>.mcstructure` (+ `.md` ficha e `.json` metadados). Os arquivos são **independentes**: servem em qualquer mundo, servidor ou pacote.
Para um **servidor** (Bedrock Dedicated Server/hospedagem): coloque a pasta `SONHE_SUBURBIO_BP` do `.mcaddon` em `development_behavior_packs/` (ou como pack do mundo), registre em `world_behavior_packs.json` do mundo com o `pack_id`/`version` do manifest e reinicie. **Reinicie só com o servidor vazio** (reiniciar derruba os jogadores).

## 5. Dimensões e espaçamento
Consulte a ficha (`DIMENSÕES`). Para montar um bairro, deixe a placa/calçada de cada lote alinhadas na mesma linha norte e use as **peças modulares de rua** (INFRA) que casam nas bordas. Ruas: 16 ou 32 de largura/comprimento.

## 6. Convenções úteis
* Altura de referência: terreno em y = 0 local; construção a partir de y = 1.
* Casas: piso do térreo em y = 1, pé em y = 2; 4 de pé-direito por andar.
* Placas: sempre na borda norte; texto em 4 linhas (ID / nome / descrição).
* Estranheza: campo `estranheza` (0–3) na ficha e no catálogo — use as de nível 0 para o “normal” do bairro e as maiores com parcimônia.

## 7. Limites do jogo
Uma estrutura carrega no máximo 64×384×64 no `structure load`; a biblioteca limita-se a 48×40×48. Em áreas não carregadas o comando falha: chegue perto ou use `/tickingarea`.
