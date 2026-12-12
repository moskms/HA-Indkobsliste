# Changelog

## 1.0.2
- Tilføjet hamburgermenu med separate visninger for "Indkøbsliste" og "Butikker"
- Butikker vises nu som kort med navn, koordinater og radius, i stedet for én komma-separeret linje

## 1.0.1
- Automatisk stort forbogstav på varenavne (fx "tomater" → "Tomater")
- Klik på en vare i listen afkrydser/fjerner den (markerer som lagt i kurven)

## 1.0.0
- Første udgave: indkøbsliste med stemmeinput, manuel og automatisk (GPS/Overpass/Nominatim) butiksoprettelse, samt webhook-endpoint til Home Assistant-automationer

## 1.0.3
   - GPS-kalibrering: gå rundt i en butik for at få mere præcise koordinater og radius

## 1.0.4
   - Tilføjet "Fjern butik"-knap med bekræftelse

## 1.0.5
   - Nyt endpoint /webhook/nearest-store: finder nærmeste butik via afstandsberegning i stedet for overlappende zoner   

## 1.0.6
   - Nyt endpoint /webhook/check-proximity: løbende positionstjek uden faste zoner, med indbygget "husk sidste advarsel" så du ikke spammes med gentagne beskeder

## 1.0.7
   - Nye eller opdaterende filer får nu Timestamp

## 1.0.72
   - Live afstandsvisning til hver butik under "Butikker"

## 1.0.73
   - Rettet fejl: /stores/nearby var utilsigtet holdt op med at virke
   - Ny "Diagnostik"-fane: viser seneste positionstjek fra Home Assistant direkte i appen

## 1.0.74
   - Placering vises nu på forsiden hvor langt fra Hjem

## 1.0.75
   - Ny: viser HA's egen device_tracker-position i header, til direkte sammenligning med telefonens live GPS

## 1.0.77
   - Rettet: diagnostik-endpoint svarer nu altid 200, så Cloudflare ikke overskriver vores fejlbeskeder med sin egen fejlside

## 2.0.00
   - Ny versions numre

## 2.0.1
   - Ny "Backup"-fane: download/gendan alle butikker og varer som JSON-fil

## 2.0.2
   - Opsætning af besked når der er noget på listen

## 2.0.3
   - Versions nummer vises nu   

## 2.0.4
   - Automatiske forslag inkluderer nu adresse, og gemmer navn med gadenavn (undgår forveksling af kæder)
   - Butikstype gemmes nu i databasen
   - Ny funktion: tryk på en butiks navn for at omdøbe den

## 2.0.5
   - Rettet kritisk fejl: manglende 'shop_type'-kolonne på eksisterende database
   - Ny automatisk database-migration: fremtidige nye felter tilføjes nu automatisk uden datatab

## 2.0.6
   - Ret forkert versionsnummer i menu, tilføj version til alle filhoveder
   
## 2.0.7
   - Oprettelse af logfil til diag

## 2.0.8
   - Logfil kan ses fra menuen

## 2.0.9
   - Knap til mistede/maglende besker i Menuen

## 2.0.10
   - Flyttede Til ny butik til toppen af listen

   
## 2.0.11
   - Ny "Nulstil sidst notificeret"-knap i Diagnostik, til at rette op på fastlåst tilstand efter fejlede beskeder

## 2.0.12
   - Opdatering af hele systemet pga. forkert version nummer

## 2.0.13
   - Oprettelse af emulerings knap for notifikationer

## 2.0.14
   - - - - - - 

## 2.0.15
   - Manglende emulings knap

## 2.0.16
   - tilføjer en knap, der henter telefonens/browserens egen GPS-position og sender den direkte til check-proximity-endpointet
   
## 2.0.17
   - Findes ikke

## 2.0.18
   - Oprettelse af log fil når Tjek nu knappen bruges
   
## 2.0.19
   - Ny "Over dato"-funktion: indtal vare + dato, automatisk dansk datofortolkning, overskredne varer lægges automatisk tilbage på indkøbslisten

