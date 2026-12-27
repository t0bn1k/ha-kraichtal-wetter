# Kraichtal Wetter — HACS-Integration

## Repo-Übersicht

Home-Assistant-Custom-Integration für die Kraichtal-Wetter-API. Kein Build-System. Tests unter `tests/` (pytest), Linter ist ruff — beides läuft in der CI, siehe „Tests“.

## Domain & Manifest

- Domain: `kraichtal_wetter` · HA-Minimum: `2026.3` · `iot_class: cloud_polling`
- Das Minimum steht in `hacs.json` (`homeassistant`) und wird in der CI getestet (`requirements_test_min.txt`). Nur beide zusammen ändern.
- Plattformen: `sensor`, `weather`
- Keine externen Abhängigkeiten (`requirements: []`)
- **Kategorie:** `categories: ["weather_alerts"]` (seit 0.13.2). Der Marketplace-Katalog übernimmt sie in seine Daten. Bewusst die Kategorie allein, nicht `weather_alerts.forecasts`: Die [Kategorie-Doku](https://contributors.home-assistant.io/core/integrations/categories/) nennt für Wetterstationen ausdrücklich „Weather & alerts on its own“, und wer mehr als eine Unterkategorie abdeckt (hier Messung und Vorhersage), nimmt die Kategorie. hassfest kennt das Feld für Custom-Integrationen erst ab 2026.11 (core#187008); mit 2026.10.3 schlug es noch fehl.

## Die API ist die Referenz — vorab prüfen

**Bevor du etwas hinzufügst oder änderst, das API-Daten betrifft, prüfe es gegen die API-Dokumentation** — nicht gegen das Dashboard, den Augenschein eines Symbols oder eine Vermutung darüber, was ein Feld wohl bedeutet.

- Offizielle Doku: <https://kraichtal-wetter.de/dashboard/api-doku.html>
- Was die Integration davon nutzt, bewusst nicht nutzt und was die API für Erweiterungen hergibt: [`docs/API.md`](docs/API.md).
- Reihenfolge, Stand und Entscheidungen der geplanten Arbeiten: [`Plan.md`](Plan.md).

Das ist keine Formalie, sondern zweimal aus Schaden gelernt:

- Die Icon-Zuordnung wurde einmal aus den SVG-Zeichnungen des Dashboards abgeleitet. Das ergab plausible, aber falsche Werte — `storm` zeichnet nur einen Blitz, ist laut Doku aber das *schwache Gewitter* und führt Regen. Aus einem Symbol lässt sich die Semantik nicht ablesen.
- `rain_today` klingt nach Tagessumme und wurde bis 0.6.x als `total_increasing` geführt. Laut Doku ist es eine *Prognose*; die gemessene Tagessumme heißt schlicht `rain`. Jede Korrektur der Prognose nach unten galt als Zählerreset, die Langzeitstatistik war damit wertlos. Aus einem Feldnamen lässt sich die Semantik genauso wenig ablesen.

Wenn eine neue Funktion eine bisher ungenutzte Sektion braucht, gehört sie in `REQUESTED_SECTIONS` (`coordinator.py`) — ohne das kommt sie schlicht nicht in der Antwort an.

## Wichtige Konventionen

- **API-Key-Feldname**: `key` (nicht `api_key`). Rückwärtskompatibel: `async_setup_entry` in `__init__.py` akzeptiert auch `api_key` / `apikey` aus alten Installationen.
- **API-URL** ist in `const.py` hardcodiert — Nutzer geben nur den Key an.
- **Entity-Namen kommen aus `translations/`**, nicht aus `name=` im Code: `SENSOR_TYPES` setzt `translation_key`, die Namen stehen unter `entity.sensor.<translation_key>.name`.
- **Entity-IDs entstehen aus dem Namen in der Sprache der Instanz, plus Bereich und Gerät.** Am HA-Quellcode geprüft (2026.9): `entity_platform.async_load_translations()` nimmt `hass.config.language`, sofern sie in `generated/languages.py → NATIVE_ENTITY_IDS` steht — `de` steht dort. Die Registry setzt die ID dann aus `(AREA, DEVICE, ENTITY)` zusammen. Auf einer deutschen Instanz mit Gerät im Bereich „Garten" wird aus „Station heute Wind max" also `sensor.garten_kraichtal_wetter_station_heute_wind_max`.
  - **Damit ist `de.json` ID-relevant**, nicht `en.json`. Die frühere Notiz hier behauptete das Gegenteil („sprachunabhängig aus `en.json`") — das stimmt für aktuelle HA-Versionen nicht mehr. Einen deutschen Anzeigenamen zu ändern verschiebt also die Entity-ID neuer Installationen; Bestandsinstallationen behalten ihre.
  - Seit 0.10.0 sind die IDs überall deutsch (`sensor.kraichtal_wetter_aussentemperatur`). Die englischen IDs aus 0.5.0 beruhten auf der falschen Annahme oben.
- **Entity-ID-Migration**: `_LEGACY_SENSOR_OBJECT_IDS` in `__init__.py` listet nur die IDs **früherer** Versionen (englisch aus 0.5.0, deutsch von davor). Die neue ID steht dort bewusst nicht: Sie kommt aus `registry.async_regenerate_entity_id()`, also von HA selbst — in der Sprache der Instanz und im Entity-ID-Format, das der Nutzer seit HA 2026.8 einstellen kann (Bereich, Etage, Gerät, Entität). Verfügbar ist die Funktion seit 2026.3, passt also zu unserem Minimum.
  - Läuft **einmalig**: `async_migrate_entry` merkt den Eintrag über die Config-Entry-Version vor (`VERSION = 2` im Config-Flow), umbenannt wird am Ende von `async_setup_entry` — erst dann kennt die Registry die aktuellen Namen, aus denen die IDs gebildet werden. Selbst vergebene IDs bleiben unberührt, weil nur die gelisteten Alt-IDs angefasst werden.
  - Die Liste ist ein historischer Einmal-Fix: **Neue Sensoren gehören dort nicht hinein**, die benennt HA von sich aus richtig.
- **Messung vs. Prognose**: `rain` ist die *gemessene* Tagessumme (`total_increasing`). `rain_today`, `tmax_today` und `tmin_today` sind *Prognosen* für die restlichen Stunden des Tages und tragen deshalb keine State-Class — Home Assistant schließt Vorhersagen ausdrücklich von `measurement` aus. **Vom API-Betreiber bestätigt (17.09.2026)**, inklusive Mechanismus und der ausdrücklichen Aussage, dass die drei Werte nicht in die Langzeitstatistik gehören. Im Deutschen heißen gemessene Tageswerte „Station heute …", Prognosen „Prognose Resttag …". Die Tagesvorhersage aus `days` (ganzer Kalendertag) heißt „Prognose heute …" bzw. „Prognose morgen …" und trägt ebenfalls keine State-Class. Details in `docs/API.md`.
- **Außentemperatur nur gemessen** (seit 0.14.0): Bei `temp_source: forecast` meldet der Sensor `None` (`source_field` in der Beschreibung), damit der Ersatzwert nicht in die Statistik gelangt. Die Wetter-Entität zeigt ihn weiter.
- **Attribute**: Weitere API-Felder hängen über `attributes` in `KraichtalWetterSensorEntityDescription` am Sensor — Paare aus Attributname und API-Feld (Dot-Notation wie bei `key`). `None` wird ausgelassen. Name und Werte werden unter `entity.sensor.<translation_key>.state_attributes` übersetzt, in allen drei JSON-Dateien.
- **Sensoren** nutzen Dot-Notation in `sensor.py` um verschachtelte API-Felder aufzulösen (z.B. `station_today.tmax` → `data["current"]["station_today"]["tmax"]`). Gesucht wird in `section` (Standard `current`); Zahlen sind Array-Indizes, `section="days"` + `1.tmin` ist `days[1]["tmin"]`. Außerhalb von `current` steht die Sektion in der unique_id (`kraichtal_wetter_days.1.tmin`), in `current` bleibt sie bewusst weg — sonst änderten sich die unique_ids aller Bestandssensoren.
- **Forecast-Datum** wird aus `meta.generated` + Tages-Index berechnet (API liefert kein `date` pro Tag); Umrechnung über `dt_util.start_of_local_day()` pro Tag, damit DST-Wechsel korrekt bleiben.
- **Forecast-Caching**: `async_forecast_daily()` und `async_forecast_hourly()` cachen, `_handle_coordinator_update()` invalidiert beide. Nicht `async_update()` verwenden — `CoordinatorEntity` setzt `should_poll = False`, die Methode würde nie aufgerufen. Dort steht auch der Push an `async_update_listeners()`: Ohne ihn bleibt die Vorhersage in einem offenen Dashboard auf dem Stand vom Öffnen, denn der geschriebene Zustand erreicht die Forecast-Abonnenten nicht.
- **Stundenvorhersage**: Die Einträge in `hours` tragen nur eine Beschriftung („Jetzt", „15:00"), kein Datum. `_hourly_datetimes()` verankert die Reihe an der ersten beschrifteten Stunde und zählt in UTC weiter (Zeitumstellung), `API_TIME_ZONE` ist fest `Europe/Berlin` — die API rechnet in dieser Zone, unabhängig von der Zeitzone der Instanz. Herleitung in `docs/API.md`.
  - **Zeitumstellung, vom Betreiber bestätigt (17.09.2026):** 24 feste Slots pro Kalendertag. Im Oktober gibt es **genau ein** `"02:00"` (zwei Instanzen werden gemittelt), im März fehlt `"02:00"` ganz. Die Reihe ist in diesen zwei Nächten nicht garantiert lückenlos; der Code fängt das ab, weil bei einem Widerspruch die Beschriftung gilt. **Nicht neu herleiten** — nachgerechnet, dokumentiert, erledigt.
  - **Ein Feld `time` je Eintrag wird bewusst nicht genutzt** (verworfen 24.09.2026). Der Betreiber hat es angekündigt, aber die Rückrechnung ist bestätigt und reicht; `time` würde nur in den zwei Umstellungsnächten etwas ändern. Auch `current.obs_time` ersetzt es nicht — das ist die Uhrzeit der letzten *Messung*, nicht der Vorhersagestunden. Begründung in `Plan.md`, Punkt 9.
- **ICON_MAP** in `weather.py` übersetzt API-Icon-Namen in HA-Wetterbedingungen. Nur Werte aus `ATTR_CONDITION_*` sind gültig; unbekannte Icons ergeben bewusst `None` statt einer falschen Bedingung. Die Tabelle deckt alle 19 dokumentierten Codes ab und ist gegen die Doku bestätigt — **nicht aus Icons neu herleiten** (siehe oben).
- **Auth-Fehler**: 401/403 → `ConfigEntryAuthFailed` (startet Reauth), alles andere → `UpdateFailed`. Setzt voraus, dass der Coordinator mit `config_entry=entry` erzeugt wird.
- **Key-Prüfung in den Flows**: Einrichtung, Reauth und Reconfigure rufen `_async_validate_key()` (`config_flow.py`) auf und zeigen `invalid_auth` / `cannot_connect` / `unknown` am Formular, statt einen falschen Key zu speichern. Sie nutzt `async_get_data()`, nicht `async_update()` — Letzteres loggt „starting reauth", was während der Eingabe falsch wäre. Reauth und Reconfigure teilen sich `_async_step_new_key()`; der gespeicherte Key wird dort nie vorbelegt, sonst ginge er an den Browser.
- **Logging bei Ausfällen**: Der Client loggt Abruffehler nur auf `debug`. Der `DataUpdateCoordinator` meldet das `UpdateFailed` selbst — einmal beim Ausfall, einmal bei der Erholung. Ein eigenes `error` hier stünde bei jedem Abruf im Log. Ausnahme: die Warnung vor dem Reauth bei 401/403.
- **Sektionen**: `REQUESTED_SECTIONS` in `coordinator.py` grenzt den Abruf auf `current,days,hours` ein — ohne `section` liefert die API alle elf. `meta` kommt immer mit und darf nicht angefordert werden.
- **Fehlertexte sichtbar machen**: Der Sensor **API-Status** (`EntityCategory.DIAGNOSTIC`) zeigt den letzten Fehler am Gerät. Er überschreibt `available` bewusst mit `True` — sonst wäre er genau dann nicht sichtbar, wenn er gebraucht wird.
- **API-Key gehört in den `X-API-Key`-Header, nie in die URL.** `aiohttp.ClientResponseError` bettet die Request-URL in seine String-Repräsentation ein — ein Key im Query-String erreicht darüber jedes Log. `_split_api_key()` in `coordinator.py` zieht einen in der URL konfigurierten Key heraus und bereinigt die URL; kein Codepfad darf ihn zurückschreiben. Zusätzlich als zweite Ebene: nur Status/`err.message` loggen, `from None` statt `from err`.
- **Auth-Semantik der API**: 401 = Key fehlt, 403 = Key ungültig (beides verifiziert). Beide in `AUTH_ERROR_STATUSES`.
- **`scan_interval`**: Default 300 s, **Minimum 300 s** (`MIN_SCAN_INTERVAL`). Die API cached serverseitig fünf Minuten — häufiger abzufragen liefert dieselbe Antwort. Beide Flows lehnen kleinere Werte ab; `async_setup_entry` hebt zusätzlich Bestandseinträge an, die das Schema nie wieder sieht.
  - **Gespeichert an zwei Stellen:** Die Einrichtung legt den Wert in `entry.data` ab, der Options-Flow in `entry.options`. Gelesen wird `options` → `data` → Default, in `async_setup_entry` wie im Options-Flow. Bis 0.12.0 las das Setup nur `options`, ein bei der Einrichtung gewählter Wert blieb wirkungslos.
  - **Der Options-Flow ist `OptionsFlowWithReload`**: Das Intervall wird nur in `async_setup_entry` gelesen, ohne Neuladen gälte ein neuer Wert erst nach einem Neustart.
- **Laufzeitdaten**: `entry.runtime_data` ist der Coordinator (seit 0.12.3; vorher `hass.data[DOMAIN][entry.entry_id]`). Der Typ `KraichtalWetterConfigEntry` steht in `__init__.py`. `hass.data` nutzt nur noch die ID-Migration (`_PENDING_ID_MIGRATION`), weil sie vor dem Setup läuft.
- **Geräte-Link**: `configuration_url` ist fest die Webseite (`WEBSITE_URL`), gebaut in `entity.py → device_info()`. Nie die gespeicherte `api_url`: Im Browser gibt die nur 401, und bei Einträgen von vor 0.4.4 steckt der Key darin — er landete so bis 0.12.2 in der Geräte-Registry.
- **UI-Sprache**: Deutsch. `strings.json` ist nur Quelle — zur Laufzeit lädt HA `translations/de.json` / `translations/en.json`; beide müssen mitgepflegt werden.

## CI / Release

- `.github/workflows/release.yml` — Tag `v*.*.*` erzeugt GitHub Release mit automatisch extrahiertem Changelog-Eintrag. Bricht ab, wenn `manifest.json` eine andere Version trägt als der Tag oder der CHANGELOG-Eintrag fehlt. `ncipollo/release-action` ist auf einen Commit festgelegt, weil der Job Schreibrechte hat; Dependabot hebt ihn an.
- `.github/workflows/validate.yml` — HACS-Action und Hassfest (Push auf `main`, PR, nächtlich). Voraussetzung für den HACS-Standardkatalog (aufgenommen am 19.10.2026) — wer dort rot wird, riskiert die Aufnahme. Die HACS-Prüfung wiederholt sich nach einem Fehlschlag einmal (seit 27.12.2026): Die Action lädt `hacs.json` von `raw.githubusercontent.com` und meldet einen gescheiterten Download als „invalid 'hacs.json' file“. Rot heißt also: zweimal gescheitert. Wird [hacs/integration#5741](https://github.com/hacs/integration/pull/5741) übernommen, kann die Wiederholung vermutlich raus.
- `.github/workflows/tests.yml` — ruff und pytest gegen den Pin, dazu pytest gegen die Mindestversion aus `hacs.json` (Push auf `main`, PR). Push ist auf `main` beschränkt, weil Branches ihren Lauf über den PR bekommen — sonst liefe jeder PR-Commit doppelt.
- `.github/workflows/tests-latest.yml` — pytest wöchentlich (und auf Zuruf) gegen die neueste Plugin-Version, siehe „Tests → Versionen". Bewusst ein eigener Workflow: Rot heißt dort „nächste HA-Version bricht etwas", rot bei „Tests" heißt immer „`main` ist kaputt".
- `.github/dependabot.yml` — nur GitHub Actions, wöchentlich, kein Auto-Merge. `requirements_test.txt` bleibt bewusst Handarbeit: Das Plugin veröffentlicht auch Versionen, die HA-Betas pinnen (0.13.358–0.13.362 = 2026.9.0b0–b6), und Dependabot würde den Test-Pin in einer Betawoche auf eine Beta heben.
- `.github/ISSUE_TEMPLATE/` — Issue-Forms für Fehlerberichte und Funktionswünsche, mit Verweis auf den Diagnose-Sensor **API-Status** bzw. `docs/API.md`.

Beim Release: `manifest.json` (`version`) und der CHANGELOG-Eintrag müssen zur Tag-Version passen, sonst bricht `release.yml` ab, bevor ein Release entsteht.

### Release mit dem Skill `/release`

*Seit 2026-11-23 läuft ein Release über den persönlichen Skill `/release`; er liest diesen Abschnitt („CI / Release“).*

- **Konto:** `t0bn1k`, Repository `t0bn1k/ha-kraichtal-wetter`. `gh` mit `GH_TOKEN=$(gh auth token -u t0bn1k)`. Git **nicht** über
  den Schlüsselbund (der liefert `cgksmedia`, Push → `403`), sondern je Aufruf:
  `git -c credential.helper= -c 'credential.helper=!f() { test "$1" = get || exit 0; echo username=t0bn1k; echo "password=$(gh auth token -u t0bn1k)"; }; f' push …`.
- **Zweig und Betreff:** `release/x.y.z`, Commit `release: x.y.z – <Titel>`, PR mit demselben Titel. **Merge-Commit** (kein
  Squash), nach grünen Prüfungen (Tests, Validate).
- **Prüfen vor dem PR:** `ruff` und `pytest` wie in `tests.yml`.
- **Danach meldet der Agent:** Link aufs Release. Hochladen muss niemand; HACS bzw. der Marketplace zeigen das Update nach
  bis zu ~10 Stunden (siehe „Marketplace ab HA 2026.11“).
- **Nach der Auslieferung:** nichts Festes.

### Wo die Version überall steht

Alles im Release-PR, **schon im Endstand** — nach dem Merge bleibt nur der Tag:

1. `custom_components/kraichtal_wetter/manifest.json` → `"version"`
2. `CHANGELOG.md` → neuer Eintrag `## [x.y.z] - JJJJ-MM-TT` ganz oben (Format genau so, `release.yml` sucht danach)
3. `Plan.md` → Kopfzeile `Stand: TT.MM.JJJJ · veröffentlicht: x.y.z`, Tabellenzeile des Vorhabens auf „veröffentlicht" mit `x.y.z` in der Spalte Release, im Abschnitt die Checkbox bereits abgehakt: `- [x] Release x.y.z (TT.MM.JJJJ)`
4. `README.md` → Upgrade-Hinweis „Upgrade auf x.y.z …" **nur**, wenn Nutzer nach dem Update etwas tun oder wissen müssen — nicht bei jedem Release

Nach dem Merge:

5. Annotierter Tag auf den Merge-Commit: `git tag -a vx.y.z -m "vx.y.z: <Titel>"`, dann pushen — `release.yml` baut das Release

Das Datum in CHANGELOG und `Plan.md` ist das geplante Release-Datum. Bisher wurde immer am selben Tag gemergt und getaggt. Verschiebt sich der Tag, beide Daten vorher im PR anpassen — oder, falls schon gemergt, mit einem kleinen Nachtrag. Schlägt `release.yml` fehl, steht im Plan „veröffentlicht" ohne Release: dann Fehler beheben und neu taggen, nicht den Plan zurückdrehen.

### Changelog mit Icons

Seit 0.8.0 tragen die Abschnittsüberschriften ein festes Icon, jeder Eintrag zusätzlich ein thematisches. Ältere Einträge bleiben, wie sie sind. Die Extraktion in `release.yml` sucht nur `## [Version]` und ist davon nicht betroffen.

| Abschnitt | Icon |
| --- | --- |
| Hinzugefügt | ✨ |
| Behoben | 🐛 |
| Geändert | 🔧 |
| Entfernt | 🗑️ |
| Dokumentation | 📝 |
| Sicherheit | 🔒 |
| Nach dem Update zu tun | ⚠️ |
| Getestet / Bestätigt | ✅ |
| Bekannt | ℹ️ |

Muss man nach dem Update etwas tun, steht „⚠️ Nach dem Update zu tun“ **als erster Abschnitt** des Eintrags: Der Marketplace zeigt den Release-Text im Update-Eintrag, und dort soll das zuerst zu lesen sein (siehe „Marketplace ab HA 2026.11“).

Thematisch zum Beispiel: 🌡️ Temperatur · 🌧️ Niederschlag · 💨 Wind · 🌬️ Böen · 🚨 DWD-Warnungen · 🕒 Zeit · 🌐 Übersetzung · 📝 Doku · 🧪 Tests.

### Badges

Seit dem 09.10.2026 trägt der README-Kopf nur noch drei Badges (seit dem 24.10.2026 vier, siehe „Installations-Badge“): **HACS Default** (bis 19.10.2026 „HACS Custom“; verlinkt auf den Katalog `hacs/default`, den auch der Marketplace liest — nicht auf `hacs/integration`, das ab 2026.11 abgelöst ist), **Release** und **Tests** (`tests.yml`). Bewusst entfernt, weil sie Nutzern nichts sagen: Sterne, Lizenz (steht im Fuß), Validate (deckt sich für Leser mit Tests) und der Badge „Entwickelt mit Claude Code“. Die Selbstauskunft dazu steht weiter im README, als Textzeile im Fuß, passend zu den `Co-Authored-By`-Zeilen in den Commits.

Stil seit dem 19.10.2026 einheitlich `style=flat`, der Standard von shields.io (vorher `for-the-badge`). Neue Badges im selben Stil anlegen, sonst passen sie nicht zueinander.

### Installations-Badge

Der Installations-Badge liest `https://analytics.home-assistant.io/custom_integrations.json` unter `$.kraichtal_wetter.total`. Die Liste erfasst Integrationen, die auf Instanzen mit Analytics-Opt-in laufen, praktisch also erst nach Aufnahme in den HACS-Standardkatalog. Fehlt die Domain dort, zeigt der Badge grau „no result"; sobald sie auftaucht, springt er ohne weiteres Zutun auf eine Zahl um.

**Vom 07.10. bis 24.10.2026 stand er im README auskommentiert**, weil „no result" wie ein Defekt wirkt. Die Aufnahme in den Katalog (19.10.2026) allein reichte nicht, am Tag der Aufnahme fehlte die Domain noch in der Datei. Seit dem 24.10.2026 steht sie dort (anfangs mit 1 Installation), der Badge ist eingeschaltet.

Die Zahl sind gemeldete **aktive Installationen**, keine Downloads — daher das Label „Installationen".

Ein GitHub-Downloadzähler (`img.shields.io/github/downloads/.../total`) hilft nicht: Er zählt nur hochgeladene Release-Assets, und unsere Releases tragen keine. Das ließe sich nur mit `zip_release` in `hacs.json` plus einem Zip-Asset in `release.yml` ändern — was den Installationsweg umstellt und deshalb nicht gemacht wurde.

### Marketplace ab HA 2026.11

Mit Home Assistant 2026.11 ersetzt der eingebaute **Marketplace** (`Einstellungen → Marketplace`) HACS. Er liest denselben Katalog (`hacs/default`) und dieselbe `hacs.json`, unsere Aufnahme gilt also weiter; bestehende HACS-Installationen werden automatisch übernommen. Entwicklerdoku: <https://contributors.home-assistant.io/marketplace/>. Was er verlangt und wie wir es erfüllen (geprüft 19.10.2026):

- **Version = Tag des neuesten veröffentlichten GitHub-Releases**, ein bloßer Tag reicht nicht. `manifest.json` → `version` muss dazu passen, ohne `version` verweigert er die Installation. Beides sichert der Release-Ablauf oben.
- **`homeassistant` in `hacs.json`** wird je Release ausgewertet: Instanzen unterhalb des Minimums bekommen ältere, passende Releases angeboten. Alte Releases deshalb nicht löschen.
- **Release-Notes** zeigt der Marketplace im Update-Eintrag, und zwar den Text des GitHub-Releases — bei uns der extrahierte CHANGELOG-Eintrag (bestätigt 04.11.2026 mit 0.13.2, Icons und Markdown werden dargestellt). Deshalb steht „⚠️ Nach dem Update zu tun“ künftig **als erster Abschnitt** eines Eintrags.
- **`strings.json`** nutzen Custom-Integrationen laut Marketplace-Doku nicht, hassfest validiert sie aber weiterhin, wenn sie existiert (`script/hassfest/translations.py`). Sie bleibt deshalb vorerst; maßgeblich zur Laufzeit sind `translations/`, mit vollständiger `en.json`.
- **`country`** wird vom Marketplace ignoriert, schadet nicht.
- **Zeitverzug:** Die Katalogdaten entstehen alle 4 Stunden, der Marketplace liest sie alle 6 Stunden — ein Release erreicht Nutzer also mit bis zu ~10 Stunden Verspätung.
- **README:** Entgegen der Doku zeigt der Marketplace sie doch (geprüft 04.11.2026): oben die **GitHub-Repo-Beschreibung**, darunter die **README des installierten Tags** — wie bisher HACS, siehe nächster Abschnitt. Die Repo-Beschreibung (`gh repo edit --description`) ist damit Teil der Anzeige und muss aktuell bleiben.
- Der My-Button `hacs_repository` im README öffnet laut Doku das Repo im Marketplace — bleibt, weil er für beide Wege funktioniert.

### README in HACS und Marketplace

Gilt für HACS bis HA 2026.10 und genauso für den Marketplace ab 2026.11 (dort am 04.11.2026 bestätigt: README von 0.13.1 ohne den später ergänzten Installations-Badge). Die HACS-Oberfläche zeigt **nicht** die README von `main`. `HacsRepository.get_documentation()` (`custom_components/hacs/repositories/base.py`) setzt bei einer installierten Integration `target_version = installed_version` und lädt `https://raw.githubusercontent.com/<repo>/<tag>/README.md`. README-Änderungen werden dort also erst mit dem **nächsten Release** sichtbar — „Update information" in HACS hilft nicht, weil der Tag derselbe bleibt.

Alle Links im README deshalb **absolut** halten. Relative Ziele wie `](LICENSE)` lösen sich in HACS gegen die Home-Assistant-URL auf und gehen ins Leere; beim Lizenz-Badge blieb außerdem das Bild leer, solange sein Linkziel relativ war.

Bilder genauso: `https://raw.githubusercontent.com/t0bn1k/ha-kraichtal-wetter/main/docs/images/…`. Sie zeigen auf `main`, nicht auf einen Tag, und gelten damit auch für ältere installierte Versionen. Ein Bild deshalb nicht umbenennen oder löschen, solange eine veröffentlichte README darauf zeigt.

### Aufbau der README

Die README ist für **Anwender**: was die Integration kann, API-Key, Installation, Beispielkarten, Hilfe. Alles Weitere gehört nach `docs/` — Entitätentabelle, Attribute, Grenzen der Datenquelle nach `docs/ENTITAETEN.md`, API-Details nach `docs/API.md`. Upgrade-Hinweise für ältere Versionen stehen im CHANGELOG (Abschnitt „Nach dem Update zu tun“); in die README kommt ein solcher Hinweis nur für das aktuelle Release und fliegt mit dem nächsten wieder raus.

Die **Kartenbilder** in `docs/images/karte-*.png` sind keine Screenshots, sondern HTML-Nachbauten der HA-Karten, gerendert mit Chrome headless aus den Werten in `tests/fixtures/response.json`. Sie zeigen nur, was die Karte mit diesen Daten tatsächlich anzeigt — z. B. Niederschlag in der Vorhersage erst ab einem Wert über 0, wie im HA-Frontend. Ändert sich eine Beispielkarte im README, das Bild mitziehen oder durch einen echten Screenshot ersetzen.

## Prüfung

*Für den persönlichen Agenten `pruefer` (seit 2026-11-23): Pflichtpunkte zusätzlich zu seinen allgemeinen Prüfungen. Die
Begründungen stehen in den Abschnitten oben.*

- **API-Semantik aus der Doku:** Jede Deutung eines API-Feldes ist gegen `docs/API.md` bzw. die API-Dokumentation belegt,
  nicht aus Feldnamen oder Symbolen erraten (Abschnitt „Die API ist die Referenz“); dazu ein Test, der sie festhält.
- **Der Key bleibt geheim:** nur im Header `X-API-Key`, nie in URL, Log, Diagnose oder `configuration_url`; Diagnose-
  und Fehlertexte redigiert.
- **Entity-IDs:** Ein geänderter deutscher Name in `translations/de.json` verschiebt die Entity-ID – das ist ein Bruch für
  Nutzer und braucht „⚠️ Nach dem Update zu tun“. Neue Sensoren nicht in `_LEGACY_SENSOR_OBJECT_IDS`.
- **Übersetzungen:** `de.json` und `en.json` beide mitgepflegt; Namen über `translation_key`, nicht `name=`.
- **Messung vs. Prognose:** Prognosen ohne State-Class; Einheiten und Geräteklassen über HA-Enums.
- **Ausfälle:** 401/403 → `ConfigEntryAuthFailed`, sonst `UpdateFailed`; Client loggt Abruffehler nur auf `debug`;
  `scan_interval` nicht unter 300 s.
- **Mindestversion:** `hacs.json` (`homeassistant`) und `requirements_test_min.txt` nur zusammen ändern.
- **HACS/Marketplace:** README-Links und -Bilder absolut, Bilder nicht umbenennen oder löschen, solange eine
  veröffentlichte README darauf zeigt; `hacs.json` und `manifest.json` gültig (Validate-Workflow).
- **Stil:** wie im Abschnitt „Stil (im Code)“; `ruff` und `pytest` grün; neue Funktion → neuer Test.

## Kommunikation

*Für den persönlichen Agenten `kommunikation` (seit 2026-11-23).*

- **Konto:** `gh` mit `GH_TOKEN=$(gh auth token -u t0bn1k)`, Repository `t0bn1k/ha-kraichtal-wetter`. Gepostet wird nur nach
  dem OK des Nutzers.
- **Sprache:** in der Sprache des Meldenden (Deutsch oder Englisch), „du“ wie in der Home-Assistant-Community üblich.
- **Wertschätzend:** Eine Meldung zeigt eine Lücke der Integration, keinen Fehler des Nutzers. Bei Fehlerberichten nach dem
  Sensor **API-Status** und der Diagnose fragen (die Issue-Forms verweisen darauf), nie nach dem API-Key.
- **Inhalt:** Version, ob ein Update nötig ist und was danach zu tun ist; der Hinweis, dass HACS bzw. der Marketplace ein
  neues Release mit bis zu ~10 Stunden Verzug anzeigt.
- **Zur API selbst** (Felder, Ausfälle, Bedeutung) nichts zusagen, was nur der Betreiber entscheiden kann – stattdessen
  sagen, dass wir nachfragen.

## Verzeichnisstruktur

```
custom_components/kraichtal_wetter/
├── __init__.py          # async_setup_entry, Coordinator-Init
├── config_flow.py       # Config-Flow, Reauth, Options
├── const.py             # DOMAIN, Konstanten
├── coordinator.py       # KraichtalWetterClient (HTTP)
├── diagnostics.py       # Diagnose-Download am Config-Entry, Key redigiert
├── entity.py            # device_info() — das eine Gerät aller Entitäten
├── sensor.py            # 28 Sensoren (Messwerte, Prognosen), Letzte Messung + Diagnose-Sensor API-Status
├── weather.py           # WeatherEntity + Forecast
├── icons.json           # Icons der Sensoren, je translation_key
├── strings.json         # Quelle der UI-Texte (nicht zur Laufzeit geladen)
├── translations/        # de.json + en.json — das lädt HA tatsächlich
└── brand/               # 4 Brand-Icons (icon + @2x + dark_*), lokale Auslieferung seit HA 2026.3
hacs.json                # HACS-Metadaten
docs/API.md              # Was die Integration von der API nutzt — und was die API sonst hergibt
docs/ENTITAETEN.md       # Alle Entitäten, Attribute, Grenzen der Datenquelle (aus der README ausgelagert)
docs/images/             # Kartenbilder für die README
Plan.md                  # Umsetzungsplan: Reihenfolge, Stand, Entscheidungen
lovelace/                # Beispiel-Dashboards
tests/                   # pytest-Suite, fixtures/response.json ist eine echte API-Antwort
requirements_test.txt    # Test-Abhängigkeiten, pinnt damit auch die HA-Version
requirements_test_min.txt  # dasselbe für die Mindestversion aus hacs.json
pytest.ini               # asyncio-Modus, Testpfad
```

## Tests

```sh
python3.14 -m venv .venv && .venv/bin/pip install -r requirements_test.txt
.venv/bin/ruff check . && .venv/bin/pytest
```

- **Harness:** `pytest-homeassistant-custom-component` startet einen echten HA-Core je Test. Netzwerk ist gesperrt (`pytest-socket`); die API wird über `aioclient_mock` beantwortet, nicht über gepatchte Methoden — so laufen Header, URL und Fehlerpfade wie in echt.
- **Versionen:** Jede Plugin-Version passt zu genau einer HA-Version (0.13.375 = 2026.10.4). In `requirements_test.txt` beide zusammen anheben. `tests-latest.yml` prüft wöchentlich gegen die neueste Plugin-Version — **das kann auch eine HA-Beta sein**, die Zusammenfassung des Laufs nennt die getestete Version. Rot dort heißt: Die nächste HA-Version bricht etwas, `main` ist nicht kaputt. Zum Anheben des Pins nur eine Plugin-Version nehmen, die eine finale HA-Version pinnt (`pip show homeassistant` oder die `requires_dist` auf PyPI). Verlangt die neueste Version ein neueres Python, schlägt schon die Installation fehl, statt still eine ältere zu nehmen — dann `python-version` in beiden Test-Workflows anheben.
- **`habluetooth<10` (seit 22.12.2026):** steht in beiden Requirements-Dateien. habluetooth 10 hat `habluetooth.util.recover_adapter` entfernt, die autouse-Fixture `mock_bluetooth_adapters` des Plugins patcht genau das — jeder Test bricht im Setup ab. HA pinnt habluetooth zwar in `package_constraints.txt`, aber ein `pip install` des Plugins beachtet das nicht. Die Grenze kann raus, sobald [#263](https://github.com/MatthewFlamm/pytest-homeassistant-custom-component/issues/263) behoben ist und die Pins auf einer reparierten Plugin-Version stehen; der Latest-Lauf zeigt das nicht an.
- **Latest-Lauf mit HA-Pins (seit 27.12.2026):** `tests-latest.yml` installiert mit der `package_constraints.txt` der getesteten HA-Version, also mit denselben Paketversionen wie eine echte Installation. Vorher nahm pip von jeder Abhängigkeit die neueste, und habluetooth 10 ließ jeden Test im Setup scheitern – ein echter Bruch durch HA wäre darin untergegangen.
- **Mindestversion:** Der Job `pytest-minimum` testet gegen `requirements_test_min.txt` (0.13.317 = 2026.3.1; für 2026.3.0 gibt es kein Plugin-Release). Er hält das Versprechen aus `hacs.json` ein: HACS bietet die Integration jedem ab dieser Version an. Wird er rot, weil der Code etwas Neueres braucht, entweder den Code anpassen oder das Minimum in `hacs.json` und `requirements_test_min.txt` gemeinsam anheben — dann gehört es in den CHANGELOG, weil Nutzer älterer Versionen keine Updates mehr bekommen.
- **`custom_components` wird verdeckt:** Das Plugin bringt ein eigenes, reguläres `custom_components`-Paket mit, das unser Namespace-Paket überdeckt. `tests/conftest.py` hängt deshalb den Repo-Pfad an `custom_components.__path__`. Nicht entfernen, sonst findet kein Test die Integration.
- **Erwartungswerte zur Zeitumstellung** in `tests/test_hourly.py` sind die Tabellen aus `docs/API.md`, vom Betreiber bestätigt. Schlägt dort etwas fehl, zuerst die Doku prüfen, nicht den Test anpassen.
- **Die Tests sind gegen eingebaute Fehler geprüft (24.09.2026):** alle vier Fehler aus 0.12.0 und 15 gezielte Mutationen, von der Rückrechnung über die State-Classes bis zur Redaktion. Einzige überlebende Mutation: `async_migrate_entry` bei jeder Version — verhaltensgleich, weil HA die Funktion nur bei abweichender Version aufruft.
- **Neue Funktion → neuer Test.** Besonders bei allem, was API-Felder deutet: Der Test hält die Semantik aus der Doku fest, damit sie nicht wieder aus einem Feldnamen oder Symbol erraten wird.

## Stil (im Code)

- `from __future__ import annotations`
- **`homeassistant`-Importe als eigener Block**, durch eine Leerzeile von `voluptuous`/`aiohttp` getrennt — so macht es der HA-Core selbst. `.ruff.toml` im Wurzelverzeichnis hält das fest (`known-first-party = ["homeassistant"]`). Ohne diese Datei meldet ruff I001 für `config_flow.py` und `coordinator.py` und will die Leerzeile entfernen; **diesem Vorschlag nicht folgen**, er macht die beiden Dateien inkonsistent zu den übrigen vier.
- `voluptuous` + `cv` für Schemata
- `urllib.parse` für URL-Bau (kein String-Concatenation)
- `CoordinatorEntity` + `SensorEntityDescription`-Pattern
- Einheiten/Geräteklassen über HA-Enums (`UnitOfTemperature`, `SensorDeviceClass`, …), nicht als String-Literale

## Brand-Bilder

`brand/` enthält bewusst nur die 4 Icons: `icon.png` (256×256), `icon@2x.png` (512×512) und die beiden `dark_`-Varianten — exakt die Maße, die home-assistant/brands vorschreibt. Ein Logo existiert nicht; laut Spezifikation wird dann `icon.png` ausgeliefert, Dark-Varianten fallen auf die hellen zurück.

Die früheren `logo*.png` waren quadratische Kopien der Icons in 512/1024 px und verletzten die Logo-Vorgabe (Querformat, kürzeste Seite 128–256 px bzw. 256–512 px). Ein echtes Logo müsste diesen Maßen entsprechen — keine Icon-Kopie.

### Icon in HACS und Marketplace

**Im Marketplace (ab HA 2026.11) erscheint das Icon** aus `brand/`, auch vor der Installation (geprüft 04.11.2026). Am Repo ist nichts zu tun.

In HACS bis 2026.10 fehlte es: HACS lädt Icons fest von `https://brands.home-assistant.io/_/{domain}/icon.png`, und `home-assistant/brands` nimmt seit 2026.3 keine Custom-Integrationen mehr an (unser PR [#10964](https://github.com/home-assistant/brands/pull/10964) wurde automatisch geschlossen). Bekannt in hacs/integration [#5171](https://github.com/hacs/integration/issues/5171), [#5179](https://github.com/hacs/integration/issues/5179), [#5223](https://github.com/hacs/integration/issues/5223), [#5402](https://github.com/hacs/integration/issues/5402). **Nicht erneut untersuchen und keinen Brands-PR öffnen.**

Dokumentation im Root-`README.md` und in `docs/` pflegen; im Integrationsordner liegt bewusst keine zweite README mehr.
