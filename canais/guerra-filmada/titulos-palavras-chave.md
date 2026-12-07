# Palavras-chave que mais geraram outliers + títulos montados com elas (07/12/2026)

Como medi (duas bases, para uma conferir a outra):
1. **Dentro de cada canal** (414 vídeos longos de 13 canais do nicho, incluindo o The War They Filmed): cada vídeo comparado com a mediana do próprio canal. Outlier = 3× a mediana. Taxa normal de outlier: 28%.
2. **Views ÷ inscritos** (169 vídeos de guerra de 15 min+ achados nas buscas de 2026, em canais com menos de 500 mil inscritos).
Só entram palavras que aparecem em 4+ vídeos de 2+ canais (para não ser sorte de um vídeo só). Dados: `referencia/concorrentes/pool_titulos.json` e `busca_guerra_ratio.json`.


## 0. De onde vieram as palavras (e a revisão)

**Base 1 (414 vídeos de 13 canais):** Pure WW2 (100), Der Panzer (100), Mamayev Kurgan (94), See Yesterday (22), Night Hangar (16), Stations of War (16), InsideWorldWarTwo (13), WW2 Lost Chronicles (13), Burn History (13), The War They Filmed (9), Outtakes of War (8), Record Group 111 (7), Unseen War (3).
**Base 2 (169 vídeos de 97 canais)** achados nas buscas de 2026; os que mais aparecem: InsideWorldWarTwo, The War They Filmed, Night Hangar, The World History Channel, WeDocus, History on Fleek, HistoryAtWar.

**Revisão (07/12):** 294 dos 414 vídeos da base 1 são de 3 canais maiores e mais antigos (Pure WW2, Der Panzer, Mamayev Kurgan), que falam mais de Alemanha nazista. Refazendo **só com os 10 canais do nosso formato** (120 vídeos):
| Palavra | Segura? | Outlier / multiplicador |
|---|---|---|
| Story of | ✅ | 100% / 7,8× (só 4 vídeos) |
| What It Was Like | ✅ | 50% / 3,9× |
| Actually | ✅ | 67% / 4,4× |
| Rare | ✅ | 50% / 2,9× |
| Warning | ⚠️ só 1 canal (Burn History, de execuções) — não usar |
| Most Terrifying / Deadliest / The Most | ❌ | 7% / 0,9× (o sinal veio dos canais grandes e das buscas) |
| Hours, Inside, Color, Real, ano | ➖ | normais (~1×) dentro dos canais do formato; funcionam como "padrão" do nicho, não como diferencial |
| The Film/Footage They… | ✅ pelos números absolutos | dentro do próprio The War They Filmed todo vídeo é hit (1,5 mi, 753 mil), então o multiplicador interno não mostra; é o modelo com mais views absolutas do nicho |

**Conclusão revisada:** a base do título continua `[Batalha] [Ano]: [promessa] | Real Color Footage` (é o que deu os milhões). As palavras que **somam** de verdade no nosso formato são **The Film They…, Story of, What It Was Like, Actually e Rare**. "Most Terrifying" e "Deadliest" ficam como segunda opção.

## 1. Palavras campeãs (base completa, antes da revisão)

| Palavra / expressão | % de outliers (base 1) | Multiplicador | Sinal na base 2 | Exemplo |
|---|---|---|---|---|
| **The Film/Footage They [Shot/Lost]** | — | referência: 3 de 3 vídeos acima de 750 mil | — | Pearl Harbor: The Film They Shot That Morning (1,5 mi) |
| **Story of** | 100% | 7,8× | 100% outlier, 66× inscritos | The Real Story of the Bloody Hundredth |
| **Hours of / [N] Hours** | 60% | 8,9× | 45% | 76 Hours That Shocked America (1,36 mi) |
| **Inside the** | 67% | 6,4× | — | Inside the Su-34… / Inside the Battle… |
| **What It Was Like** | 57% | 5,8× | — | What It Was Like to Fight Inside a TBF Avenger (78 mil, canal de 222) |
| **What Happened** | 56% | 5,1× | — | What Happened to the Abandoned German Tanks (659 mil) |
| **Never** | 50% | 6,1× | — | They Never Told What They Saw |
| **Most Terrifying / Terrifying** | 50-60% | 4,4× | **100%, 13× inscritos** | The TERRIFYING First 30 Days… (1,1 mi) |
| **The Most / Deadliest** | 50% | 2,2× | 71-86%, 24× inscritos | The Deadliest Booby Traps of the Vietnam War (1,5 mi) |
| **First** | — | — | 83%, 31× inscritos | The First 24 Hours of D-Day (686 mil) |
| **Civilians** | 75% | 4,9× | — | — |
| **Collapse / Fall** | 44-50% | 2,0-7,3× | — | The Forbidden Footage of the End of Nazi Germany (946 mil) |
| **Color / In Color / Real Color / Color Footage** | 50% | 2,2× | **82% outlier** | Iwo Jima in Color: Rare Footage… (206 mil) |
| **Rare** | 50% | 2,9× | 50% | Rare Color Footage… |
| **Real / The Real** | — | — | 60%, 17× inscritos | D-Day: The Real Footage They Almost Lost (753 mil) |
| **Ano no título (in 1944 / 1945)** | 50% | 3,0× | — | Tarawa 1943, Midway 1942… |