## 2.0.20
   - "Over dato"-flowet bruger nu rigtige popups i stedet for tekstfeedback: "Sig varens navn" -> "Indtal dato" -> godkend/prøv igen
   - "Prøv igen" genstarter hele optagelsen (navn + dato) uden at skulle skrive noget manuelt
   - Dansk datofortolkning forstår nu også grundtal ("tolv") og ikke kun ordenstal ("tolvte") - gælder alle tal fra 1-31

## 2.0.21
   - Rettet fejl: "Prøv igen" i Over dato-flowet kunne hænge fast for evigt, hvis telefonens talegenkendelse fejlede stille ved for hurtig genstart. Tilføjet pause, timeout og onend-håndtering, så flowet altid afsluttes med enten resultat eller en tydelig fejl-popup
   - Rettet fejl: datoer hvor talegenkendelsen slår måned+år sammen uden mellemrum (fx "30 826" i stedet for "30 8 26") bliver nu fortolket korrekt

## 2.0.22
   - Ny "⚙️ Indstillinger"-fane
   - Stemmerettelser: ord talegenkendelsen konsekvent hører forkert (fx "roastbeef" -> "roskilde") kan nu tilføjes som en rettelse, der anvendes automatisk på både indkøbslisten og Over dato
   - Ny daglig udløbsnotifikation: nyt endpoint /webhook/check-expiring-soon (til en ny HA-automation) advarer når varer på Over dato-listen udløber inden for et konfigurerbart antal dage, på et konfigurerbart klokkeslæt - styres fra Indstillinger-fanen

## 2.0.23
   - Ny "🧾 Indscan bon"-fane: tag et billede af en kassebon, Claude (vision) genkender butik/dato/varer/priser og returnerer det som struktureret tekst - selve billedet gemmes ALDRIG, hverken permanent eller midlertidigt
   - Gennemsyns-skærm før noget gemmes: ret butik/dato/varelinjer/total manuelt, uanset om de kom fra en scanning eller blev tastet fuldt manuelt (samme "godkend før gem"-princip som Over dato-flowet)
   - Ved fejl (ingen forbindelse, ugyldig API-nøgle, Claude nede) beholdes billedet i telefonens hukommelse, så "Prøv igen" ikke kræver et nyt foto - eller vælg "Indtast manuelt i stedet"
   - Nyt: arkiv over tidligere bonner (GET /receipts), og prishistorik-opslag pr. vare på tværs af alle bonner (GET /receipts/price-history/lookup)
   - Ny add-on-option ANTHROPIC_API_KEY (Konfiguration-fanen i HA) - kræves for at scanningen virker, sættes aldrig i kode/git
   - Billedet skaleres og komprimeres i browseren (maks 1600px, JPEG) før upload, for hurtigere upload og billigere Claude-kald

## 2.0.24
   - "Scan bon" åbner nu en in-app kameravisning (i stedet for telefonens egen kamera-app) med en lys/torch-knap - nyttigt til ældre, falmede termopapir-bonner, hvor Claude ellers kan fejlaflæse små, udviskede cifre (bekræftet: dato blev læst forkert på en ældre bon, men helt korrekt på en frisk-printet bon)
   - Falder automatisk tilbage til telefonens egen kamera-app, hvis in-app kameraet/lyset ikke understøttes (fx iOS Safari)

## 2.0.25
   - Rullet 2.0.24 tilbage igen: den in-app kameravisning gav markant dårligere, uskarpe billeder (ingen autofokus/billedstabilisering) sammenlignet med telefonens egen kamera-app, og scanninger blev derfor upålidelige (for mange/forkerte varelinjer)
   - "Scan bon" åbner igen telefonens egen kamera-app direkte - den har i forvejen sin egen lys/blitz-knap indbygget, ingen kode nødvendig for det

## 2.0.26
   - Ny knap "🛒 Fjern + køb igen" på hvert Over dato-kort, ved siden af "Fjern" - tilføjer varen til selve indkøbslisten OG fjerner den fra Over dato i samme handling, til når man har brugt det sidste af noget og skal have mere

