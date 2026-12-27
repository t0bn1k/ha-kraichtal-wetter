# Plan

Stand: 27.12.2026 · veröffentlicht: 0.15.1 · API v1.5

Dieses Dokument hält **Reihenfolge, Stand und Entscheidungen** fest. Was die API liefert, steht in [`docs/API.md`](docs/API.md) — dort nachsehen, bevor ein Punkt umgesetzt wird (siehe `AGENTS.md`). Erledigtes abhaken und die Version dazuschreiben.

| # | Vorhaben | Stand | Release |
| --- | --- | --- | --- |
| 1 | Niederschlag und Prognose-Sensoren korrigieren | veröffentlicht | 0.7.0 |
| 2 | Kleines Paket: `days[].gust`, `temp_source`, `station_today` | veröffentlicht | 0.8.0 |
| 3 | DWD-Warnungen (`alerts`) | verworfen — dafür gibt es die DWD-Integration | – |
| 4 | Stündliche Vorhersage (`hours`) | veröffentlicht | 0.9.0 |
| 5 | Niederschlagsbilanz (`rain`) | verworfen — HA rechnet das selbst | – |
| 6 | Entity-IDs nach den Einstellungen des Nutzers | veröffentlicht | 0.10.0 |
| 7 | Diagnose-Download | veröffentlicht | 0.11.0 |
| 8 | Irreführende englische Namen | veröffentlicht | 0.12.0 |
| 9 | Zeitstempel `time` in `hours` nutzen | verworfen — Rückrechnung bestätigt und ausreichend | – |
| 10 | Fehler aus der Code-Durchsicht | veröffentlicht | 0.12.1 |
| 11 | Tests im Repo | veröffentlicht | 0.12.2 |
| 12 | GitHub-Hilfen: Issue-Vorlagen, Wochentest, Dependabot | erledigt — ohne Release | – |
| 13 | Test gegen die Mindestversion | erledigt — ohne Release | – |
| 14 | Geräte-Link, `runtime_data`, `PARALLEL_UPDATES` | veröffentlicht | 0.12.3 |
| 15 | Tagesvorhersage heute/morgen als Sensoren | veröffentlicht | 0.13.0 |
| 16 | README für Anwender, HACS-Standardkatalog | veröffentlicht | 0.13.1 |
| 17 | Vorbereitung auf den Marketplace (HA 2026.11) | veröffentlicht | 0.13.2 |
| 18 | Fehler aus der Durchsicht vom 22.12.2026 | veröffentlicht | 0.13.3 |
| 19 | Key-Verwaltung: Reconfigure, verdeckte Eingabe | veröffentlicht | 0.14.0 |
| 20 | Außentemperatur nur aus Messwerten, `icons.json` | veröffentlicht | 0.14.0 |
| 21 | Fehlerhafte API-Werte abfangen | veröffentlicht | 0.15.0 |
| 22 | Sensor „Letzte Messung“ | veröffentlicht | 0.15.0 |
| 23 | Diagnose: Key auch aus Texten der API-Antwort entfernen | veröffentlicht | 0.15.1 |
| – | ETag / `If-None-Match` | verworfen | – |

## 1. Niederschlag und Prognose-Sensoren korrigieren

**Befund:** Laut API-Doku ist `current.rain` die *gemessene* Tagessumme, `rain_today` eine *Prognose*. Die Integration hat beides vertauscht behandelt. `tmax_today` und `tmin_today` sind ebenfalls Prognosen, nicht Tagesaggregate.

**Belege:**
- Verlauf 05.09.2026: `rain` steigt in 0,2-mm-Schritten auf 3,4 mm und fällt um Mitternacht auf 0; `rain_today` springt 1,5 → 6,3 → 3,1 → 0,1 → 0. Am 07.09. zeigte `rain_today` 0,2 mm ohne Regen.
- Die `rain`-Sektion meldet für September 3,4 mm — genau die Messung vom 05.09.
- Langzeitstatistik von `rain_today` für den 05.09.: 9,5 mm (jeder Rückgang als Zählerreset gewertet).
- Antwort vom 11.09., 23:00: `today.temp` enthält nur noch 22 und 23 Uhr; deren Max/Min ergeben exakt `tmax_today` 13,5 und `tmin_today` 12,4. Gemessen waren 24,4 °C, `days[0]` sagte 24 °C voraus. Die `*_today`-Werte gelten also nur für die **verbleibenden** Stunden.

**Umsetzung:**
- [x] `rain` → `total_increasing`
- [x] `rain_today`, `tmax_today`, `tmin_today` → keine State-Class
- [x] Deutsche Namen: „Station heute Niederschlag", „Prognose Resttag Niederschlag/Tmax/Tmin"
- [x] README (Tabelle, Erklärung, Upgrade-Hinweis, Beispiel), Beispiel-Dashboard, `docs/API.md`, `AGENTS.md`, CHANGELOG
- [x] Release 0.7.0 (11.09.2026)
- [x] Alte Statistik der drei Prognose-Sensoren gelöscht (12.09.2026, `recorder/clear_statistics`); die Meldungen „state class removed" verschwinden erst nach `recorder/update_statistics_issues` oder dem nächsten Prüflauf
- [x] Beim API-Betreiber bestätigen lassen, dass die `*_today`-Werte nur die restlichen Stunden abdecken. **Bestätigt am 17.09.2026**: Die Werte sind Min/Max bzw. Summe über das Stundenarray des Tages, in dem vergangene Stunden auf `null` stehen und vor der Rechnung herausfallen — übrig bleiben die verbleibenden Prognosestunden. Der Betreiber bestätigt ausdrücklich, dass sie auf die Vorhersage-Seite gehören und nicht in die Langzeitstatistik, und schärft seine Doku nach. Details in [`docs/API.md`](docs/API.md).

