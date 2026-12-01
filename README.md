# Road to K9 — B01 (0.1.0)

Werkelijk Android-bouwproject (broncode) voor de eerste technische bouwfase. Geen gecompileerde APK. De functionele baseline staat in `docs/Road_to_K9_V1.0_Programma_van_eisen.docx`.

## APK bouwen met GitHub Actions (zoals Road to Math)

1. Pak de ZIP uit. Open de uitgepakte hoofdmap in VS Code. In deze map staan `settings.gradle`, `app/` en `.github/`.
2. Gebruik een **nieuwe** GitHub-repository voor Road to K9 (bij voorkeur privé). Kopieer of commit alle bestanden naar de hoofdmap van die repository, ook de verborgen map `.github`.
3. Stel bij voorkeur vóór de eerste APK-build een vaste testondertekening in (zie hieronder). Dit is nodig om volgende APK's als update te kunnen installeren zonder dataverlies.
4. Push naar `main` of `master`. Of ga in GitHub naar Actions → Build Road to K9 APK → Run workflow.
5. Open de geslaagde workflow en download het artifact `Road-to-K9-B01-APK`. Pak dit uit en installeer `app-debug.apk` op Android.

De workflow gebruikt Java 17, Android SDK 35, Gradle 8.11.1 en AGP 8.9.2. Internet is nodig voor de build, niet voor het uitvoeren van de APK. Het project bevat geen Gradle wrapper; de workflow installeert de vaste Gradle-versie zelf. Gebruik bij een lokale build een geïnstalleerde Gradle 8.11.1, JDK 17, SDK 35 en een correct ingestelde ANDROID_HOME of local.properties. Start `gradle :app:assembleDebug` of `build-apk.ps1`. Output: `app/build/outputs/apk/debug/app-debug.apk`.

## Vaste testondertekening (belangrijk voor updates)

Een standaard debug-keystore die GitHub op een nieuwe runner maakt, kan iedere build verschillen. Android accepteert een update alleen als de ondertekening en app-ID overeenkomen. Maak daarom één eigen debug-keystore op je pc (PowerShell, JDK geïnstalleerd):

```powershell
keytool -genkeypair -v -keystore k9-debug.keystore -storepass android -alias androiddebugkey -keypass android -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Android Debug,O=Road to K9,C=NL"
[Convert]::ToBase64String([IO.File]::ReadAllBytes((Resolve-Path .\k9-debug.keystore))) | Set-Clipboard
```

GitHub repository → Settings → Secrets and variables → Actions → New repository secret. Naam: `K9_DEBUG_KEYSTORE_B64`; waarde: de gekopieerde base64-inhoud. Bewaar de keystore veilig buiten GitHub en voeg deze niet toe aan de repository. De workflow herstelt hem voor elke build. Bij lokaal bouwen moet dezelfde sleutel worden gebruikt als voor GitHub. Debug-ondertekening is alleen voor ontwikkeling, niet voor Play Store-distributie. Verwijder een geïnstalleerde versie niet zomaar: dat wist doorgaans de lokale gegevens. Back-up/herstel volgt in B07.

## Wat werkt in de broncode

- Vier navigatietabs, dashboard en placeholders voor latere modules.
- Witte tekst in donkere modus, donkere tekst in lichte modus, thema onthouden.
- Eén lokaal startprofiel met naam, bewaard in IndexedDB.
- 27 objectstores als uitbreidbaar schema (de meeste zijn nog leeg).
- APK bevat alle webbestanden; WebViewAssetLoader biedt een vaste interne HTTPS-origin zonder externe website. Geen INTERNET-permissie.
- Ook als browser-PWA te testen: `cd app/src/main/assets/www` en `python -m http.server 8000`; open `http://localhost:8000`. Browser en APK hebben afzonderlijke databases. Service worker is alleen voor de browserversie.

## Acceptatietest op Android

- Installeer B01, zet vliegtuigmodus aan, start de app en open alle vier tabs.
- Open Profiel, vul een testnaam in, sla op en controleer Home.
- Wissel naar lichte modus en daarna terug naar donker; controleer leesbaarheid van alle labels en invoervelden.
- Sluit app volledig, start opnieuw, controleer naam en thema.
- Controleer de terugknop: vanuit een ander hoofdmenu naar Home, vanuit Home de app verlaten.
- Bij latere builds: behoud applicationId `nl.roadtok9.app`, interne origin en ondertekening, verhoog versionCode en test migraties. Geen bestaande database wissen.

## Status / beperkingen

De JavaScript-syntaxis is gecontroleerd. De browser-smoketest is meegeleverd (`tests/smoke.py`, vereist Python Playwright en Chromium), maar kon in de bouwomgeving niet draaien doordat localhost-navigatie door het browserbeleid werd geblokkeerd. Geen Android SDK/Gradle beschikbaar in deze omgeving: APK is niet gecompileerd of op een toestel getest. Het definitieve logo 6 moet nog als echt app-icoon geïntegreerd worden; huidige icoon is tijdelijk. B01 bevat geen echte hondenprofielen, oefeningen, lesstof, trainingsmedia, back-ups of harde toegangsbeveiliging. B02 voegt trainer- en hondenprofielen toe; de overige functionaliteit volgt het PvE. Test voorlopig uitsluitend met testgegevens.