## 2.0.27
   - Backup/gendan omfatter nu også Indscan bon: bonner og deres varelinjer (navn, pris, mængde, dato, total) tages med i /backup, og gendannes korrekt via /restore - testet med fuld roundtrip (opret bon -> backup -> gendan i tom database -> bekræft data matcher)
   - Backup- og gendan-knapperne i appen viser nu også antal bonner (og varelinjer ved gendannelse)

## 2.0.28
   - Rettet fejl: "Gendan fra fil"-knappen kunne ikke se/vælge den downloadede backup-fil på mobilen. Årsag: accept="application/json" filtrerer for strengt - mange mobile browsere gemmer den downloadede JSON-fil uden præcis den MIME-type, så filvælgeren skjulte den. Udvidet til også at matche på filendelse (.json)

## 2.0.29
   - Rettet fejl: /restore var ikke idempotent - gendannede man samme backup-fil flere gange, blev butikker/varer/bonner duplikeret for hver gendannelse. /restore springer nu automatisk dubletter over (butik: samme osm_id eller navn, vare: samme navn+afkrydsningsstatus, bon: samme butik+dato+total), testet ved at gendanne samme backup 3 gange i træk uden at data blev duplikeret
   - Gendan-feedback i appen viser nu også hvor mange dubletter der blev sprunget over

## 2.0.30
   - Rettet fejl: "Registrerede varer" (Over dato) blev først rød dagen EFTER udløbsdatoen, ikke på selve dagen - rettet til at blive rød på selve udløbsdatoen
   - Ny gul status: varer der er mere end én dag over udløbsdatoen vises nu med gul i stedet for rød
   - Ny bon-oversættelsesordbog til Indscan bon: i bon-arkivet kan hver varelinje nu få tilføjet en manuel oversættelse af den rå, ofte forkortede bon-tekst (fx "3st ROASTBEEF" -> "3 stjernet Roastbeef") - gemmes både på selve varelinjen og i en global ordbog, så fremtidige scanninger af samme rå tekst automatisk foreslår oversættelsen i gennemsynsskærmen
   - Oversættelsesfeltet er bevidst kun synligt på enheder med mus/trackpad (PC), ikke på mobil/touch, da det er beregnet til at blive udfyldt i ro og mag ved et rigtigt tastatur
   - Prishistorik-opslag matcher nu også på oversat navn, ikke kun den rå bon-tekst
   - Backup/gendan omfatter nu også bon-oversættelsesordbogen, inkl. dublet-beskyttelse ved gentagne gendannelser

## 2.0.31
   - Rettet fejl: klik i det nye oversættelsesfelt i bon-arkivet lukkede med det samme selve bonnen igen, fordi klikket boblede op til kortets egen åbn/luk-knap. Alle klik inde i den åbne bon-detalje (oversættelsesfelt, "Slet bon") lukker nu ikke længere boksen

## 2.0.32
   - Ny: "Opdater"-knappen i bon-arkivet (Tidligere bonner) synkroniserer nu automatisk ALLE varelinjer, også på ældre bonner, med den nyeste bon-oversættelsesordbog - retter man oversættelsen for "3st ROASTBEEF" på én bon, slår den nu også igennem på alle andre bonner (uanset butik/dato) med samme rå tekst, uden at man skal rette dem én for én
   - Nyt endpoint POST /receipts/apply-known-translations til dette

## 2.0.33
   - Ny "Rabat i alt" over "Slet bon" i bon-arkivet - viser den samlede rabat på bonnen (forskellen mellem summen af varelinjerne og bonnens total), også på allerede indscannede bonner. Bekræftet mod en rigtig Føtex-bon: 298,40 kr i varelinjer minus 34,85 kr i rabat = 263,55 kr total, nøjagtigt som bonnen selv viser
   - Rettet grundlæggende fejl i Indscan bon: bonner med rabat pr. vare (fx "RABAT 6,95-" lige under en vare, meget almindeligt hos Føtex m.fl.) blev tidligere gemt med LISTEPRISEN i stedet for hvad der faktisk blev betalt, fordi Claude blev bedt om at se bort fra rabatlinjer i stedet for at bruge dem. Claude bruger nu rabatlinjen til at regne varens linjepris ned til det faktisk betalte beløb, og gemmer selve rabatbeløbet i et nyt felt (discount) - vises som en lille rød note under varen i bon-arkivet
   - Backup/gendan udvidet til også at omfatte discount-feltet pr. varelinje