**Entscheidungen:**
- *Keine* State-Class statt `measurement` — die HA-Entwicklerdoku schließt „a prediction of the future" ausdrücklich aus.
- Entity-IDs und englische Namen bleiben (siehe „Englische Namen" unten).
- 0.7.0 statt 0.6.3: sichtbare Änderung an Statistik und Anzeigenamen.
- In der eigenen Instanz nutzt keine Automation, kein Skript und kein Dashboard die betroffenen Sensoren (geprüft 11.09.2026).

## 2. Kleines Paket

Alles aus bereits angeforderten Sektionen, kein zusätzlicher Abruf. Formate an der Antwort vom 11.09.2026 bestätigt.

- [x] `days[].gust` → `native_wind_gust_speed` in der Tagesvorhersage. Die aktuelle Böe bleibt bewusst leer (`gust_max` ist das Tagesmaximum).
- [x] `current.temp_source` (`live` / `forecast`) → Attribut `source` am Sensor Außentemperatur
- [x] `station_today.wind_max` → neuer Sensor „Station heute Wind max" / „Station max wind today" → `sensor.kraichtal_wetter_station_max_wind_today`. State-Class wie die übrigen Station-Sensoren (`measurement`, Begründung in CHANGELOG 0.5.5).
- [x] `station_today.tmax_time`, `tmin_time`, `gust_time` → Attribut `time` an den jeweiligen Station-Sensoren (`"HH:MM"`, unverändert durchgereicht)
- [x] `station_today.gust_bft` → Attribut `beaufort` am Sensor „Station heute Böe"
- [x] Attribute über `attributes` in `KraichtalWetterSensorEntityDescription`, Übersetzungen unter `state_attributes`
- [x] Getestet gegen HA 2026.9.2 mit der Antwort vom 11.09.2026 (24 Prüfungen, Randfälle `null`/fehlend) und mit Hassfest lokal
- [x] Release 0.8.0 (11.09.2026)
- [x] In einer echten Instanz bestätigt (12.09.2026): Sensor liegt als `sensor.garten_kraichtal_wetter_station_heute_wind_max` an, die Attribute kommen an (`time: "15:22"`, `beaufort: 4`)

## 3. DWD-Warnungen (`alerts`) — verworfen (12.09.2026)

Dafür gibt es die mitgelieferte Integration **„Deutscher Wetterdienst (DWD) Weather Warnings"** (`dwd_weather_warnings`), und sie ist der API in jedem Punkt überlegen, der zählt:

| | `alerts` dieser API | DWD-Integration |
| --- | --- | --- |
| Quelle | DWD über den API-Betreiber | DWD direkt (WFS-API) |
| Gültigkeit | Fließtext | `start_time` / `end_time` als Zeitstempel |
| Verhaltenshinweise | – | `instruction` |
| Vorwarnung | nur Flag `active` | eigener Sensor „Vorwarnstufe" |
| Weitere Felder | `sev`, `level`, `color` | `event_code`, `level`, `parameters`, `color`, `headline`, `description` |
| Ort | fest die Station | wählbare Warnzelle, auch per Gerätestandort |
| Takt | unser Abrufintervall | 15 Minuten |

Übrig blieben als Vorteile nur der fertige deutsche Text „Warnstufe 3 – Schwer" und die Farbe. Das wiegt eine zweite, schwächere Warnquelle nicht auf.

Der Sensor „Warnungen" aus `current.warnings` bleibt als schnelle Anzahl erhalten; die README verweist für Details auf die DWD-Integration.

## 4. Stündliche Vorhersage (`hours`)

12 Einträge mit `label`, `temp`, `pop`, `wind`, `icon` — keine Regenmenge, keine Windrichtung.

- [x] `hours` in `REQUESTED_SECTIONS`, `WeatherEntityFeature.FORECAST_HOURLY`, `async_forecast_hourly()` mit eigenem Cache
- [x] Zeitstempel: verankert an der ersten beschrifteten Stunde (statt an `meta.generated`, sonst müsste man raten, ob die API „Jetzt" auf- oder abrundet), von dort in **UTC** weitergezählt; widerspricht eine Beschriftung dem Schritt, gilt die Beschriftung
- [x] Zeitzone fest `Europe/Berlin` (`API_TIME_ZONE`), auch für den Kalendertag der Tagesvorhersage
- [x] Nebenbefund behoben: Die Entität benachrichtigt jetzt ihre Forecast-Abonnenten (`async_update_listeners`) — vorher blieb die Vorhersage in einem offenen Dashboard stehen
- [x] Getestet gegen beide Zeitumstellungen, Mitternacht, Lücken und fehlende Beschriftungen
- [x] Release 0.9.0 (12.09.2026)
- [x] In einer echten Instanz bestätigt (12.09.2026, 15:2x Uhr): zwölf Einträge ab 15:00, lückenlos stündlich über Mitternacht bis 02:00

**Erledigt — beantwortet am 17.09.2026.** Die API führt die Stundenwerte in 24 festen Slots pro Kalendertag; es gibt in der Nacht zum 25.10.2026 **genau ein** `"02:00"`, gefolgt von `"03:00"`. Zwei Instanzen der Quelle werden in denselben Slot gemittelt. Im März fehlt 02:00 ganz, auf `"01:00"` folgt `"03:00"`. Die Reihe ist in diesen beiden Nächten also nicht garantiert lückenlos — an allen anderen Tagen schon.

`_hourly_datetimes()` deckt das ab, ohne Änderung: Weil bei einem Widerspruch die Beschriftung gilt, entsteht im Oktober 02:00 MESZ gefolgt von 03:00 MEZ (real zwei Stunden Abstand, genau der Sprung in den Daten), im März 01:00 MEZ gefolgt von 03:00 MESZ. Die Zeitstempel bleiben eindeutig und streng steigend. Nachgerechnet am 17.09.2026 mit beiden Label-Reihen — die Tabellen mit den konkreten Zeitstempeln stehen in [`docs/API.md`](docs/API.md) unter „Zeitumstellung: was die API tatsächlich tut". Die verbleibende Unschärfe — der eine 02:00-Eintrag wird auf den ersten Durchlauf gelegt, obwohl er gemittelt sein kann — steht in [`docs/API.md`](docs/API.md) und ist bewusst in Kauf genommen.

**Eine Messung in der Umstellungsnacht ist damit nicht mehr nötig.** Wer sie trotzdem fahren will: Umgestellt wird um 03:00 MESZ auf 02:00 MEZ. Doppelt durchlaufen wird die Stunde **02:00–02:59**, *nicht* 02:xx und 03:xx — lokal 03:20 gibt es nur einmal. Die drei sinnvollen Abrufe in UTC:

| Lauf | Lokal | UTC | Was er zeigt |
| --- | --- | --- | --- |
| 1 | 02:20 MESZ | `2026-10-25T00:20:00Z` | erster Durchlauf der doppelten Stunde |
| 2 | 02:20 MEZ | `2026-10-25T01:20:00Z` | zweiter Durchlauf — der entscheidende |
| 3 | 03:20 MEZ | `2026-10-25T02:20:00Z` | Kontrolle, Reihe wieder normal |

Seit 0.11.0 genügt dafür ein Diagnose-Abruf, der die rohe Antwort mitliefert — kein `curl` mit Schlüssel nötig:
`ha_get_integration(entry_id="01M20W183QPDMPPKYSNFT8N23N", include_diagnostics=True)`, die `hours` liegen unter `data.data.api.hours`. Alternativ das `curl`-Rezept unter „Testdaten beschaffen".

## 5. Niederschlagsbilanz (`rain`) — verworfen (12.09.2026)

Seit 0.7.0 trägt der gemessene Niederschlag `total_increasing`, also bildet Home Assistant Monats- und Jahressummen selbst — aus den eigenen Daten und für jeden beliebigen Zeitraum. Eigenständig blieben nur der Vergleich mit dem Klimamittel (`expected`, `annual_avg`, `delta`), die Jahressumme aus der Zeit vor der Installation und `station.h24`.

Das wiegt den Preis nicht auf: Die Sektion darf laut Fair use nur ein- bis zweimal täglich abgerufen werden, bräuchte also einen zweiten Coordinator mit eigenem Intervall — deutlich mehr bewegliche Teile als der Nutzen rechtfertigt. Wer die Klimazahlen sehen will, findet sie im Dashboard der Quelle.

## 6. Entity-IDs: alte Migration gegen HA-Schema — zu entscheiden

**Befund (12.09.2026, am HA-Quellcode 2026.9 geprüft):** Home Assistant bildet Entity-IDs aus dem Namen in der Sprache der Instanz, sofern sie in `NATIVE_ENTITY_IDS` steht — `de` steht dort — und stellt Bereich und Gerät voran (`EntityNamePart.AREA, DEVICE, ENTITY`). Die bisherige Annahme in `AGENTS.md`, IDs entstünden sprachunabhängig aus `en.json`, war falsch.

Sichtbar geworden am neuen Sensor aus 0.8.0: Er heißt in einer deutschen Instanz mit Bereich `sensor.garten_kraichtal_wetter_station_heute_wind_max` — deutscher Name, Bereich davor. Die älteren Sensoren tragen nur deshalb englische IDs, weil `_SENSOR_ENTITY_ID_MIGRATION` sie 0.5.0 dorthin umbenannt hat.

**Das Problem:** Die Migration läuft bei *jedem* Setup und benennt alles um, was noch die alten deutschen Object-IDs trägt. Auf einer Neuinstallation ohne Bereich legt HA heute genau solche deutschen IDs an — beim nächsten Start zieht die Migration sie nach Englisch. Mit Bereich greift sie nicht, weil das Präfix nicht passt. Ergebnis: Neuinstallationen bekommen je nach Bereich unterschiedliche, teils gemischte IDs.

**Entscheidung (12.09.2026): deutsche IDs, und zwar in dem Format, das der Nutzer eingestellt hat.** Seit HA 2026.8 lässt sich festlegen, aus welchen Teilen eine Entity-ID besteht (Bereich, Etage, Gerät, Entität). Statt Ziel-IDs fest zu verdrahten, fragen wir HA über `registry.async_regenerate_entity_id()`, wie es die Entität heute benennen würde — das trifft Sprache und Format automatisch.

- [x] Feste Ziel-IDs raus; `_LEGACY_SENSOR_OBJECT_IDS` listet nur noch die Alt-IDs (englisch aus 0.5.0, deutsch von davor), die überhaupt angefasst werden dürfen
- [x] Einmalig über `async_migrate_entry` und die Config-Entry-Version (`VERSION = 2`); die Umbenennung selbst am Ende von `async_setup_entry`, weil die Registry erst dann die aktuellen Namen kennt
- [x] `async_regenerate_entity_id()` gibt es seit HA 2026.3, das einstellbare Format seit 2026.8 — passt zum Minimum 2026.3, ältere Versionen bekommen eben das damalige Standardformat
- [x] README (Tabelle, Beispiele, Upgrade-Hinweis), Beispiel-Dashboard, `AGENTS.md`
- [x] Getestet: Umbenennung aus beiden Alt-Zuständen, Format mit Bereich, selbst vergebene IDs, bereits korrekte IDs, englischsprachige Instanz, Einmaligkeit und die Reihenfolge im Setup
- [x] Release 0.10.0 (12.09.2026)
- [x] Verweise in der Testinstanz nachgezogen (12.09.2026): eine Automation und sieben Stellen in zwei Dashboards; Helfer und Gruppen waren nicht betroffen

**Folge für Bestandsinstallationen mit Bereich:** Die Entitäten bekommen das Bereichspräfix, das eine Neuinstallation auch hätte — aus `sensor.kraichtal_wetter_outdoor_temperature` wird dort `sensor.garten_kraichtal_wetter_aussentemperatur`. Genau das macht sie zu den bereits nativ angelegten Sensoren konsistent.

## 7. Diagnose-Download

**Warum:** Das README bittet um Fehlerberichte, aber die Antwort der API — das, was einen Fehler überhaupt erklärt — bekam man nur, indem man sie von Hand mit dem eigenen Schlüssel abfragte. Die HA-Standardplattform `diagnostics` schließt die Lücke, ohne eine Entität oder einen Abruf hinzuzufügen.

**Umsetzung:**
- [x] `diagnostics.py` mit `async_get_config_entry_diagnostics`: Config-Entry, angefragte Sektionen, Coordinator-Zustand und die letzte API-Antwort
- [x] Redaktion auf drei Ebenen: `async_redact_data` über die Feldnamen `key`/`api_key`/`apikey`, danach ein Durchlauf über die *Werte* (dort steckt er bei einem Eintrag von vor 0.4.4, in der gespeicherten URL), und derselbe Filter über den Text von `coordinator.last_exception`
- [x] Die URL läuft durch `_split_api_key()` aus `coordinator.py` — dieselbe Funktion, die auch den Client schützt, statt einer zweiten Kopie der Logik
- [x] 29 Prüfungen gegen HA 2026.9.2 (ad hoc, seit Punkt 11 als `tests/test_diagnostics.py` im Repo), darunter der Fall, in dem der Schlüssel **nur** in der URL steht und `async_redact_data` ihn nicht sehen kann
- [x] README-Abschnitt „Ein Problem melden", CHANGELOG, `AGENTS.md`
- [x] In einer echten Instanz bestätigt (17.09.2026, 0.11.0): `key` steht auf `**REDACTED**`, `api_url` und `request.url` sind sauber, `key_in_url` false, `coordinator.last_update_success` true, die vollständige Antwort (`meta`, `current`, `days`, `hours`) liegt bei. Kein Schlüssel im Dump.
- **Merke:** Home Assistant verpackt die Ausgabe der Integration noch einmal — im Download liegt sie unter `data`, neben den von HA ergänzten Blöcken `home_assistant`, `custom_components`, `integration_manifest`, `setup_times` und `issues`. Wer im Dump nach `entry` oder `coordinator` sucht, muss also eine Ebene tiefer.
- **Mit im Dump:** `meta.lat`/`meta.lon` der Station (49.13/8.73). Das ist der öffentliche Standort der Wetterstation, nicht der des Nutzers — unbedenklich für ein Issue.

**Entscheidung:** `system_health.py` wurde miterwogen und zurückgestellt — es überschneidet sich mit dem vorhandenen Diagnose-Sensor „API-Status" und beantwortet nur, *ob* etwas klemmt, nicht *was*.

## 8. Irreführende englische Namen

**Befund:** Was 0.7.0 auf der deutschen Seite geradegezogen hat, blieb auf der englischen stehen. Dort hieß eine Prognose weiter „Precipitation today", als wäre sie ein Messwert, und der gemessene Niederschlag schlicht „Precipitation" — ohne den Hinweis, dass er von der Station kommt.

| Schlüssel | bisher | jetzt | deutsches Vorbild |
| --- | --- | --- | --- |
| `rain` | Precipitation | Station precipitation today | Station heute Niederschlag |
| `tmax_today` | Max temperature today | Forecast rest of day max temperature | Prognose Resttag Tmax |
| `tmin_today` | Min temperature today | Forecast rest of day min temperature | Prognose Resttag Tmin |
| `rain_today` | Precipitation today | Forecast rest of day precipitation | Prognose Resttag Niederschlag |

**Umsetzung:**
- [x] `strings.json` und `translations/en.json` identisch geändert — die beiden sind byte-gleich, sonst scheitert Hassfest (vgl. 0.5.7)
- [x] Die sechs `station_today_*`-Schlüssel blieben unangetastet, sie hießen bereits „Station … today"
- [x] README-Upgrade-Hinweis, CHANGELOG, Release 0.12.0

**Entscheidung: keine zweite Entity-ID-Migration.** Bestehende englische Installationen behalten ihre IDs, nur der Anzeigename ändert sich. Eine erzwungene Umbenennung kostet mehr, als ein klarerer Name einbringt — Home Assistant schreibt Verweise in eigenen Dashboards und Automationen nicht mit um, das war die Lehre aus Punkt 6. Die Folge ist bewusst in Kauf genommen: Eine englische Neuinstallation bekommt IDs nach dem neuen Namen, eine bestehende behält die alten.

**Nebenbefund:** `.ruff.toml` im Wurzelverzeichnis hält fest, dass `homeassistant` als First-Party sortiert wird. Ohne die Datei meldet ruff I001 für `config_flow.py` und `coordinator.py` und will die Leerzeile vor dem `homeassistant`-Block entfernen — das wäre falsch, die übrigen vier Module trennen ihn ebenso ab wie der HA-Core selbst. Der Code blieb unverändert.

## 9. Zeitstempel `time` in `hours` nutzen — verworfen (24.09.2026)

Der Betreiber hat am 17.09.2026 auf unsere Anregung hin zugesagt, neben `label` in jedem `hours`-Eintrag ein Feld `time` mitzuliefern (ISO 8601 mit Offset, z. B. `"2026-10-25T02:00:00+02:00"`). Am 24.09.2026 war es noch nicht live.

**Warum wir es nicht brauchen:** Angeregt hatten wir es, solange unklar war, wie die API die Zeitumstellung beschriftet. Seit der Antwort vom 17.09.2026 ist das geklärt, und `_hourly_datetimes()` verkraftet beide Umstellungsnächte nachweislich (Punkt 4). `time` würde das Ergebnis nur in diesen zwei Nächten berühren, und selbst dort bleibt die Slot-Struktur: ein einziger gemittelter 02:00-Eintrag im Oktober, keiner im März. Der Gewinn — eine Stunde Unschärfe an einem Eintrag, einmal im Jahr — trägt keinen zweiten Codepfad samt Rückfallebene.

**Auch `current.obs_time` ersetzt es nicht:** Das ist die Uhrzeit der letzten Stationsmessung (`"07:50"`, nur `HH:MM`, Datum getrennt in `obs_date`, kein Offset). Es beschreibt die Messung, nicht die zwölf Vorhersagestunden. Den Tagesanker liefert bereits `meta.generated` mit Datum und Offset.

**Folge:** Taucht `time` in der Antwort auf, wird es wie jedes andere ungenutzte Feld ignoriert. Beim Betreiber ist nichts zurückzunehmen.

## 10. Fehler aus der Code-Durchsicht (24.09.2026)

- [x] Options-Flow als `OptionsFlowWithReload` — ein neues Intervall galt erst nach einem Neustart
- [x] Intervall aus der Einrichtung (`entry.data`) wird gelesen — bisher nur `entry.options`, jede Installation lief mit 300 s
- [x] API-Key in Einrichtung und Reauth gegen die API prüfen (`invalid_auth`, `cannot_connect`, `unknown`); Reauth auf `_get_reauth_entry()` / `async_update_reload_and_abort()`
- [x] Abruffehler im Client nur noch auf `debug` — der Coordinator meldet Ausfall und Erholung selbst
- [x] `ContentTypeError` als „API returned no JSON" statt „HTTP error 200"
- [x] README: falsches Versprechen „Key jederzeit unter Konfiguration ändern" korrigiert
- [x] 26 Prüfungen gegen HA 2026.9.3, Gegenprobe mit 0.12.0
- [x] Release 0.12.1 (24.09.2026)

**Idee, nicht umgesetzt:** Ein Reconfigure-Schritt, mit dem man den Key auch ohne Ablehnung durch die API tauschen kann. Das README hat ihn versprochen, gebraucht hat ihn bisher niemand. `_async_validate_key()` wäre wiederverwendbar.

**Zurückgestellt, erledigt in Punkt 14:** `hass.data` → `entry.runtime_data`. Moderner, aber berührt alle Plattformen und die Diagnose, ohne dass Nutzer etwas davon merken — passt besser zu Punkt 11, wenn Tests es absichern.

## 11. Tests im Repo (24.09.2026)

- [x] `tests/` mit `pytest-homeassistant-custom-component` 0.13.366 (= HA 2026.9.3), 101 Tests, rund 2 Sekunden
- [x] Abgedeckt: Rückrechnung der Stundenzeitstempel samt beider Umstellungsnächte, Tages- und Stundenvorhersage, Push an Forecast-Abonnenten, Icon-Tabelle, alle Sensoren mit Attributen und State-Classes, API-Status, Client (Header, Key in der URL, Fehlerzuordnung, Log-Ebenen, Key nie im Log), Config-Flow (Key-Prüfung, Reauth, Optionen), Setup (Intervall, Alt-Felder des Keys, Reauth, Retry), Entity-ID-Migration, Diagnose-Redaktion
- [x] CI: `.github/workflows/tests.yml` mit ruff und pytest
- [x] Gegen eingebaute Fehler geprüft: die vier Fehler aus 0.12.0 und 15 Mutationen werden erkannt (Details in `AGENTS.md`, „Tests“)
- [x] Nebenbei: veralteten Docstring in `_hourly_datetimes()` korrigiert (verwies noch auf das Feld `time` als Ersatz)
- [x] Release 0.12.2 (24.09.2026)

**Zwei Erkenntnisse aus der Mutationsprüfung:**
- Das Vorwärtszählen in UTC in `_hourly_datetimes()` ist bei den bestätigten Label-Reihen wirkungsgleich mit lokalem Zählen — die Beschriftung korrigiert jeden Schritt. Entscheidend ist UTC beim **Rückwärtszählen** für „Jetzt“, das keine Beschriftung hat: Wer während des zweiten Durchlaufs von 02:00 im Oktober abruft, bekäme lokal gezählt einen Zeitstempel zwei Stunden zu früh. Dafür gibt es jetzt einen eigenen Test.
- Die Diagnose muss einen Key, der nur in der alten URL steht, auch in Fehlermeldungen finden. Das war ungetestet, jetzt nicht mehr.

**Nächster Schritt, wenn gewünscht:** `hass.data` → `entry.runtime_data` (Punkt 10, zurückgestellt) — jetzt durch Tests abgesichert. Umgesetzt in Punkt 14.

## 12. GitHub-Hilfen: Issue-Vorlagen, Wochentest, Dependabot (26.09.2026)

**Warum:** Ein Fehlerbericht wäre bisher als freier Text gekommen, ohne Diagnose-Datei oder Versionsangabe — genau das, was einen Fehler erst einordnen lässt. Das Formular fragt beides ab, bevor das erste Issue eintrifft. Ein Bruch durch eine neue HA-Version fiel bisher erst auf, wenn jemand `requirements_test.txt` von Hand anhebt; ein wöchentlicher Testlauf ohne Pin zeigt das vorher an. Dependabot hält die Actions aktuell, gemergt wird weiterhin von Hand.

- [x] `.github/ISSUE_TEMPLATE/bug_report.yml`, `feature_request.yml`, `config.yml` — Issue-Forms statt Markdown-Vorlagen, mit Hinweis auf den Diagnose-Sensor **API-Status** bzw. `docs/API.md`
- [x] `.github/workflows/tests-latest.yml`: eigener Workflow, montags 04:00 UTC und auf Zuruf, installiert genau die neueste Plugin-Version von PyPI — passt das Python nicht, schlägt er fehl statt still eine ältere zu testen
- [x] `.github/dependabot.yml`: nur `github-actions`, wöchentlich, `chore`-Commit-Präfix. `pip` bewusst nicht: Das Plugin pinnt zeitweise HA-Betas (0.13.358–0.13.362 = 2026.9.0b0–b6)
- [x] `push` in `tests.yml` und `validate.yml` auf `main` beschränkt — PR-Branches liefen bisher doppelt
- [x] `AGENTS.md` nachgezogen (CI/Release, Tests → Versionen)
- [x] Keine Versionsänderung, kein Release — reine CI-/Repo-Pflege

## 13. Test gegen die Mindestversion (26.09.2026)

**Warum:** `hacs.json` verspricht HA 2026.3, getestet wurde nur gegen 2026.9.3 und neuer. HACS bietet die Integration aber jedem ab 2026.3 an — für 2026.3 bis 2026.8 hatte das niemand geprüft, auch nicht `async_regenerate_entity_id()`, das es erst seit 2026.3 gibt.

- [x] Lokal geprüft: alle 101 Tests grün gegen 2026.3.1 und 2026.3.4 — das Minimum stimmt, am Code war nichts zu ändern
- [x] `requirements_test_min.txt` (0.13.317 = 2026.3.1, frühestes Plugin-Release der Reihe) und Job `pytest-minimum` in `tests.yml`
- [x] `AGENTS.md`: Minimum nur zusammen mit `hacs.json` ändern

## 14. Geräte-Link, `runtime_data`, `PARALLEL_UPDATES` (26.09.2026)

**Warum:** Der Link „Besuchen" auf der Geräteseite war die gespeicherte `api_url`. Im Browser gibt die nur 401, und bei Einträgen von vor 0.4.4 steckt der Key im Query-String — der Link trug ihn damit in die Geräte-Registry und auf die Geräteseite. `runtime_data` war seit Punkt 10 zurückgestellt und ist jetzt durch die Tests aus Punkt 11 und 13 abgesichert.

- [x] `configuration_url` fest auf `https://kraichtal-wetter.de` (`WEBSITE_URL`), `DeviceInfo` einmal in `entity.py` statt dreimal kopiert
- [x] `hass.data[DOMAIN]` → `entry.runtime_data` (Coordinator), Typ `KraichtalWetterConfigEntry`; `client` und `entry` lagen dort ungenutzt
- [x] `PARALLEL_UPDATES = 0` in `sensor.py` und `weather.py`
- [x] Test: Geräte-Link ist die Webseite, auch bei einem Eintrag mit Key in der URL; Gegenprobe mit dem alten Link schlägt fehl
- [x] 102 Tests grün gegen 2026.9.3 und 2026.3.1
- [x] Release 0.12.3 (26.09.2026)

## 15. Tagesvorhersage heute/morgen als Sensoren (07.10.2026)

**Warum:** Morgen ist bisher nur über die Tagesvorhersage der Wetter-Entität erreichbar — eine Automation braucht dafür `weather.get_forecasts` und ein Template. Dasselbe Argument wie bei den „Prognose Resttag"-Sensoren (siehe „Entschieden"): Für eine Bedingung ist ein einzelner Zustand der einfache Weg. Typisch: Frost morgen (Pflanzen reinholen), Regen morgen (Bewässerung heute auslassen). Kein neuer Abruf, `days` kommt schon mit.

- [x] `days[0].pop`, `days[1].tmax`/`.tmin`/`.rain`/`.pop` als Sensoren, ohne State-Class (Prognosen)
- [x] `confidence` des jeweiligen Tages als Attribut — laut Doku die Einigkeit der Modelle; die Vorhersage der Wetter-Entität hat dafür kein Feld
- [x] `section` in der Sensor-Beschreibung, Array-Indizes in der Dot-Notation; unique_ids der Bestandssensoren unverändert
- [x] Bewusst **nicht** `days[0].tmax`/`.tmin`/`.rain`: Für heute gibt es „Prognose Resttag", und `days[0].tmin` schließt laut Doku die vergangene Nacht ein
- [x] Tests: Werte aller Sensoren aus der Fixture, Tag 0 und 1 nicht vertauscht, kurzes `days`-Array ergibt `unknown`, State-Classes, deutsche IDs
- [x] 109 Tests grün gegen 2026.9.3 und 2026.3.1
- [x] Release 0.13.0 (07.10.2026)

## 16. README für Anwender, HACS-Standardkatalog (19.10.2026)

**Warum:** HACS zeigt die README des installierten Tags, nicht die von `main` (`AGENTS.md`). Ohne Release sähen Nutzer weder die überarbeitete README noch den Hinweis, dass die Integration jetzt im Katalog steht — und neu Installierende weiter die Anleitung über benutzerdefinierte Repositorys. Reines Doku-Release, am Code ändert sich nichts.

- [x] README entschlackt, Entitäten nach `docs/ENTITAETEN.md`, Beispielkarten als Bild (#13)
- [x] Aufnahme in den Katalog nachgezogen: Badge „HACS Default", Installation über die Suche (#14)
- [x] Release 0.13.1 (19.10.2026)

## 17. Vorbereitung auf den Marketplace (HA 2026.11)

**Warum:** Mit Home Assistant 2026.11 ersetzt der eingebaute Marketplace HACS. Er nutzt denselben Katalog und dieselbe `hacs.json`, unsere Aufnahme gilt also weiter, prüft aber strenger. Abgleich mit der [Entwicklerdoku](https://contributors.home-assistant.io/marketplace/) am 19.10.2026: Alle Anforderungen sind erfüllt (Release mit passender `version`, `hacs.json` mit `name` und `homeassistant`, `issue_tracker`, `brand/`, vollständige `en.json`, hassfest und HACS-Action grün). Am Code ändert sich nichts, Details in `AGENTS.md`, „Marketplace ab HA 2026.11“.

- [x] README: Installation über Marketplace und HACS, HACS-Badge verlinkt auf den Katalog statt auf `hacs/integration`
- [x] Issue-Vorlage: Installationsweg „Marketplace“
- [x] `AGENTS.md`: Anforderungen des Marketplace, „⚠️ Nach dem Update zu tun“ als erster Abschnitt im CHANGELOG
- [x] `manifest.json`: `categories: ["weather_alerts"]`, damit die Integration im Marketplace unter „Weather & alerts“ auftaucht (04.11.2026, Hassfest im PR grün).
- `strings.json` bleibt vorerst: hassfest validiert sie weiterhin, wenn sie existiert.
- [x] Im Marketplace angesehen (04.11.2026, HA 2026.11, 0.13.1 installiert): `tests-latest.yml` grün; **Icon** erscheint; angezeigt wird die **Repo-Beschreibung von GitHub** und darunter die **README des installierten Tags** — entgegen der Doku also doch eine README. `AGENTS.md` entsprechend umgeschrieben, GitHub-Beschreibung von „installierbar über HACS“ auf Marketplace und HACS umgestellt.
- [x] Release-Notes im Update-Eintrag des Marketplace (04.11.2026, Update 0.13.1 → 0.13.2): Der CHANGELOG-Eintrag erscheint vollständig unter „Versionshinweise“, Icons und Markdown werden dargestellt.
- [x] README-Änderung erreicht Marketplace und HACS-Ansicht mit 0.13.2.
- [x] Release 0.13.2 (04.11.2026)

## 18. Fehler aus der Durchsicht vom 22.12.2026

**Warum:** Code-Durchsicht von 0.13.2, alle vier Fehler praktisch nachgestellt. Umsetzung in [#20](https://github.com/t0bn1k/ha-kraichtal-wetter/pull/20).

- [x] Weiterleitungen nicht folgen — aiohttp hätte `X-API-Key` an den fremden Host mitgeschickt
- [x] Ein Abruf beim Start statt drei (`update_before_add` entfernt)
- [x] Diagnose-Download auch nach gescheiterter Einrichtung
- [x] Zeitüberschreitung im API-Status benennen
- [x] 117 Tests grün gegen 2026.9.3 und 2026.3.1
- [x] Release 0.13.3 (22.12.2026)

## 19. Key-Verwaltung: Reconfigure, verdeckte Eingabe

**Warum:** Der Key ließ sich nur tauschen, wenn die API den alten schon abgelehnt hatte. Außerdem stand er bei der Eingabe im Klartext, und ein mitkopiertes Leerzeichen führte zu „abgelehnt“.

- [x] `async_step_reconfigure`, gemeinsam mit dem Reauth in `_async_step_new_key()`; der gespeicherte Key wird nicht vorbelegt
- [x] Passwortfeld, Leerzeichen und Zeilenumbrüche am Rand werden entfernt
- [x] `single_config_entry` im Manifest: Ein zweiter Eintrag wird vor dem Formular abgelehnt, nicht erst danach
- [x] Release 0.14.0 (22.12.2026)

## 20. Außentemperatur nur aus Messwerten, `icons.json`

**Warum:** Ohne Messwert füllt die API `temp` aus der Prognose (`temp_source: forecast`). Das Attribut aus Punkt 2 machte das sichtbar, der Wert ging trotzdem als Messung in die Langzeitstatistik.

- [x] Bei `temp_source: forecast` meldet der Sensor „unbekannt“; die Wetter-Entität zeigt den Ersatzwert weiter, sie führt keine Statistik (#26)
- [x] Fehlt `temp_source`, bleibt der Wert. Für `feels_like` und die übrigen Felder nennt die API keine Quelle, sie bleiben unverändert
- [x] Icons der Sensoren in `icons.json`; das Zustandsattribut `icon` entfällt dadurch (#24)
- [x] Release 0.14.0 (22.12.2026)

## 21. Fehlerhafte API-Werte abfangen

**Warum:** Vorsorge, in echt nicht beobachtet. Text statt Zahl ließ den betroffenen Sensor beim Start bis zum nächsten Neuladen ausfallen, ein unerwartetes `icon` die ganze Wetter-Entität, ein unmögliches Datum in `meta.generated` beide Vorhersagen.

- [x] Unbrauchbare Zahl ergibt „unbekannt“, die übrigen Entitäten bleiben
- [x] `icon`, das kein Text ist, ergibt eine unbekannte Wetterlage; unmögliches Datum fällt auf die aktuelle Zeit zurück
- [x] Release 0.15.0 (22.12.2026)

## 22. Sensor „Letzte Messung“

**Warum:** Der API-Status sagt nur, dass die API antwortet, nicht, wie frisch die Messwerte sind. Datum und Uhrzeit der Messung lagen nur als zwei Texte vor, eine Automation „Werte älter als eine Stunde“ ging damit nicht ohne Weiteres.

- [x] `obs_date` und `obs_time` als ein Zeitpunkt (`timestamp`), Zone `Europe/Berlin`; die beiden Textsensoren bleiben
- Was die API bei einem Ausfall der Station in `obs_date`/`obs_time` liefert, steht nicht in ihrer Doku. Die Beispielbedingung behandelt deshalb auch einen fehlenden Zeitpunkt als veraltet
- [x] Doppelte Stunde im Oktober: die spätere, sofern sie nicht nach der Antwort liegt
- [x] Release 0.15.0 (22.12.2026)

## 23. Diagnose: Key auch aus Texten der API-Antwort entfernen

**Warum:** Befund aus der Sicherheitsdurchsicht vom 27.12.2026, die sonst nichts ergab. In den API-Daten wurden nur Felder nach ihrem Namen geschwärzt. Vorsorge, denn Nutzer hängen die Datei an öffentliche Issues an; dass die API den Key zurückschickt, ist nicht bekannt.

- [x] Key aus allen Texten der API-Daten entfernen, auf jeder Verschachtelungsebene, mit Test
- [x] Release 0.15.1 (27.12.2026)

## Verworfen

- **Feld `time` in `hours`:** siehe Punkt 9 — die Rückrechnung ist bestätigt und reicht.
- **ETag / `If-None-Match`:** Bei unserem Takt kommt ein 304 praktisch nie vor (Station alle paar Minuten, Server-Cache 5 Minuten, Abruf frühestens alle 5 Minuten). Kein Gewinn für zusätzliche Fehlerpfade.
- **`alerts`:** siehe Punkt 3 — die DWD-Integration kann es besser.
- **`rain`:** siehe Punkt 5 — Home Assistant rechnet die Summen selbst.
- **`today`, `trend`, `models`, `astro`, `climate`:** Begründung in `docs/API.md`.

## Entschieden, nicht noch einmal aufrollen

- **Die drei „Prognose Resttag"-Sensoren bleiben standardmäßig aktiv** (12.09.2026). Sie standardmäßig zu deaktivieren wurde erwogen und verworfen: Sie beantworten „wie warm wird es heute noch" und „wie viel Regen kommt heute noch" als *einzelnen Zustand*, und das kann sonst nichts. Die Tagesvorhersage gilt für den ganzen Kalendertag, die Stundenvorhersage liefert nur eine Liste, aus der man das Maximum erst per Template ziehen müsste. Für eine Bedingung — Bewässerung ist der typische Fall — ist der Sensor der einfache Weg.
- Dass sie **keine Langzeitstatistik** führen, ist kein Mangel, sondern die Vorgabe von Home Assistant für Vorhersagen. Home Assistant meldet nach dem Update einmalig „state class removed"; die alten Daten gehören gelöscht (`recorder/clear_statistics`, danach `recorder/update_statistics_issues`).

## Übergreifend

- ~~**Englische Namen.**~~ Erledigt in 0.12.0, siehe Punkt 8.
- **Fair use.** Die Doku empfiehlt für `days` und `hours` 15–30 Minuten, wir fragen alle 5 Minuten ab. Wegen des 5-Minuten-Server-Caches vertretbar. Kommt `rain` (Punkt 5), braucht es ohnehin einen zweiten Abruf — dann prüfen, ob `days`/`hours`/`alerts` mit umziehen.
- ~~**Zeitzone.**~~ Erledigt in 0.9.0: Der Kalendertag kommt aus `Europe/Berlin`, die Anzeige bleibt auf lokaler Mitternacht, damit die Karte den erwarteten Wochentag beschriftet.
- **Bereich in der Entity-ID.** Home Assistant stellt Bereich und Gerät voran, siehe Punkt 6.

## Außerhalb des Codes

- [x] **HACS-Standardkatalog** (19.10.2026): [hacs/default#10787](https://github.com/hacs/default/pull/10787), eingereicht am 09.09.2026, von frenck freigegeben und gemergt — gut sechs Wochen, mitten in den geschätzten 5–11. Das `CHANGES_REQUESTED` des hacs-bot wegen „HACS" im damaligen Repo-Namen hat bis zum Merge niemand angefasst; es wurde dabei verworfen, eine Rückfrage gab es nie.
- [x] **Nach dem Merge** (19.10.2026): HACS-Badge auf „Default", Installationsanleitung auf die Katalogsuche umgestellt, der Hinweis auf benutzerdefinierte Repositorys ist raus. In der HACS-Ansicht erscheint das erst mit dem nächsten Release (`AGENTS.md`, „README in HACS und Marketplace").
- [x] **Installations-Badge eingeschaltet** (24.10.2026): `kraichtal_wetter` steht jetzt in [`custom_integrations.json`](https://analytics.home-assistant.io/custom_integrations.json), am 24.10.2026 mit 1 Installation (0.13.1). Am 19.10.2026 fehlte die Domain noch; bis dahin war der Badge auskommentiert, weil er nur „no result" zeigte.
- [x] **Im Store sichtbar** (19.10.2026): seit dem Lauf um 17:41 UTC in den HACS-Katalogdaten (`data-v2.hacs.xyz/integration/data.json`), gut neun Stunden nach dem Merge.
- [x] **Icon:** fehlte in HACS bis 2026.10, im Marketplace ab 2026.11 sichtbar (04.11.2026), siehe Punkt 17.
- [x] **Anfrage an den API-Betreiber** (gestellt und beantwortet am 17.09.2026). Zwei Fragen in einem Schreiben, das bewusst **nicht** im Repo liegt — es ist ein Brief, kein Projektdokument. Beide Antworten stehen in [`docs/API.md`](docs/API.md), beide offenen Punkte sind damit erledigt:
  1. **Beschriftung der wiederholten Stunde:** ein einziges `"02:00"`, kein doppeltes — 24 feste Slots pro Kalendertag, zwei Instanzen werden gemittelt (Punkt 4). Die Anregung, je Eintrag einen eindeutigen Zeitpunkt mitzuliefern, hat der Betreiber als Feld `time` angenommen; wir nutzen es nicht (Punkt 9).
  2. **`*_today` gilt nur für die restlichen Stunden:** bestätigt, samt Mechanismus (Punkt 1). Der Betreiber schärft die Beschreibung in seiner Doku nach.

## Testdaten beschaffen

Eine echte Antwort, der Key steht nur im Header und landet nicht in der Datei:

```sh
curl -s -H "X-API-Key: DEIN_KEY" "https://kraichtal-wetter.de/dashboard/api.php?section=current,days,hours,alerts,rain&pretty=1" > /tmp/kw.json
```

Eine Antwort aus der Nacht der Zeitumstellung (25.10.2026, 02:00–03:00) wird **nicht mehr gebraucht** — die Beschriftungen sind seit dem 17.09.2026 vom Betreiber beschrieben (Punkt 4).

## Ohne laufende Instanz prüfen

- **Tests:** seit Punkt 11 im Repo, Aufruf in `AGENTS.md` unter „Tests“. Das ersetzt die frühere Ad-hoc-venv.
- **Hassfest lokal:** `script/` aus `home-assistant/core` (Sparse-Checkout, Tag passend zur installierten Version), dazu `pip install infrared-protocols tqdm ruff`, dann `python -m script.hassfest --integration-path custom_components/kraichtal_wetter`. Fängt vor allem Übersetzungsfehler ab, bevor die CI nach dem Taggen daran scheitert (vgl. 0.5.7).
