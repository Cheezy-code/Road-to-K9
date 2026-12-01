# Road to K9 — Update 1 (0.2.0-U1)

Bouwpakket voor Android. Gebaseerd op het werkende B01-project, met B02–B04 en praktijkstatistieken toegevoegd. Dit is ontwikkelsoftware, geen geteste APK-release. Het ontwerpdocument in `docs/` blijft de referentie.

## Installatie als update — behoud van gegevens

1. Pak de ZIP uit. Open de hoofdmap met `settings.gradle`, `app/` en `.github/` in VS Code.
2. Gebruik je bestaande Road to K9 repository/project. Kopieer **alle** uitgepakte bestanden naar de hoofdmap, inclusief de verborgen `.github`-map. Overschrijf de bestaande bronbestanden; bewaar je eigen signing-instellingen/keystore. Commit en push.
3. GitHub Actions → **Build Road to K9 APK** → Run workflow (push bouwt ook automatisch). Download artifact `Road-to-K9-Update1-APK`, pak uit en installeer `app-debug.apk` over B01 heen.
4. Open de app en controleer eerst dat de oorspronkelijke naam en het thema nog aanwezig zijn.

Application ID `nl.roadtok9.app`, interne HTTPS-origin `https://appassets.androidplatform.net/assets/www/` en database `road-to-k9` zijn ongewijzigd. `versionCode` is 2. Het IndexedDB-schema blijft versie 1: B01 bevatte de benodigde stores al. Er wordt geen database gewist. De nieuwe app hergebruikt de oude trainer-ID en voorkeuren.

**Gebruik dezelfde ondertekeningssleutel als B01.** Als Android meldt dat het pakket conflicteert of niet geïnstalleerd kan worden, verwijder B01 niet: daarmee verdwijnen doorgaans de lokale gegevens. Herstel eerst dezelfde ondertekening. Als bij B01 geen vaste debug-keystore werd ingesteld, kan een nieuwe GitHub-run een andere sleutel hebben. Deze ZIP kan die eerdere sleutel niet reconstrueren. Bij lokaal bouwen geldt dezelfde waarschuwing. Back-up/herstel volgt in update 3; gebruik voorlopig testgegevens.

De bestaande workflow ondersteunt de repository secret `K9_DEBUG_KEYSTORE_B64` (base64 van dezelfde debug-keystore). Alleen wanneer je nog geen echte gegevens hebt en bewust een schone ontwikkelinstallatie wilt, kun je een nieuwe vaste sleutel maken. Bewaar de sleutel veilig buiten de repository. Debug-ondertekening is voor ontwikkeling, niet distributie via Play Store.

### Lokale APK-builder
Java 17, Android SDK 35, Gradle 8.11.1, AGP 8.9.2. Voer `gradle :app:assembleDebug` of `build-apk.ps1` uit. Output: `app/build/outputs/apk/debug/app-debug.apk`. Geen Gradle-wrapper; CI installeert Gradle. Internet is nodig voor de build, niet voor het uitvoeren van de APK.

## Wat is in de broncode opgenomen?

