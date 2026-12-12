<!-- Sidst opdateret: 2026-12-12 (v2.0.49) -->
# HA Indkøbsliste

Dansk indkøbsliste-app med stemmeinput og automatisk butiksgenkendelse via GPS.
Kører som et Home Assistant add-on, bygget i Python (FastAPI + SQLModel) med en
simpel HTML/JS-frontend.

Ideen er enkel: du tilføjer varer til listen hjemmefra (eller med stemmen, på
farten), og når du senere nærmer dig en af dine faste butikker, sender Home
Assistant automatisk en notifikation til telefonen med det, du mangler at
købe – uden at du selv skal huske at åbne en app. Suppleret med en "over
dato"-funktion til varer derhjemme, talt dato-indtastning, og en daglig
udløbspåmindelse.

## Hvad kan den?

- **Indkøbsliste** – tilføj varer via stemme eller tekst, kryds af/slet, stort
  forbogstav sættes automatisk
- **Butikker** – opret manuelt, eller automatisk ud fra din nuværende GPS-position
  (opslag via Overpass, med Nominatim som fallback). Understøtter GPS-kalibrering:
  gå en runde om butikken, indsaml punkter, og appen beregner selv centrum og
  radius. Butikker kan omdøbes, så to butikker med samme kædenavn (fx to
  "Netto") ikke forveksles
- **Automatisk nærheds-notifikation** – Home Assistant spørger appen hvert
  minut om du er tæt på en kendt butik. Appen husker selv hvornår du sidst er
  blevet advaret, så du ikke får samme besked igen og igen, mens du står
  stille i butikken