**Temas (nome no título) que mais deram outlier:** Iwo Jima (23× inscritos), Japan (39×), D-Day (19×), Okinawa (14×), Pacific, Hitler/Nazi Germany (6×), Vietnam War (20×).

## 2. Palavras que NÃO funcionaram (evitar)

| Palavra | % outlier | Multiplicador |
|---|---|---|
| American (como adjetivo) | 0% | 0,15× |
| Battlefield | 0% | 0,19× |
| Nagasaki | 0% | 0,22× |
| Hidden | 0% | 0,48× |
| Survived | 0% | 0,49× |
| Before / The Day / Died | 0% | 0,6-0,7× |
| U-boat | 0% | 0,74× |
Leitura: palavras genéricas ou "fracas" não dão clique. O que funciona é **intensidade** (most terrifying, deadliest), **acesso** (inside, what it was like, story of), **prova** (real, film, footage, color) e **tempo** (hours, days, ano).

## 3. A fórmula

```
[LUGAR/EVENTO] [ANO]: [palavra de intensidade ou acesso] + [palavra de prova] | [Real Color Footage / WW2 Documentary]
```

## 4. Títulos montados com as palavras campeãs

Temas que a referência ainda não fez (ou com ângulo novo). O fato de cada título será conferido na pesquisa do roteiro; se não se confirmar, o título muda.

| # | Título | Caract. | Palavras usadas |
|---|---|---|---|
| 1 | Kamikaze 1945: The Most Terrifying Footage the Navy Ever Shot | Real Color Footage | 82 | The Most Terrifying + Footage + Real Color + ano |
| 2 | What It Was Like to Face the Kamikazes: The Film They Shot From the Decks | WW2 Documentary | 91 | What It Was Like + The Film They Shot |
| 3 | Hiroshima 1946: The Color Film They Kept Hidden for Decades | WW2 Documentary | 77 | The Film They + Color + ano |
| 4 | The Story of the Hiroshima Color Film the U.S. Never Wanted You to See | 70 | Story of + Color Film + Never + Wanted |
| 5 | The Doolittle Raid 1942: The Film They Shot the Morning America Struck Back | WW2 Documentary | 93 | The Film They Shot + Morning + America |
| 6 | Iwo Jima 1945: The Real Color Footage They Almost Never Released | 64 | Iwo Jima + Real Color Footage + They + Never |
| 7 | Okinawa 1945: The Deadliest Days of the Pacific War in Real Color | 65 | Deadliest + Days + Okinawa + Real Color |
| 8 | Inside the Battle of Okinawa: 82 Days of the Most Terrifying Fighting in WW2 | Real Color Footage | 97 | Inside the + Battle of + Days + Most Terrifying |
| 9 | Guadalcanal 1942: The First Time America Went on the Attack | Real WW2 Footage | 78 | First + America + Real Footage |
| 10 | What Happened at Tokyo Bay: The Surrender They Filmed in Color | WW2 Documentary | 80 | What Happened + They Filmed + Color |
| 11 | The Philippine Sea 1944: 2 Days That Destroyed Japan's Navy Air Power | Real Color Footage | 90 | Days + Japan + Real Color |
| 12 | Leyte 1944: The Battle MacArthur Promised, on the Film They Shot That Day | WW2 Documentary | 91 | Battle + The Film They Shot |
| 13 | B-17 Over Germany: What 10 Hours Inside a Flying Fortress Actually Took | Real Color Footage | 92 | Hours + What… Actually + Inside + Real Color |
| 14 | Hours of Hell Over Germany: The Real B-17 Footage They Shot in 1943 | WW2 Documentary | 85 | Hours of + Real Footage + They Shot + ano |
| 15 | The Most Terrifying First Hours of D-Day, on the Film the Coast Guard Shot | WW2 Documentary | 92 | Most Terrifying + First + Hours + D-Day + Film |
| 16 | Berlin 1945: The Collapse of Nazi Germany in Real Color Footage | 63 | Berlin + Collapse + Nazi Germany + Real Color |
| 17 | What Civilians Saw When the War Came to Okinawa | Rare Color Footage, 1945 | 74 | What… Saw + Civilians + Rare Color + ano |
| 18 | The Battle of Peleliu: The Story of the Footage Left Out of the Official Film | 77 | Battle of + Story of + Footage + Left Out |
| 19 | Band of Brothers: The Real Footage of Bastogne They Shot in 1944 | 64 | Série famosa + Real Footage + They Shot |
| 20 | The Pacific: The Real Color Footage of Peleliu and Okinawa | WW2 Documentary | 76 | Série famosa + Real Color Footage |

**Meus 5 favoritos para começar:** 1 (Kamikaze), 3 (Hiroshima), 5 (Doolittle), 13 (B-17) e 10 (Tokyo Bay): temas grandes, com filme colorido de domínio público e que a referência ainda não fez.