## 2.0.34
   - Bon-arkivets varelinjer viser nu rabat på samme måde som selve papirbonnen: listepris ud for varens navn, en "{antal} x {stk-pris}"-linje hvis der er købt mere end 1, og en separat RABAT-linje med sit eget beløb - i stedet for kun at vise nettoprisen som ét tal
   - "Rabat i alt" er omdøbt til "Rabat total", og der vises nu også en "Total"-linje (bonnens faktiske total) lige under - samme bund-opstilling som selve bonnen
   - Rettet regnefejl i "Rabat total": beregningen brugte tidligere kun nettoprisen, hvilket ville vise 0 kr i rabat for korrekt indscannede bonner (fordi rabatten allerede var trukket fra prisen) - regner nu ud fra listeprisen (nettopris + rabat) i stedet

## 2.0.35
   - Redesignet gennemsynsskærmen (Indscan bon, både efter en scanning og ved manuel indtastning): varenavn til venstre og pris til højre, i stedet for tre smalle bokse i en række der var svære at overskue
   - Ny redigerbar RABAT-linje pr. varelinje (som på selve bonnen), og et "Oversæt ... til..."-felt (kun på desktop, samme som i bon-arkivet) - forudfyldt hvis ordbogen allerede kender teksten
   - Ny "Rabat total" og "Beregnet total" nederst, der opdateres live mens du retter priser/rabat - med en "Brug denne total"-knap til at kopiere den ind i selve Total-feltet
   - Claudes forslag til oversættelse og evt. fundne rabatbeløb fra scanningen bliver nu rent faktisk vist i gennemsynsskærmen (blev tidligere modtaget fra serveren, men droppet af frontenden uden at blive brugt)

## 2.0.36
   - Rettet grundlæggende designfejl i Indscan bon: Claude blev bedt om selv at regne rabatten fra prisen (fx 98,00 - 23,00 = 75,00), hvilket i praksis gav regnefejl på enkelte varelinjer (bekræftet: én linje endte forkert som 70,00 kr i stedet for 75,00 kr). Claude laver nu INGEN udregning overhovedet - "price" er nu udelukkende varens listepris PRÆCIS som den står trykt (fx 98,00), og "discount" er rabatbeløbet PRÆCIS som det står trykt (fx 23,00). Al regning (nettopris, rabat total) foretages nu af selve appen, ikke af Claude - markant mere pålideligt, da transskription er en langt enklere opgave end transskription+udregning
   - Bon-arkiv, gennemsynsskærm og prishistorik-opslag er opdateret til den nye betydning af "price" (listepris i stedet for nettopris)

## 2.0.37
   - Ny automatisk kontrol i gennemsynsskærmen: "Beregnet total" (summen af varelinjerne minus rabat) sammenlignes nu live med selve Total-feltet - stemmer de ikke overens, vises en tydelig advarsel med hvor meget der mangler/er for meget, så en fejllæst pris opdages FØR bonnen gemmes, i stedet for først at blive opdaget bagefter i arkivet

## 2.0.38
   - Gennemsynsskærmens varelinjer er redesignet til at genbruge PRÆCIS samme skrift/opsætning som bon-arkivet: varenavn til venstre/pris til højre uden kant om felterne, "{antal} x {stk-pris}" og en "Rabat -X kr"-linje - og begge dele vises nu KUN når de reelt afviger fra standard (antal 1, ingen rabat), ligesom i arkivet
   - Fjernet "✕ Fjern linje"-knappen fra hver varelinje - et tomt varenavn springes stadig automatisk over ved gem, så en linje kan stadig fjernes ved at rydde navnefeltet