- **Synkronisering med Home Assistants egen liste** – Indkøbslisten
  synkroniseres med Home Assistants indbyggede to-do-liste
  (`todo.indkobsliste`), så Nabu/Assist kan læse den fulde liste op eller få
  varer tilføjet med stemmen direkte i HA. App → HA er en fuld spejling
  (varer der afkrydses/slettes i appen, forsvinder også fra HA's liste); HA →
  app henter kun det der mangler ind i appen, uden at slette noget der.
  Sidstnævnte retning kræver en ekstra automation i HA – se installation
  nedenfor
- **Over dato** – registrer varer derhjemme med en talt holdbarhedsdato via et
  popup-flow: sig varens navn → indtal dato → godkend eller prøv igen. Dansk
  datofortolkning forstår både ordenstal ("tolvte") og grundtal ("tolv"),
  månedsnavne og numeriske formater. Kort markeres **rød på selve
  udløbsdatoen**, og **gul** fra dagen efter og frem. Overskredne varer
  lægges automatisk tilbage på selve indkøbslisten. Hvert kort har også en
  "🛒 Fjern + køb igen"-knap, til når du har brugt det sidste af noget og
  skal have mere
- **Indscan bon** – tag et billede af en kassebon med telefonens kamera (eller
  flere billeder af samme bon ved lange kvitteringer, via "+"-knappen ved
  siden af "Scan bon" – tag et billede, vælg "Færdig" eller "Fortsæt", gentag
  efter behov), og Claude (vision) udleder butik, dato, varer og priser som
  struktureret tekst – **billedet gemmes aldrig**, hverken permanent eller
  midlertidigt. Claude transskriberer udelukkende de tal der faktisk står
  trykt på bonnen (ingen egen udregning eller gætteri); appen beregner selv
  nettopriser og rabat-totaler, og en live "Total stemmer/stemmer ikke"-kontrol
  i gennemsynsskærmen advarer FØR bonnen gemmes, hvis varelinjernes sum ikke
  matcher bonnens egen totalsum – typisk tegn på en fejllæst pris. Du ser
  altid resultatet til gennemsyn/rettelse, før noget gemmes (samme "godkend
  før gem"-princip som Over dato). Rummer også et arkiv over tidligere bonner
  (sorterbart efter dato eller navn), og et prishistorik-opslag pr. vare på
  tværs af alle bonner. Kræver en Anthropic API-nøgle – se
  ["Indscan bon: Anthropic API-nøgle"](#indscan-bon-anthropic-api-nøgle)
  nedenfor. Rabat pr. vare (fx "RABAT 6,95-" lige under en vare, almindeligt
  hos bl.a. Føtex) fanges korrekt og vises som "Rabat total" i bon-arkivet.
  Alle kr-beløb vises konsekvent med 2 decimaler og dansk komma (fx "98,00 kr")
- **Bon-oversættelser** – kassebon-tekst er ofte forkortet/kryptisk (fx
  "3st ROASTBEEF"). I bon-arkivet kan hver varelinje få en manuel
  oversættelse til almindelig tekst; den gemmes i en global ordbog, så
  fremtidige scanninger af samme rå tekst automatisk foreslår oversættelsen,
  og prishistorik-opslag matcher på den pæne tekst. "Opdater"-knappen i
  bon-arkivet synkroniserer også automatisk alle ældre bonner med den
  nyeste ordbog, så én rettelse slår igennem alle steder samme rå tekst
  optræder. Oversættelsesfeltet vises **kun på PC/desktop** (enheder med
  mus/trackpad) – ikke på mobil, hvor det bare ville være i vejen
- **Indstillinger** – stemmerettelser (ord talegenkendelsen konsekvent hører
  forkert, fx "roastbeef" hørt som "roskilde", rettes automatisk før det
  vises/gemmes), og en konfigurerbar daglig notifikation for varer der snart
  går over dato (antal dage før + klokkeslæt)
- **Diagnostik** – se de seneste positionstjek og udløste notifikationer
  direkte i appen, uden at skulle grave i Home Assistants egne logs
- **Backup/gendan** – download og upload en JSON-backup af alle butikker,
  varer, bonner (fra Indscan bon) og bon-oversættelser, fx før en
  versionsopgradering. Gendannelse er idempotent – dubletter springes
  automatisk over, så samme backup-fil trygt kan gendannes flere gange

## Arkitektur

| Del | Teknologi |
|---|---|
| Backend | FastAPI + SQLite (SQLModel) |
| Frontend | Én statisk HTML/JS-fil, tabs til Indkøbsliste/Butikker/Over dato/Indscan bon/Diagnostik/Notifikationer/Backup/Indstillinger |
| Hosting | Home Assistant add-on, installeret via dette GitHub-repo |
| Ekstern adgang | Cloudflare Tunnel |
| Bon-genkendelse | Claude (Anthropic API, vision) – kun til Indscan bon |

Filstruktur i korte træk:

```
repository.yaml        ← gør repoet installerbart som add-on repo i HA
indkobsliste/
  config.yaml          ← add-on-metadata, version og ANTHROPIC_API_KEY-option
  app/
    main.py            ← FastAPI-endpoints
    models.py          ← databasemodeller (SQLModel)
    database.py         ← init/migration af SQLite
    overpass.py         ← butiksopslag via OpenStreetMap Overpass
    nominatim.py         ← fallback-opslag + afstandsberegning
    danish_date.py       ← fortolker talte/skrevne danske datoer til rigtige datoer
    receipt_scan.py      ← sender bon-billeder til Claude, udleder struktureret data
  frontend/
    index.html          ← hele frontenden
```

---

## Installation

> Bruger du en Claude-agent til selve installationen (fx "installer dette
> add-on for mig"), findes der en dedikeret instruktionsfil til den:
> [CLAUDE.md](CLAUDE.md). Trinene nedenfor er skrevet til et menneske, der
> selv klikker sig igennem.

### 1. Home Assistant (selve add-on'et)

1. Gå til **Settings → Add-ons → Add-on Store**
2. Klik ⋮ (menuen øverst til højre) → **Repositories**
3. Tilføj dette repos URL (fx `https://github.com/moskms/HA-Indkobsliste`)
4. Find "Indkøbsliste" i listen over tilgængelige add-ons, og installer
5. Start add-on'et, og bekræft at du kan tilgå frontenden lokalt via
   `http://<din-ha-adresse>:8000/app`

**Valgfrit – ekstern adgang uden for hjemmenetværket:**
Sæt en Cloudflare Tunnel op, der peger på samme port som add-on'et lytter på
(standard `8000`). Så kan du tilgå listen fra en vilkårlig URL, uafhængigt af
om du er hjemme på wifi eller ej.

### 2. Home Assistant-siden (automation + rest_command)

> **Nyt i v2.0.49 – du kan springe dette afsnit over.** Add-on'et kan selv
> hente telefonens position og sende notifikationerne, uden `rest_command` og
> automationer. Udfyld i stedet add-on'ets **Configuration**-fane:
> `tracker_entity` (fx `device_tracker.min_telefon`), `notify_service`
> (fx `notify.mobile_app_min_telefon`), evt. `proximity_threshold_m` (standard
> 50 m), og sæt `sync_ha_list` til `true`, hvis varer fra Home Assistants egen
> liste også skal hentes ind. Stop og start add-on'et bagefter. Findes
> både automationer og indstillinger, får du stadig kun én besked pr. ankomst.
> Afsnittet herunder gælder kun, hvis du vil beholde automationerne.

Tilføj følgende i `configuration.yaml` (begge rest-kald under samme
`rest_command:`-nøgle – YAML tillader kun én i toppen af filen):

```yaml
rest_command:
  indkobsliste_check_proximity:
    url: "http://localhost:8000/webhook/check-proximity?lat={{ lat }}&lon={{ lon }}&threshold_m=50"
    method: GET

  indkobsliste_check_expiring_soon:
    url: "http://localhost:8000/webhook/check-expiring-soon"
    method: GET
```

Opret derefter en automation for nærheds-notifikationer (fx
`automations/indkobsliste_proximity.yaml`, **husk `- ` foran `alias:`** hvis
den ligger i sin egen fil under `!include_dir_merge_list`):

```yaml
- id: "indkobsliste_proximity_check"
  alias: Indkøbsliste - tjek nærhed til butikker
  description: Tjekker hvert minut om du er tæt på en kendt butik
  mode: single
  triggers:
    - minutes: /1
      trigger: time_pattern
  conditions: []
  actions:
    - action: rest_command.indkobsliste_check_proximity
      data:
        lat: "{{ state_attr('device_tracker.DIN_TELEFON', 'latitude') }}"
        lon: "{{ state_attr('device_tracker.DIN_TELEFON', 'longitude') }}"
      continue_on_error: true
      response_variable: proximity_response
    - if:
        - condition: template
          value_template: "{{ proximity_response is defined and proximity_response['status'] == 200 and proximity_response['content']['should_notify'] }}"
      then:
        - action: notify.DIT_NOTIFY_SERVICE
          data:
            title: Indkøbsliste
            message: "{{ proximity_response['content']['message'] }}"
```

Udskift `device_tracker.DIN_TELEFON` og `notify.DIT_NOTIFY_SERVICE` med dine
egne entity-navne (se punkt 3 nedenfor for hvordan du finder det rigtige
notify-navn).

**Valgfrit – daglig udløbsnotifikation:** hvis du bruger "Over dato" og vil
have en daglig påmindelse, opret også en automation der kalder
`/webhook/check-expiring-soon` periodisk (fx hvert 5. minut). Selve
klokkeslættet og antal dage før udløb styres fra appens Indstillinger-fane,
ikke fra automationen – den må derfor gerne tjekke oftere end den rent
faktisk sender noget, endpointet sørger selv for kun én besked pr. dag:

```yaml
- id: "indkobsliste_expiry_notify"
  alias: Indkøbsliste - udløbsnotifikation
  triggers:
    - minutes: /5
      trigger: time_pattern
  conditions: []
  actions:
    - action: rest_command.indkobsliste_check_expiring_soon
      response_variable: expiry_check
    - condition: template
      value_template: "{{ expiry_check.content.should_notify }}"
    - action: notify.DIT_NOTIFY_SERVICE
      data:
        title: Over dato snart
        message: "{{ expiry_check.content.message }}"
```

**Synkronisering med Home Assistants egen liste (`todo.indkobsliste`):**

Retningen app → HA virker automatisk uden yderligere opsætning – appen
bruger selv `SUPERVISOR_TOKEN` (kræver `homeassistant_api: true` i
`config.yaml`, allerede sat som standard) til at spejle sin liste over til
HA's indbyggede to-do-liste, hver gang en vare tilføjes, afkrydses eller
slettes i appen.

Retningen HA → app (så en vare tilføjet direkte i HA, fx via Nabu/Assist
eller HA's eget to-do-kort, også dukker op i appen) kræver en ekstra
`rest_command` (tilføjes som endnu en undernøgle i det samme block som
ovenfor) og en ny automation:

```yaml
  indkobsliste_sync_from_ha:
    url: "http://localhost:8000/webhook/sync-from-ha"
    method: GET
```

```yaml
- id: "indkobsliste_sync_from_ha"
  alias: Indkøbsliste - synkroniser fra HA til app
  description: Kalder appen når Home Assistants egen indkøbsliste ændres, så nye varer tilføjet direkte i HA også kommer med i appen
  mode: single
  triggers:
    - trigger: state
      entity_id: todo.indkobsliste
  conditions: []
  actions:
    - action: rest_command.indkobsliste_sync_from_ha
      continue_on_error: true
```

`todo.indkobsliste` er entity-id'et for HA's egen to-do-liste til dette
add-on – bekræft det selv via Developer Tools → States, da det kan afvige
hvis du har omdøbt add-on'et eller listen.

### 3. Telefonen

1. Installer **Home Assistant Companion App** (Android/iOS) og log ind på din
   HA-instans – det er det, der leverer både GPS-position
   (`device_tracker`-enheden) og selve notifikations-servicen
2. **Find det korrekte notify-servicenavn**: Developer Tools → Actions → søg
   "notify" – brug det navn, HA rent faktisk lister (det matcher ikke altid
   telefonens "pæne" navn, fx `notify.mobile_app_sm_s918b` i stedet for det
   forventede modelnavn)
3. Slå lokationsdeling til med **høj nøjagtighed**, sæt appen på undtagelseslisten
   for batterioptimering, og giv lokationstilladelse **"Altid"** – ellers bliver
   baggrundspositionen upålidelig
4. Åbn appens URL (Cloudflare Tunnel-adressen, eller din lokale HA-adresse +
   `/app`) i telefonens browser, og læg den evt. som genvej på hjemmeskærmen

### Indscan bon: Anthropic API-nøgle

"Indscan bon" kræver en Anthropic API-nøgle (fra [console.anthropic.com](https://console.anthropic.com))
for at kunne genkende bonner. Uden en nøgle viser fanen bare en tydelig fejl –
resten af appen fungerer upåvirket.

1. Opret/hent din nøgle på console.anthropic.com
2. I Home Assistant: **Settings → Add-ons → Indkøbsliste → Configuration**
   (ikke Info-fanen) → indtast nøglen i feltet **"Anthropic api key"** → Save
3. Genstart add-on'et (Info-fanen → Stop → Start), så den nye konfiguration
   bliver læst ind

Nøglen sættes udelukkende her – den står aldrig i kildekoden eller committes
til git.

---

## Status – hvad er opnået

- [x] Fuld indkøbsliste med stemme-/tekstinput
- [x] Butiksoprettelse manuelt og automatisk via GPS (Overpass + Nominatim-fallback)
- [x] GPS-kalibrering af butiksradius
- [x] Stateful nærheds-webhook, der undgår gentagne notifikationer
- [x] Over dato: talt dato-indtastning via popup-flow, med godkend/prøv igen
- [x] Dansk datofortolkning: ordenstal, grundtal, månedsnavne og numeriske formater
- [x] Stemmerettelsesliste til ord talegenkendelsen konsekvent hører forkert
- [x] Daglig, konfigurerbar udløbsnotifikation for varer der snart går over dato
- [x] Diagnostik-fane med positionstjek og HA-position-sammenligning
- [x] Backup/gendan-funktion
- [x] Robust automation-opsætning (overlever fejlede kald uden at crashe)
- [x] Notifikationslog til at spore falske positiver bagudrettet
- [x] Cloudflare Tunnel-deployment til ekstern adgang
- [x] Automatisk SQLite-migration ved nye modelfelter (ingen manuel migration nødvendig)
- [x] Indscan bon: kamera-scanning af kassebonner via Claude (vision), med
      gennemsyn/rettelse før gem – billedet gemmes aldrig
- [x] Arkiv over tidligere bonner, og prishistorik-opslag pr. vare
- [x] "Fjern + køb igen"-knap på Over dato-kort
- [x] Rød/gul statusmarkering på Over dato (rød på udløbsdatoen, gul derefter)
- [x] Manuel bon-tekst-oversættelsesordbog (kun synlig på desktop), anvendt
      automatisk ved fremtidige scanninger og i prishistorik-matching
- [x] Ren transskription (ingen egen udregning) af priser/rabat ved
      bon-scanning, med et aktivt total-mismatch-tjek i gennemsynsskærmen
      der advarer om en formodet fejllæst pris, før bonnen gemmes
- [x] Flerbilledescanning af lange bonner – flere billeder af samme bon
      sendes samlet til Claude og sammenstilles til én bon
- [x] Sortering af bon-arkivet efter dato eller butiksnavn
- [x] Konsekvent kr-beløbsformattering (2 decimaler, dansk komma) gennem
      hele Indscan bon
- [x] To-vejs synkronisering med Home Assistants egen to-do-liste
      (`todo.indkobsliste`): app → HA er en fuld spejling (tilføjer og
      fjerner), HA → app henter nye varer ind uden at slette noget i appen
      (kræver en ekstra automation i HA, se installation)

## Status – hvad mangler

- [ ] Vare-til-butikstype-matching (vis hvilken vare der typisk fås hvor –
      `shop_type` gemmes allerede på hver butik, klar til dette)
- [ ] TTS (højtlæst besked) i stedet for/i tillæg til tekst-notifikation
- [ ] Individuel `threshold_m` pr. butik i stedet for én fælles værdi for alle
- [ ] Undersøge og rette falske positiver ved butikker der ligger tæt på
      hinanden (fx to butikker med overlappende kalibreret radius)

---

## Vigtige faldgruber (læs før du ændrer noget)

- Versionsnumre i `config.yaml` sammenlignes **numerisk pr. segment**
  (`1.0.31` > `1.0.4`) – brug altid enkeltvise trin
- Kun `aarch64`/`amd64` som arkitektur i `config.yaml` – udfasede arkitekturer
  giver en stille afvisning uden tydelig fejl
- Cloudflare overskriver automatisk 4xx/5xx-svar – diagnostik-endpoints svarer
  derfor altid 200, med success/error i JSON-body
- Tag altid en `/backup` **før** en versionsopgradering – app-data kan gå tabt
  ved geninstallation
- Tjek altid det faktiske notify-servicenavn via Developer Tools, stol ikke på
  et gæt ud fra telefonens modelnavn
- Kun ét `rest_command:` og ét `automation:` som topnøgle i `configuration.yaml`
  – nye rest-kald tilføjes som en ny undernøgle i det eksisterende block, ikke
  som et nyt separat block
- Home Assistant 2024.8/2024.10 omdøbte automation-nøgler (`service:` →
  `action:`, `platform:` → `trigger:`) – gammel syntaks virker stadig, men
  VS Code-extensionen flager den som forældet
- **Filer under `!include_dir_merge_list` SKAL starte med `- ` foran den
  første nøgle** (fx `- id:` eller `- alias:`), ellers bliver hele filen
  stille ignoreret af Home Assistant – **uden nogen fejl i loggen**. Bekræftet
  reelt tilfælde: en udløbs-automation uden `- ` foran fandtes bare aldrig,
  og der stod intet om det nogen steder
- Automationer skal have et `id:`-felt for at kunne bruges med
  **Traces**-fanen (Settings → Automations → automationen → Traces) – uden
  det får du blot en fejl om at tilføje et ID, selvom automationen kører fint
- En forsøgt in-app kameravisning (browserens `getUserMedia`, med egen
  lys/torch-knap) til Indscan bon gav i praksis markant dårligere, uskarpe
  billeder end telefonens egen kamera-app (ingen autofokus/stabilisering) –
  rullet tilbage igen. Telefonens egen kamera-app har allerede sin egen
  lys/blitz-knap indbygget, ingen kode nødvendig for det
- Termisk kvitteringspapir falmer fysisk over tid – ældre, falmede bonner kan
  give Claude fejlagtige aflæsninger, især af små cifre som datoen (bekræftet:
  en ældre bon læst forkert, en frisk-printet bon læst 100% korrekt). Det er
  derfor gennemsyns-/rettelses-skærmen i Indscan bon er et krævet trin, ikke
  bare et ekstra klik

## Licens

MIT – se filen [LICENSE](LICENSE).