- Vier hoofdtabs, centrale lichte/donkere huisstijl en lokale voorkeuren.
- Lokale trainers, profielfoto, actieve hond, hondenprofielen en eigenaar/medetrainer. Alleen eigenaar beheert toegang en hondgegevens. Archiveren, herstel en expliciet definitief wissen. Geen echte accounts, PIN of serverbeveiliging: profielwissel is lokaal vrij toegankelijk.
- Gewichtsregistratie met één datum per hond, grafiek, verschil, historie en wijzigingsrechten.
- Tien vaste categorieën in drie groepen. Geen standaard oefeningen, privébibliotheek per trainer, onafhankelijke kopieën, favorieten, vrije stappen, herordenen, criteria en status, beheersing 0–5, prullenbak 30 dagen (opruimen bij openen), historische snapshots in trainingen.
- Dag/week/maandplanner als periodeoverzicht, rustdagen, herhalingen, wijzigingen van open reeks, langetermijndoelen. Herhalingen worden vooraf aangemaakt: kies 2–100 afspraken per reeks.
- Stopwatch, countdown in de app, tellers, meerdere resultaten per oefening/stap, observaties, conceptopslag en hervatten. Bij expliciet concept bewaren pauzeert de stopwatch; bij onverwachte afsluiting kan een lopende stopwatch doortellen. Notities worden bij wijziging en navigatie opgeslagen; abrupt afsluiten tijdens een schrijfactie kan de laatste invoer verliezen.
- Verplichte media-vraag bij afronden. Optionele foto/video via bestandskiezer of Android-camera-intent. Meerdere bestanden, koppeling aan oefening/stap, lokale Blob-opslag, afspelen/verwijderen en achteraf toevoegen. Opnamekwaliteit wordt door de camera-app bepaald; 720p is een advies. Geen automatische compressie of kwaliteitsselectie; geen video-duur/thumbnail extractie. Bestandsgrootte en geschatte quota worden gecontroleerd. De camera kan tijdelijke bestanden in de Android-cache achterlaten.
- Dagboek met filters, achteraf registreren en resultaten bewerken. Historische oefening- en stapsnapshot blijft ook na verwijderen oefening bestaan.
- Praktijkstatistieken, filters op trainer/periode/oefening/afleiding, pogingen, tijd zonder dubbele sessietelling, categorieën, doelen, geplande/uitgevoerde sessies, gewicht. Tijd bij filters is totale duur van passende sessies; geen afzonderlijke tijdverdeling over oefeningen.

## Nog niet inbegrepen / aandachtspunten

- Academy, lesstof, vragenbank, adaptief oefenen, examen en persoonlijke studiestatistieken: update 2. Academy toont daarom een duidelijke melding in plaats van niet-werkende knoppen.
- Back-up, herstel, export/import van oefeningen/bibliotheken, PDF/CSV, versleuteling en opslagbeheer: update 3.
- Achtergrondmeldingen en herinneringen buiten de app nog niet geïmplementeerd; countdown is visueel terwijl de app open is. Planner is een lijstweergave per periode, geen visueel maandraster. Reeksen zijn eindig.
- Android camera, codec/afspelen, opslagquota, update-installatie en echte IndexedDB-hervatting zijn nog niet op een toestel getest. App-icoon blijft tijdelijk B01-logo. Formulieren buiten de training moeten expliciet worden opgeslagen; navigeren of thema veranderen kan niet-opgeslagen invoer verwerpen. Geen server of synchronisatie tussen telefoons.

## Testvolgorde op je telefoon

1. Installeer over B01; controleer naam en thema. Zet vliegtuigmodus aan. Open de vier hoofdmenu's.
2. Maak twee testtrainers en een testhond. Voeg een foto toe. Deel hond alleen vanuit eigenaar; wissel naar medetrainer en controleer dat toegang beheren niet mogelijk is.
3. Registreer twee verschillende data/gewichten; controleer grafiek, dubbele datum, wijzig/verwijderrecht.
4. Maak een eigen oefening in privébibliotheek; kopieer naar hond, verander stappen/criteria, controleer onafhankelijke kopie en privézichtbaarheid. Wis en herstel.
5. Plan enkele herhalingen, wissel dag/week/maand; wijzig één of meer toekomstige afspraken. Start een afspraak, registreer pogingen, noteer observatie, pauzeer/bewaar, sluit app en hervat.
6. Rond af zonder video; tweede training met foto/video uit galerij; derde met camera. Controleer afspelen, terugvinden na herstart, koppeling aan stap en verwijderen. Annuleer een bestandskiezer en controleer dat concept blijft bestaan.
7. Controleer dagboek/statistieken, filter, verwijder vervolgens de oefening en controleer historische registratie. Test lichte modus.

## Ontwikkeltests

`node tests/logic.mjs` geslaagd: logica van rollen, kopiëren, herhaling, unieke weging, concept/afronding, planning, statistiek en historie in een gesimuleerde opslag. `node --input-type=module --check < app/src/main/assets/www/app.js` en idem voor db.js: syntaxis gecontroleerd. `python tests/smoke.py` vereist Chromium en Python Playwright; volledige browsertest is meegeleverd maar de uitvoer werd geblokkeerd door lokaal browserbeleid (ERR_BLOCKED_BY_ADMINISTRATOR). De Android SDK is hier niet beschikbaar; APK niet gecompileerd of op Android getest. Dit pakket is klaar voor de volgende build- en praktijktest, nog niet voor definitieve vrijgave.