## 2.0.39
   - Rettet to konkrete fejlscanninger fra en rigtig bon: (1) Claude havde selv ganget "2 x 46,50" sammen til price=93 i stedet for at aflæse bonnens eget trykte totalbeløb (skulle være 98,00 kr fra "2 x 49,00") - promptet forbyder nu udtrykkeligt enhver multiplikation/division ved udfyldelse af price/quantity, hvert tal skal læses uafhængigt direkte fra det trykte; (2) en vare ("ØKRR. HUSHOLDNING") fik opfundet/lånt et beløb (43,95 kr) den ikke selv havde trykt ud for sig på bonnen - promptet forbyder nu at tildele et beløb fra en nabolinje, og linjer uden eget trykt beløb (fx fortsættelse af et langt varenavn) skal udelades eller lægges sammen med varen ovenover i stedet for at blive sin egen (forkerte) vare

## 2.0.40
   - Alle kr-beløb i Indscan bon (gennemsynsskærm og bon-arkiv) vises nu konsekvent med 2 decimaler og komma som decimaltegn (fx "98,00 kr" i stedet for bare "98 kr") - gælder pris, rabat, stykpris, beregnet total/rabat total, total-tjekket og prishistorik. Ny `formatKr()`-hjælpefunktion; pris-/rabat-/total-inputfelterne udfyldes nu også med tvungne 2 decimaler, ikke kun de skrivebeskyttede visninger

## 2.0.41
   - Bon-arkivet ("Tidligere bonner") har nu to sorteringsknapper under "Opdater": "Dato" (nyeste bon-dato øverst) og "Navn" (alfabetisk efter butiksnavn). Skifter rækkefølgen med det samme uden et nyt kald til serveren - listen hentes stadig kun ved "Opdater"

## 2.0.42
   - Rettet to nye fejlscanninger fra en rigtig Kvickly-bon: (1) momsopgørelseslinjen "HERAF 25% MOMS IALT 27,98" blev fejlagtigt oprettet som sin egen vare - promptet forbyder nu udtrykkeligt betalings-/opsummeringslinjer (MOMS, AT BETALE, BETALINGSKORT, KONTANT, BYTTEPENGE m.fl.) som varer, med et konkret eksempel på netop denne fejl; (2) tre "RABAT 6,95-"-linjer i træk under samme vare fik varen oprettet TRE gange (én pr. rabatlinje) i stedet for én gang med rabatterne lagt sammen - promptet har nu en udtrykkelig, snævert afgrænset regel om at lægge flere rabatbeløb for samme vare sammen til ét discount-tal, i stedet for at duplikere varen

## 2.0.43
   - Ny "+"-knap ved siden af "Scan bon", til lange bonner der ikke kan fanges læseligt i ét billede: tryk "+", tag et billede, og vælg "Færdig" (send bonnen til Claude nu) eller "Fortsæt" (tag endnu et billede af samme bon) - gentages så mange gange som nødvendigt. Alle billeder sendes samlet til Claude i ét kald, som sammenstiller varelinjerne til ÉN bon. Almindelig "Scan bon" er uændret (ét billede, scanner med det samme). Samtidig hævet Claude-kaldets `max_tokens` fra 2048 til 4096, så en bon med mange varelinjer ikke risikerer at blive afskåret midt i svaret

## 2.0.44
   - Ny envejs-synkronisering til Home Assistants egen "Indkøbsliste" to-do-liste (`todo.indkobsliste`): når en vare tilføjes (manuelt, via stemme, eller via "Fjern + køb igen"), og når en "Over dato"-vare automatisk lægges tilbage på listen ved udløb, sendes den nu også til HA's native liste via `todo.add_item` - så Nabu/Assist kan læse den fulde liste op, uanset hvor varen oprindeligt blev tilføjet. Bruger samme `SUPERVISOR_TOKEN`-mønster som `/diagnostics/ha-position`; fejler stille i loggen hvis HA ikke kan nås, og forhindrer aldrig at varen gemmes i selve appen. Ny hjælpefunktion `sync_item_to_ha()` i `main.py`. Ikke kaldt ved `/restore` (backup-gendannelse), for ikke at spamme HA's liste med gamle varer. Første skridt af den aftalte to-vejs-synkronisering - den anden retning (HA's native liste → appen) er stadig parkeret

## 2.0.45
   - Selve Indkøbsliste-siden havde reelt kun stemmeinput ("🎤 Tilføj vare") - i modsætning til README'ens beskrivelse ("via stemme eller tekst") fandtes der intet tekstfelt der. Tilføjet et simpelt tekstfelt + "Tilføj"-knap under mikrofonknappen, som fallback når stemme ikke er tilgængelig (mikrofon-tilladelse blokeret, browser uden understøttelse, eller usikker HTTP-forbindelse hvor browseren nægter mikrofon-adgang) - browserens "Fejl: not-allowed" på stemmeknappen er præcis denne mikrofon-blokering, ikke en fejl i appen. Tekstfeltet bruger samme `/items`-endpoint og dermed samme HA-synkronisering (`sync_item_to_ha()`, v2.0.44) som stemmeinput
   - Forstørret versionsnummeret i hamburger-menuen (`#menu-version`, fx "v2.0.45") fra 0.85em til 1.2em, så det er mere synligt

## 2.0.46
   - HA-synkroniseringen (v2.0.44) er ændret fra ren tilføjelse til fuld SPEJLING: Home Assistants egen "Indkøbsliste" (`todo.indkobsliste`) bliver nu overskrevet så den PRÆCIS matcher app'ens aktive (ikke-afkrydsede) varer - både tilføjer det der mangler i HA og fjerner det i HA der ikke længere er aktivt i appen. Løser at varer tilføjet direkte i HA/til Nabu (udenom appen), afkrydsede varer, og slettede varer blev siddende i HA's liste for evigt. App'ens liste er den eneste autoritative kilde, indtil den anden retning (HA -> appen) evt. bygges senere
   - Ny hjælpefunktion `mirror_list_to_ha()` i `main.py`, som erstatter den tidligere kun-tilføjende `sync_item_to_ha()`. Bruger `todo.get_items` til at hente HA's nuværende varer, og `todo.remove_item`/`todo.add_item` til at rette forskellen. Kaldes nu også ved afkrydsning og sletning af varer, ikke kun ved tilføjelse. Fortsat ikke kaldt ved `/restore` (backup-gendannelse), og fejler stille i loggen hvis HA ikke kan nås

## 2.0.47
   - Anden retning af den to-vejs-synkronisering: nyt endpoint `GET /webhook/sync-from-ha`, som henter Home Assistants nuværende varer og opretter dem i appen hvis de mangler der - så en vare tilføjet direkte i HA (fx via Nabu/Assist, eller HA's eget to-do-kort) nu også dukker op i selve appen. Fjerner ikke noget fra appen (det er fortsat kun appens egne handlinger, via `mirror_list_to_ha()`, der bestemmer hvad der skal væk fra HA's liste)
   - Kræver en ny HA-automation der kalder det nye endpoint når `todo.indkobsliste` ændres - selve automation-opsætningen i Home Assistant er endnu ikke lavet, kun app-siden af funktionen

## 2.0.48
   - Rettet i HA-synkroniseringen: `/webhook/sync-from-ha` (v2.0.47) hentede alle varer fra Home Assistants liste, også de afkrydsede - en vare krydset af i HA's eget to-do-kort kunne derfor blive oprettet igen som ny, aktiv vare i appen. Henter nu kun varer med status `needs_action`
   - Varer hentet fra HA normaliseres nu som i `POST /items` (mellemrum fjernet, stort forbogstav, tomme navne springes over) via ny fælles hjælpefunktion `normalize_item_name()`, og sammenlignes uden hensyn til store/små bogstaver - så "mælk" sagt til Nabu ikke bliver en dublet af "Mælk" i appen
   - `mirror_list_to_ha()` (v2.0.46) fjerner nu også afkrydsede varer fra HA's liste, i stedet for at lade dem hobe sig op; står varen stadig aktivt i appen, lægges den tilbage som ikke-afkrydset
   - Dokumentation: README's automation-eksempel for HA → app bruger nu den nye syntaks (`triggers:`/`trigger:`/`actions:`/`action:`) og har et `id:`-felt (krævet for Traces-fanen), og CLAUDE.md har fået HA-synkroniseringen med i trin 3 og 4. Tilføjet `.gitignore` (bl.a. `__pycache__/`)
   - `requirements.txt`: `sqlmodel` låst til `<0.0.45`. Fra sqlmodel 0.0.45 afvises datetime-værdier uden tidszone ("Datetime values must have timezone information"), og appens modeller bruger `datetime.utcnow` overalt - da add-on-imaget bygges med de nyeste pakker ved hver opdatering, ville tilføjelse af varer ellers fejle helt efter opgradering. Fundet ved lokal test; en egentlig overgang til tidszone-bevidste datetimes er ikke lavet
   - Kendt begrænsning, ikke rettet: ændres noget i appen i det korte øjeblik mellem at en vare tilføjes i HA og at automationen når at kalde `/webhook/sync-from-ha`, fjerner spejlingen varen fra HA's liste igen, før den er hentet ind i appen

## 2.0.49
   - Ny valgfri indbygget planlægger (`app/scheduler.py`): add-on'et kan nu selv hente telefonens position fra Home Assistant, køre nærheds- og udløbstjekket og sende notifikationerne via Home Assistants notify-tjeneste - uden `rest_command` og automationer i `configuration.yaml`. Slås til i add-on'ets Konfiguration-fane: `tracker_entity` (fx `device_tracker.min_telefon`), `notify_service` (fx `notify.mobile_app_min_telefon`, med eller uden `notify.`), `proximity_threshold_m` (standard 50) og `sync_ha_list` (true henter også varer fra Home Assistants egen liste hvert minut). Tomme felter = slået fra, så eksisterende opsætninger virker uændret
   - Planlæggeren kalder de samme funktioner som webhook-endpoints'ene (`check_proximity`, `check_expiring_soon`, `sync_from_ha`) og deler deres tilstand, så en eksisterende automation kan stå sammen med planlæggeren uden at give dobbelte beskeder (den der kalder først, får tilstanden). Kan en notifikation ikke sendes, nulstilles den huskede butik/dato, så næste tjek prøver igen
   - Første skridt mod login via Home Assistants ingress (v2.0.51) og en opsætning uden YAML. Webhooks og port 8000 er endnu uændrede

## 2.0.50
   - Fejlfinding af den indbyggede planlægger (v2.0.49): hvis telefonens device_tracker ikke har koordinater (forkert enhed, `unavailable`, ...), hoppede nærhedstjekket før over uden at skrive noget. Det skriver nu en tydelig advarsel i loggen med årsagen (første gang, og derefter hvert 10. minut)
   - Nyt endpoint `GET /diagnostics/scheduler`: viser de indstillinger planlæggeren har læst, hvornår den sidst kørte, og for nærhed/udløb/synkronisering udfaldet af det seneste tjek (position, butik, afstand, besked, evt. fejl). Tidspunkter i UTC. API-nøglen vises aldrig

## 2.0.51
   - Ingress: add-on'et kan nu åbnes inde i Home Assistant (egen menuindgang "Indkøbsliste" i sidepanelet, samt "Åbn webgrænseflade"), beskyttet af Home Assistants eget login og fjernadgang - uden åben port og uden eget domæne. Port 8000 og den gamle adresse virker uændret indtil videre (lukkes som standard i en senere version)
   - Frontenden udleder nu selv adresse-præfikset (`API_BASE`) ud fra siden, så alle kald virker både direkte, via tunnel og under ingress (`/api/hassio_ingress/<token>/…`)
   - `GET /` sender browsere videre til appen (også under ingress via `X-Ingress-Path`); øvrige kald får det gamle JSON-svar
   - Versionsnummeret i menuen hentes nu fra serveren (`GET /version`, læst fra config.yaml) i stedet for en fast tekst, som var blevet stående på v2.0.48. `config.yaml` kopieres nu med ind i imaget

## 2.0.52
   - Indscan bon: en bons løbenummer kunne blive læst som en del af datoen (bon-nummer `190 771 12` lige før datoen `12 12 26` gav 12-12-2012). Promptten forklarer nu det danske datoformat (`DD MM ÅÅ` lige før klokkeslættet, tocifret år = 20ÅÅ), og Claude får dagens dato oplyst
   - Appen kontrollerer desuden selv den læste dato: er den i fremtiden eller mere end 10 år gammel, droppes den, så feltet står tomt og kan udfyldes i stedet for at gemme en forkert dato

## 2.0.53
   - Indscan bon: datoen blev stadig læst forkert (26 blev til 25). Claude afleverer nu også datoen bogstaveligt som trykt (`purchase_date_text`, fx "12 12 26 14:59"), og appen tolker selv dag/måned/år af den tekst - løbenumre foran datoen kommer ikke med
   - Bon-scanningen bruger nu Claude Sonnet i stedet for Haiku som standard, fordi Haiku misaflæste cifre (år 26 som 25, pris 17,55 som 17,95). Kan ændres med den nye add-on-option `receipt_model` (tom = standard). Kostnaden pr. bon er lidt højere, men stadig få øre

## 2.0.54
   - Rettelse af v2.0.53: Claude Sonnet 5.5 afviser tvungen værktøjsbrug (`tool_choice` af typen `tool`) med fejl 400, så Indscan bon fejlede. Scanningen bruger nu `tool_choice: auto` til Sonnet 5.5 (og prøver automatisk igen med auto, hvis en anden model afviser det), og promptten beder Claude kalde værktøjet. `max_tokens` er hævet til 16000, fordi Sonnet tænker og tænketokens tæller med
   - Fejlbeskeden viser nu selve teksten fra API'et i stedet for kun statuskoden

## 2.0.55
   - Indscan bon: pant-linjer (fx "PANT 3,00") blev udeladt, så varelinjerne gav 3,00 kr for lidt i forhold til totalen og advarslen "Total stemmer ikke" kom. Pant skal med som sin egen varelinje, for den indgår i totalen. Prompt og værktøjsbeskrivelse er rettet

## 2.0.56
   - Indscan bon: under datofeltet står nu datoen i klartekst på dansk (fx "= 10. december 2026") samt den tekst Claude læste på bonnen (fx "10 12 26 14:13"). Browserens eget datofelt følger browserens sprog og kan vise måned/dag/år, så man ikke kunne se hvad der egentlig var læst. Rettes datoen i feltet, forsvinder bon-teksten, og klarteksten følger det rettede

## 2.0.57
   - Indscan bon: datofeltet er nu appens eget tekstfelt i dansk rækkefølge (dd-mm-åååå) i stedet for browserens datofelt, som følger browserens sprog og kunne vise måned/dag/år. Accepterer 10-12-2026, 10.12.2026, 10/12/26, 10 12 26 og 10122026; en ugyldig dato (fx 31-02-2026) afvises med en tydelig besked før gem. Datoen gemmes uændret som ÅÅÅÅ-MM-DD

## 2.0.58
   - Indscan bon: klokkeslættet på bonnen (fx 14:13) læses nu med, vises i et eget felt "Tid" ved siden af datoen (tt:mm, kan rettes), gemmes (`purchase_time`, ny kolonne som tilføjes automatisk i den eksisterende database), vises i bon-listen ("10.12.2026 kl. 14:13") og tages med i sikkerhedskopi/gendannelse. Bonner uden tidspunkt (alle ældre) virker uændret. Står der to bonner på samme dag, sorteres de efter tidspunkt

## 2.0.59
   - Bon-arkivet: ny knap "Ret bon" ved siden af "Slet bon". Den åbner den gemte bon i samme skærm som efter en scanning, så butik, dato, tid, total og alle varelinjer (navn, pris, antal, rabat, oversættelse) kan rettes, og linjer kan tilføjes eller fjernes. Gem opdaterer bonen (nyt endpoint `PUT /receipts/{id}`); bonens id, oprettelsestidspunkt og den oprindelige scanning bevares. Oversættelser der rettes her, huskes i ordbogen som ved en scanning
