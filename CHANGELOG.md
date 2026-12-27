# Changelog

Alle signifikanten Änderungen an dieser Integration werden hier festgehalten.

## [0.15.1] - 2026-12-27
### 🔒 Sicherheit
- 🩺 „Diagnose herunterladen“ entfernt den API-Key jetzt auch dann, wenn er
  mitten in einem Text der API-Antwort steht. Bisher wurden dort nur Felder
  geschwärzt, die nach einem Key benannt sind. Das ist Vorsorge: Uns ist kein
  Fall bekannt, in dem die API den Key zurückschickt.

Nach dem Update ist nichts zu tun.

## [0.15.0] - 2026-12-22
### ✨ Hinzugefügt
- 🕒 **Neuer Sensor „Letzte Messung“** mit dem Zeitpunkt, zu dem die Station
  zuletzt gemessen hat. Automationen können damit veraltete Werte erkennen,
  ein Beispiel steht in
  [docs/ENTITAETEN.md](https://github.com/t0bn1k/ha-kraichtal-wetter/blob/main/docs/ENTITAETEN.md#veraltete-messwerte-erkennen).
  „Beobachtungsdatum“ und „Beobachtungszeit“ bleiben erhalten.

### 🐛 Behoben
- 🛡️ Liefert die API einmal einen unbrauchbaren Wert, zeigt nur der betroffene
  Sensor „unbekannt“ und erholt sich mit der nächsten Antwort. Bisher konnten
  dadurch ein Sensor, die Wetter-Entität oder die Vorhersage ausfallen. Das ist
  Vorsorge, ein solcher Fall ist uns nicht bekannt.

Der neue Sensor erscheint nach dem Update von selbst, zu tun ist nichts.

## [0.14.0] - 2026-12-22
### ⚠️ Nach dem Update zu tun
- 🌡️ Nutzt du den Sensor **Außentemperatur** in Automationen oder Templates,
  prüfe, ob sie mit „unbekannt“ umgehen können. Diesen Zustand hat er jetzt,
  solange die Station keinen Messwert liefert (siehe „Geändert“).
- 🎨 Templates, die das Attribut `icon` eines Sensors dieser Integration lesen,
  bekommen dort keinen Wert mehr. Das betrifft nur sehr wenige.

Sonst ist nichts zu tun.

### ✨ Hinzugefügt
- 🔑 **API-Key jederzeit ändern:** unter `Einstellungen → Geräte & Dienste →
  Kraichtal Wetter → ⋯ → Neu konfigurieren`. Bisher ging das erst, wenn die API
  den alten Key abgelehnt hatte. Der neue Key wird vor dem Speichern geprüft.

### 🔧 Geändert
- 🌡️ **Die Außentemperatur meldet nur noch gemessene Werte.** Fehlt der
  Messwert, liefert die API ersatzweise einen Prognosewert, und der landete
  bisher als Messung in der Langzeitstatistik. Die Wetter-Entität zeigt den
  Prognosewert weiterhin an. Bereits gespeicherte Statistik ändert sich nicht.
- 🔒 Der API-Key wird bei der Eingabe verdeckt. Mitkopierte Leerzeichen am Rand
  werden entfernt und führen nicht mehr zu einer Ablehnung.
- 🏠 Ein zweiter Eintrag der Integration wird sofort abgelehnt statt erst nach
  dem Ausfüllen des Formulars.
- 🎨 Die Icons der Sensoren liegen jetzt dort, wo Home Assistant sie vorsieht.
  Sie sehen aus wie bisher, selbst gewählte Icons bleiben.

## [0.13.3] - 2026-12-22
### 🔒 Sicherheit
- 🔑 Der API-Key wird nicht mehr an andere Server weitergegeben, falls die API
  einmal auf eine fremde Adresse umleitet. Einen solchen Fall gab es nach
  unserem Wissen nicht, die API leitet derzeit nicht um.

### 🐛 Behoben
- 📡 Beim Start fragt die Integration die API nur noch einmal ab statt dreimal.
- 🩺 „Diagnose herunterladen“ funktioniert jetzt auch, wenn die API beim Start
  von Home Assistant nicht erreichbar war. Die Datei nennt dann den Grund.
- 🕒 Antwortet die API nicht rechtzeitig, zeigt der Sensor **API-Status** jetzt
  „Timeout after 10 s“ statt einer Meldung ohne Grund.

### 📝 Dokumentation
- 📝 [docs/ENTITAETEN.md](https://github.com/t0bn1k/ha-kraichtal-wetter/blob/main/docs/ENTITAETEN.md)
  erklärt, wann auch der API-Status „nicht verfügbar“ ist.

Nach dem Update ist nichts zu tun.

## [0.13.2] - 2026-11-04
### 🔧 Geändert
- 🏪 Im Marketplace von Home Assistant 2026.11 erscheint Kraichtal Wetter jetzt
  in der Kategorie „Weather & alerts“.

### 📝 Dokumentation
- 📝 Die README beschreibt die Installation über den Marketplace (ab HA
  2026.11) und weiterhin über HACS. Der Marketplace zeigt die README der
  installierten Version, diese Fassung also erst ab diesem Update.

An der Integration selbst ändert sich nichts, nach dem Update ist nichts zu tun.

## [0.13.1] - 2026-10-19
### ✨ Hinzugefügt
- 🎉 **Kraichtal Wetter steht jetzt im HACS-Standardkatalog.** Neu
  Installierende finden die Integration direkt über die Suche in HACS, das
  Hinzufügen als benutzerdefiniertes Repository entfällt.

### 📝 Dokumentation
- 📝 README für Anwender überarbeitet: was die Integration kann, API-Key,
  Installation, Beispielkarten. Die Beispielkarten zeigen jetzt ein Bild.
- 📝 Entitäten, Attribute und Grenzen der Datenquelle stehen jetzt in
  [docs/ENTITAETEN.md](https://github.com/t0bn1k/ha-kraichtal-wetter/blob/main/docs/ENTITAETEN.md).

An der Integration selbst ändert sich nichts. Wer sie schon als
benutzerdefiniertes Repository eingerichtet hat, muss nichts tun.

## [0.13.0] - 2026-10-07
### ✨ Hinzugefügt
- 🌡️ **Vorhersage für morgen als eigene Sensoren:** „Prognose morgen Tmax“,
  „Prognose morgen Tmin“, „Prognose morgen Niederschlag“ und „Prognose morgen
  Regenwahrscheinlichkeit“. Automationen wie „Frost heute Nacht? Pflanzen
  reinholen“ oder „Regen morgen? Heute nicht gießen“ brauchen damit keine
  Vorhersage-Abfrage und kein Template mehr. Tmin gilt für den ganzen
  Kalendertag, schließt also die Nacht nach Mitternacht ein.
- 🌧️ **„Prognose heute Regenwahrscheinlichkeit“** für den ganzen heutigen Tag.
- 📊 Alle fünf tragen im Attribut „Einigkeit der Modelle“ (`confidence`), wie
  sicher sich die Wettermodelle für diesen Tag sind, in Prozent.

Wie alle Prognosen führen die neuen Sensoren keine Langzeitstatistik. Die
Sensoren erscheinen nach dem Update von selbst, bestehende Entitäten bleiben
unverändert.

### ✅ Getestet
- 🧪 Neue Tests stellen sicher, dass heute und morgen nicht vertauscht werden
  und eine kürzere Vorhersage „unbekannt“ ergibt statt eines Fehlers.

## [0.12.3] - 2026-09-26
### 🐛 Behoben
- 🔗 **Der Link „Besuchen" auf der Geräteseite öffnet jetzt die Webseite**
  kraichtal-wetter.de. Bisher führte er auf den API-Endpunkt, und der Browser
  zeigte nur eine Fehlermeldung.

### 🔒 Sicherheit
- 🔑 **Bei sehr alten Installationen stand der API-Key im Geräte-Link.** Wer vor
  0.4.4 eingerichtet hat, hat den Key noch in der gespeicherten Adresse, und
  der Link hat sie unverändert übernommen. Der neue Link enthält keinen Key.
  Nach dem Update überschreibt Home Assistant den alten Eintrag von selbst.

### 🔧 Geändert
- 🧹 Die Integration legt ihre Laufzeitdaten so ab, wie es Home Assistant
  heute vorsieht (`entry.runtime_data` statt `hass.data`). Für Nutzer ändert
  sich nichts.

### ✅ Getestet
- 🧪 Die Tests laufen jetzt auch gegen die älteste unterstützte
  Home-Assistant-Version 2026.3, nicht nur gegen die aktuelle. Beide sind grün.

## [0.12.2] - 2026-09-24
### ✅ Getestet
- 🧪 **Die Integration hat jetzt eine Testsuite.** 101 Tests laufen bei jedem
  Push gegen einen echten Home-Assistant-Core. Sie decken unter anderem die
  Stundenvorhersage in beiden Nächten der Zeitumstellung ab, alle Sensoren,
  die Prüfung des API-Keys und dass der Key nie im Log oder im Diagnose-Download
  landet. An der Integration selbst ändert sich nichts.
- 🧪 Gegenprobe mit absichtlich eingebauten Fehlern: Die vier Fehler aus 0.12.0
  und 15 weitere werden erkannt.

### 📝 Dokumentation
- 📝 README: Hinweis auf die Testsuite für alle, die beitragen möchten.
- 📝 Ein Kommentar im Code nannte das angekündigte API-Feld `time` noch als
  künftigen Ersatz für die Rückrechnung der Stundenzeiten. Es wird bewusst
  nicht genutzt (seit 24.09.2026 entschieden).

## [0.12.1] - 2026-09-24
### 🐛 Behoben
- 🕒 **Ein geändertes Abfrageintervall gilt jetzt sofort.** Bisher speicherte
  der Optionsdialog den Wert, aber erst ein Neustart von Home Assistant hat ihn
  übernommen.
- 🕒 **Das bei der Einrichtung gewählte Intervall wird jetzt genutzt.** Es landete
  an einer Stelle, die beim Start nicht gelesen wurde — jede Installation lief
  mit 300 Sekunden, bis jemand den Optionsdialog öffnete.
- 🔑 **Ein falscher API-Key wird direkt am Formular gemeldet.** Einrichtung und
  erneute Anmeldung prüfen den Key jetzt gegen die API. Bisher legte ein
  Tippfehler die Integration trotzdem an, und der Dialog zur erneuten Anmeldung
  nahm den nächsten falschen Key genauso ungeprüft an. Ist die API nicht
  erreichbar, sagt das Formular das, statt einen ungeprüften Key zu speichern.
- 📝 **Ein API-Ausfall füllt nicht mehr das Log.** Jeder fehlgeschlagene Abruf
  stand bisher als Fehler im Log, bei einem nächtlichen Ausfall also rund
  hundertmal. Jetzt meldet Home Assistant den Ausfall einmal und die Erholung
  einmal; Einzelheiten gibt es auf Debug-Ebene.
- 🌐 **Klare Meldung, wenn die API kein JSON liefert** (etwa eine Wartungsseite):
  „API returned no JSON" statt des rätselhaften „HTTP error 200".

### 📝 Dokumentation
- 📝 Das README versprach, den API-Key jederzeit unter „Konfiguration" ändern zu
  können. Diesen Dialog gibt es nicht; ein neuer Key wird abgefragt, wenn die
  API den alten ablehnt. Die Beschreibung stimmt jetzt.

### ✅ Getestet
- 🧪 26 Prüfungen gegen HA 2026.9.3 mit `pytest-homeassistant-custom-component`:
  alle Fehlerfälle der Key-Prüfung (401, 403, 500, Verbindungsfehler, Timeout,
  `ok: false`, Unerwartetes), Intervall aus der Einrichtung und aus den
  Optionen samt Neuladen, erneute Anmeldung mit falschem und richtigem Key,
  Log-Ebenen und die JSON-Meldung. Gegenprobe mit 0.12.0: Dort bleibt das
  Intervall bei 600 wie bei 900 Sekunden auf 300, und ein falscher Key legt den
  Eintrag an.

## [0.12.0] - 2026-09-17
### 🔧 Geändert
- 🌐 **Die englischen Anzeigenamen sagen jetzt, was sie sind.** Vier Sensoren
  hießen auf einer englischsprachigen Instanz so, als wären sie Messwerte,
  obwohl drei davon Prognosen sind — dieselbe Verwechslung, die 0.7.0 auf der
  deutschen Seite behoben hat. Die deutsche Seite ist **nicht** betroffen.

  | Sensor | bisher | jetzt |
  | --- | --- | --- |
  | `rain` | Precipitation | Station precipitation today |
  | `tmax_today` | Max temperature today | Forecast rest of day max temperature |
  | `tmin_today` | Min temperature today | Forecast rest of day min temperature |
  | `rain_today` | Precipitation today | Forecast rest of day precipitation |

  Die sechs `station_today_*`-Sensoren hießen bereits „Station … today" und
  bleiben unverändert.

### ⚠️ Nach dem Update zu tun
- 🏷️ **Nur auf englischsprachigen Instanzen, und nur zur Kenntnis:** Die
  Entity-IDs bleiben, wie sie sind — `sensor.kraichtal_wetter_precipitation_today`
  heißt weiter so, nur der angezeigte Name ändert sich. Dashboards,
  Automationen und Templates laufen unverändert weiter.
  - **Warum nicht umbenannt:** Eine erzwungene Umbenennung kostet mehr, als ein
    klarerer Anzeigename einbringt — Home Assistant schreibt Verweise in
    eigenen Dashboards und Automationen nicht mit um. Das war die Lehre aus
    0.10.0 und gilt hier genauso.
  - **Folge:** Eine englische Neuinstallation bekommt IDs nach dem neuen Namen
    (`sensor.kraichtal_wetter_forecast_rest_of_day_precipitation`), eine
    bestehende behält die alten. Wer das angleichen will, benennt die Entität
    in Home Assistant selbst um.

### ✅ Getestet
- 🧪 `strings.json` und `translations/en.json` auf Gleichheit geprüft — daran
  scheitert sonst Hassfest (vgl. 0.5.7) — sowie auf denselben Schlüsselsatz wie
  `translations/de.json`.
- 🧪 Die 29 Prüfungen der Diagnose aus 0.11.0 erneut gegen HA 2026.9.2
  durchlaufen lassen.

## [0.11.0] - 2026-09-17
### ✨ Hinzugefügt
- 🩺 **Diagnose-Download.** Unter `Einstellungen → Geräte & Dienste → Kraichtal
  Wetter → ⋯ → Diagnose herunterladen` gibt es jetzt eine JSON-Datei mit dem
  Config-Entry, dem Zustand des Coordinators und der letzten Antwort der API.
  Das ist gedacht für Fehlerberichte: Bisher ließ sich eine Rohantwort nur
  beschaffen, indem man die API von Hand mit dem eigenen Schlüssel abfragte.
  - **Der API-Key steht nicht darin.** Redigiert werden alle drei Feldnamen,
    unter denen ihn frühere Versionen abgelegt haben (`key`, `api_key`,
    `apikey`), zusätzlich der Schlüssel *innerhalb* von Werten — eine
    Installation von vor 0.4.4 trägt ihn in der gespeicherten URL — und
    schließlich der Text einer gescheiterten Aktualisierung.
  - Die Datei nennt `key_in_url`, wenn der Eintrag den Schlüssel noch in der
    URL führt. Ein Leck ist das nicht, der Client trennt ihn vor jeder Anfrage
    ab; es erklärt nur einen Eintrag, der sonst merkwürdig aussieht.

### 📝 Dokumentation
- 📝 Alle Links im README sind jetzt absolut. Relative Ziele wie `](LICENSE)`
  lösen sich in der HACS-Ansicht gegen die Home-Assistant-URL auf und gehen ins
  Leere; beim Lizenz-Badge blieb außerdem das Bild leer.
- ⭐ Sterne- und Installations-Badge im README ergänzt. Der zweite liest die
  Home-Assistant-Analytics und zeigt bis zur Aufnahme in den HACS-Standard-
  katalog „no result".

### ✅ Getestet
- 🧪 29 Prüfungen der Diagnose gegen Home Assistant 2026.9.2: alle drei
  Schlüsselnamen, Schlüssel nur in der URL, Schlüssel im Fehlertext, Schlüssel
  verschachtelt in der API-Antwort, fehlender Schlüssel, fehlendes Intervall
  und die JSON-Serialisierbarkeit der Ausgabe.

## [0.10.0] - 2026-09-12
### ⚠️ Geändert (Breaking)
- 🏷️ **Die Entity-IDs folgen jetzt den Einstellungen von Home Assistant.** Die
  Integration fragt beim ersten Start nach dem Update ab, wie Home Assistant
  die Entitäten heute benennen würde, und übernimmt das — in der Sprache der
  Instanz und in dem Format, das seit Home Assistant 2026.8 für Entity-IDs
  einstellbar ist (Bereich, Etage, Gerät, Entität).
  - Auf einer deutschen Instanz wird aus
    `sensor.kraichtal_wetter_outdoor_temperature` wieder
    `sensor.kraichtal_wetter_aussentemperatur`, mit Bereich im Format
    entsprechend `sensor.garten_kraichtal_wetter_aussentemperatur`.
  - **Warum:** Die Umstellung auf englische IDs in 0.5.0 beruhte auf der
    Annahme, IDs seien sprachunabhängig. Das trifft auf aktuelle
    Home-Assistant-Versionen nicht zu — seitdem bekamen neu hinzugekommene
    Sensoren Namen nach dem Schema von Home Assistant, während die alten
    englisch blieben.
  - Die Umbenennung läuft **einmalig**. Die Recorder-Historie bleibt erhalten,
    Entitäten mit selbst vergebener ID bleiben unberührt.
  - **Eigene Dashboards, Automationen, Skripte und Templates müssen angepasst
    werden** — Home Assistant schreibt Verweise dort nicht mit um.

### ✅ Getestet
- 🧪 Umbenennung aus beiden Alt-Zuständen (englisch und vor 0.5.0), Format mit
  Bereich, selbst vergebene IDs, bereits korrekte IDs, englischsprachige
  Instanz sowie die Einmaligkeit über die Config-Entry-Version.

## [0.9.0] - 2026-09-12
### ✨ Hinzugefügt
- 🕒 **Stündliche Vorhersage** für die nächsten zwölf Stunden mit Temperatur,
  Regenwahrscheinlichkeit, Windgeschwindigkeit und Wetterlage. In einer
  Vorhersagekarte über `forecast_type: hourly` auswählbar. Eine Regenmenge
  und eine Windrichtung liefert die API je Stunde nicht.

### 🐛 Behoben
- 🔄 **Die Vorhersage in einem offenen Dashboard blieb stehen.** Home
  Assistant reicht eine neue Vorhersage nur an die Karte weiter, wenn die
  Entität ihre Abonnenten ausdrücklich benachrichtigt; der aktualisierte
  Zustand allein genügt nicht. Bisher kam die neue Vorhersage erst beim
  Neuladen der Seite an.
- 🌍 **Tagesvorhersage bei abweichender Zeitzone.** Der erste Vorhersagetag
  wird jetzt nach dem Kalendertag der API bestimmt (Europe/Berlin). Eine
  Instanz in einer anderen Zeitzone konnte kurz nach Mitternacht die ganze
  Vorhersage um einen Tag verschoben anzeigen.

### 🔧 Geändert
- 🚨 **Keine eigenen DWD-Warnungen.** Der Plan, die Einzelwarnungen der API
  auszuwerten, ist verworfen: Die mitgelieferte Integration „Deutscher
  Wetterdienst (DWD) Weather Warnings" holt dieselben Warnungen direkt beim
  DWD, inklusive Verhaltenshinweisen sowie Beginn und Ende als Zeitstempel.
  Der Sensor „Warnungen" bleibt als Anzahl; die README verweist auf die
  Integration.

### ✅ Getestet
- 🧪 Zeitrekonstruktion der Stundenwerte gegen beide Zeitumstellungen, den
  Mitternachtswechsel, Lücken in der Reihe und fehlende Beschriftungen.

## [0.8.0] - 2026-09-11
### ✨ Hinzugefügt
- 💨 **Neuer Sensor „Station heute Wind max"**
  (`sensor.kraichtal_wetter_station_max_wind_today`): der höchste an der
  Station gemessene Wind des Tages (`station_today.wind_max`).
- 🌬️ Die Tagesvorhersage enthält die **erwartete Spitzenböe** (`days[].gust`).
  An der aktuellen Wetterlage bleibt die Böe bewusst leer: `gust_max` ist die
  stärkste Böe des bisherigen Tages, keine aktuelle.
- 🌡️ **Attribut `source` an der Außentemperatur:** `live`, wenn der Wert
  gemessen ist, `forecast`, wenn die API mangels Messwert die Prognose
  einsetzt. Bisher war ein solcher Ersatzwert nicht von einer Messung zu
  unterscheiden.
- 🕒 **Attribut `time` an „Station heute Tmax", „Tmin" und „Böe"** mit der
  Uhrzeit des Extremwerts (`"15:53"`); an der Böe zusätzlich `beaufort`.
- 🌐 Attributnamen und -werte sind übersetzt („Quelle: Messung", „Uhrzeit").

### ✅ Getestet
- 🧪 Gegen Home Assistant 2026.9.2 mit einer echten API-Antwort, inklusive
  fehlender und leerer Felder, sowie mit Hassfest.

## [0.7.0] - 2026-09-11
### Behoben
- **Gemessener und vorhergesagter Niederschlag waren vertauscht.** Laut
  API-Dokumentation ist `rain` die an der Station *gemessene* Tagessumme,
  `rain_today` dagegen eine *Prognose*. Die Integration führte `rain` als
  „Niederschlag aktuell" und `rain_today` als aufsummierten Tageswert
  (`total_increasing`).
  - Folge: Jede Korrektur der Prognose nach unten wertete Home Assistant als
    Zählerreset und zählte neu hoch. Für den 5. September 2026 stehen so
    9,5 mm in der Langzeitstatistik von „Niederschlag heute" — gemessen
    wurden 3,4 mm.
  - `sensor.kraichtal_wetter_precipitation` (`rain`) ist jetzt
    `total_increasing`. Home Assistant führt ab dem Update eine fortlaufende
    Summe, aus der sich Monats- und Jahressummen bilden lassen; für die Zeit
    davor gibt es nur Mittel-, Min- und Maxwerte.
- **`tmax_today`, `tmin_today` und `rain_today` tragen keine State-Class
  mehr.** Alle drei sind Prognosen, und zwar für die *verbleibenden* Stunden
  des Tages — spät abends zeigen sie kaum mehr als die nächste Stunde. Home
  Assistant schließt Vorhersagen ausdrücklich von `measurement` aus. Die in
  0.5.5 festgehaltene Begründung, es handle sich um Tagesaggregate, war
  falsch.

### Geändert
- Deutsche Anzeigenamen sagen jetzt, was gemessen und was vorhergesagt ist:
  - „Niederschlag aktuell" → **„Station heute Niederschlag"**
  - „Niederschlag heute" → **„Prognose Resttag Niederschlag"**
  - „Maximale Temperatur heute" → **„Prognose Resttag Tmax"**
  - „Minimale Temperatur heute" → **„Prognose Resttag Tmin"**

  Entity-IDs und englische Namen bleiben unverändert — aus den englischen
  Namen entstehen die Entity-IDs neuer Installationen.
- Beispiel-Dashboard und README-Beispiel trennen gemessene Tageswerte und
  Prognose.

### Nach dem Update zu tun
- **Wer `sensor.kraichtal_wetter_precipitation_today` als „Regen heute"
  verwendet** — etwa in einer Bewässerungsautomation —, hat mit einer
  Prognose gearbeitet und sollte auf `sensor.kraichtal_wetter_precipitation`
  umstellen.
- Unter *Entwicklerwerkzeuge → Statistik* meldet Home Assistant für die drei
  Prognose-Sensoren, dass sie keine Statistikklasse mehr haben. Die alten
  Daten dort löschen — sie sind nicht aussagekräftig.

## [0.6.2] - 2026-09-11
### Geändert
- **Nur Dokumentation — die Integration selbst ist unverändert.** Das Update
  bringt kein neues Verhalten; an Entitäten, Konfiguration und Historie
  ändert sich nichts.
- README: Der „In Home Assistant öffnen"-Button steht jetzt unter Schritt 4
  der HACS-Installation, auf den er verweist. Vorher stand er über der
  Anleitung, obwohl er erst nach Download und Neustart funktioniert — bis
  dahin kennt Home Assistant die Integration noch nicht.
- README und Lovelace-Beispiel: `refresh_interval` aus der Verlaufskarte
  (`history-graph`) entfernt. Die Option ist in der Home-Assistant-
  Dokumentation der Karte nicht mehr aufgeführt.

## [0.6.1] - 2026-09-09
### Geändert
- **Das Repository heißt jetzt `ha-kraichtal-wetter` (vorher
  `kraichtal-wetter-hacs`).** HACS lässt „HACS" im Repository-Namen nicht zu,
  um Verwechslungen mit dem offiziellen Projekt zu vermeiden — die
  Einreichung für den Standardkatalog wurde deshalb zurückgewiesen.
  - **Für bestehende Installationen ändert sich nichts:** Domain
    (`kraichtal_wetter`), Ordnername, Entity-IDs, Config-Entry, API-Key und
    Recorder-Historie sind unberührt. GitHub leitet die alte Adresse dauerhaft
    weiter (verifiziert: HTTP 301 auf den neuen Namen).
  - Findet HACS keine Updates mehr, hilft es, das benutzerdefinierte
    Repository einmal zu entfernen und unter der neuen URL wieder
    hinzuzufügen. Die Integration bleibt dabei installiert.
- `documentation` und `issue_tracker` im Manifest sowie die Badges und die
  Installationsanleitung in der README zeigen auf die neue Adresse.

## [0.6.0] - 2026-09-08
### Hinzugefügt
- **Diagnose-Sensor „API-Status"** am Gerät. Steht bei erfolgreichem Abruf auf
  `ok`, sonst auf dem Grund des Fehlschlags; der vollständige Text liegt im
  Attribut `last_error`. Er bleibt bewusst verfügbar, während alle anderen
  Entitäten bei einem Ausfall auf „nicht verfügbar" gehen — genau dann ist die
  Ursache gefragt.
- Die Wetter-Entität liefert jetzt zusätzlich **Taupunkt** und **gefühlte
  Temperatur** (`native_dew_point`, `native_apparent_temperature`). Beide Werte
  kamen längst in `current` an und wurden nur nicht durchgereicht.
- Die Tagesvorhersage enthält die **erwartete Regenmenge**
  (`native_precipitation` aus `days[].rain`), passend zur Anzeige in den
  Vorhersagekarten.
- `docs/API.md` dokumentiert, was die Integration von der API nutzt, was
  bewusst nicht — und führt den Backlog (`hours` für eine stündliche
  Vorhersage, `alerts` für ausführliche Warnungen, `temp_source`,
  ETag/`If-None-Match`, weitere `station_today`-Felder).

### Geändert
- **Der Abruf ist auf die tatsächlich benötigten Sektionen eingegrenzt**
  (`?section=current,days`). Ohne diesen Parameter liefert die API alle elf
  Sektionen, darunter Klimastatistik, Modellvergleiche und Stundenreihen, die
  die Integration nie ausgewertet hat. `meta` ist immer enthalten, der Anker
  `meta.generated` für die Vorhersagedaten bleibt also verfügbar.
- **Fehlermeldungen der API werden durchgereicht statt verworfen.** Bisher
  wurde jeder `ok: false`-Fall zu „API returned an unsuccessful response"
  verallgemeinert; jetzt steht der Klartext der API (`error`) im Fehler. Für
  die dokumentierten Status-Codes 400/404/405/500 wird zusätzlich die
  Bedeutung ergänzt statt nur der nackten Zahl.
- `AGENTS.md` hält fest, dass Neuerungen **vorab gegen die API-Dokumentation**
  zu prüfen sind — mit der Icon-Fehlzuordnung aus 0.5.4 als Beispiel, wohin
  das Ableiten aus dem Augenschein führt.

## [0.5.9] - 2026-09-08
### Geändert
- **Das Abfrageintervall hat jetzt eine Untergrenze von 300 Sekunden.** Die
  API-Dokumentation stellt klar, dass die Antwort serverseitig fünf Minuten
  zwischengespeichert wird — häufigere Abfragen liefern nachweislich dieselben
  Daten (`meta.cached: true`) und belasten nur den Betreiber. Bisher ließ
  `cv.positive_int` jeden Wert ab 1 Sekunde zu.
  - Einrichtungs- und Optionsdialog lehnen kleinere Werte ab, statt sie
    stillschweigend anzuheben, und erklären den Grund als Feldhinweis.
  - Bestandseinträge, die vor dieser Version einen kleineren Wert gespeichert
    haben, werden beim Start auf 300 Sekunden angehoben — mit einem
    entsprechenden Log-Eintrag. Das Schema erreicht einen bereits
    gespeicherten Wert sonst nie.

### Bestätigt
- Die `ICON_MAP` stimmt exakt mit der Symboltabelle der offiziellen
  API-Dokumentation überein (19 von 19 Codes, keine Abweichung).

## [0.5.8] - 2026-09-08
### Behoben
- **Hassfest-Validierung schlug in 0.5.7 fehl.** Die in 0.5.7 ergänzten
  Dialogtexte enthielten die Antrags-URL als Literal; Hassfest lehnt URLs in
  Übersetzungsstrings ab und verlangt stattdessen `description_placeholders`.
  Die Texte enthalten jetzt nur noch den Platzhalter `{apply_url}`, den der
  Config-Flow aus `APPLY_URL` (neu in `const.py`) füllt. Der Link im Dialog
  bleibt unverändert sichtbar und klickbar.

  Für Nutzer war 0.5.7 zur Laufzeit unauffällig — Home Assistant hätte den Link
  normal dargestellt. Betroffen war die Konformitätsprüfung, die Voraussetzung
  für die Aufnahme in den HACS-Standardkatalog ist.

## [0.5.7] - 2026-09-08
### Hinzugefügt
- README erklärt, wo es einen API-Key gibt
  (https://kraichtal-wetter.de/dashboard/apply.php), inklusive der drei
  Formularfelder und wofür sie da sind.
- Der Einrichtungsdialog verlinkt das Antragsformular jetzt direkt — dort, wo
  nach dem Key gefragt wird, statt nur in einer README, die viele nie öffnen.
  Der Reauth-Dialog ebenfalls: Wer dort landet, braucht unter Umständen genau
  einen neuen Schlüssel.

### Geändert
- **Das API-Key-Feld ist bei der Einrichtung nicht mehr optional.** Die
  Beschriftung „(optional)" war irreführend: Ohne Key antwortet die API mit
  401, was `ConfigEntryAuthFailed` auslöst — eine Einrichtung ohne Key war
  also abgeschlossen und landete unmittelbar im Reauth-Dialog. Bestehende
  Einträge sind nicht betroffen, das Schema greift nur bei Neueinrichtung.

## [0.5.6] - 2026-09-08
### Hinzugefügt
- Neuer Icon-Code `fog` → `fog`. Nebel wurde bei der Quelle bisher vor der
  Ausgabe auf `cloud` reduziert und ist ab deren nächstem Deploy ein eigener
  Code. Die Zuordnung ist vorab ergänzt, damit der Übergang ohne
  „Unbekannt"-Phase verläuft.

### Behoben
- `storm` und `sunstorm` standen auf `lightning` (Gewitter ohne Niederschlag),
  liefern aber beide Regen — jetzt `lightning-rainy`. Damit landen alle vier
  Gewittercodes auf `lightning-rainy`.

### Geändert
- `ICON_MAP` beruht nicht mehr auf dem aus dem Dashboard rekonstruierten
  SVG-Register, sondern auf der vom API-Autor bestätigten Zuordnung, abgeglichen
  gegen die erzeugende Funktion. Die bisherige Herleitung „so wie das Icon
  gezeichnet ist" war genau die Ursache der beiden obigen Fehlzuordnungen:
  `storm` ist nicht das trockene, sondern das *schwächste* Gewitter, und
  `storm-rain` ist der Normalfall. Der Kommentar über der Tabelle warnt jetzt
  ausdrücklich davor, Einträge wieder aus dem Symbol abzuleiten.
- README hält fest, welche HA-Wetterlagen diese Quelle grundsätzlich nicht
  liefern kann (`hail`, `windy`, `windy-variant`, `snowy-rainy`, `lightning`,
  `exceptional`), damit ein fehlender Zustand nicht für einen Integrationsfehler
  gehalten wird.

## [0.5.5] - 2026-09-08
### Hinzugefügt
- `wind_dir` hat jetzt `device_class: wind_direction` und
  `state_class: measurement_angle`. Der Grund, aus dem der Sensor bisher ohne
  State-Class blieb — der Mittelwert einer zirkulären Größe über 0°/360° ist
  sinnlos — ist genau das, was `measurement_angle` löst: Home Assistant
  bildet einen zirkulären Mittelwert, ein um Nord pendelnder Wind mittelt
  also nicht mehr auf Süd. Damit entsteht für die Windrichtung erstmals eine
  brauchbare Langzeitstatistik. HA erzwingt diese Kombination: zu
  `wind_direction` ist keine andere State-Class und keine andere Einheit als
  `°` zulässig.

### Geändert
- Nur Kommentar, kein Verhalten: an `rain_today` steht jetzt, warum
  `total_increasing` dort korrekt ist und die Recorder-Warnung „state is not
  strictly increasing" kein Grund ist, das zu ändern.

### Bekannt
- Die übrigen „today"-Sensoren (`tmax_today`, `tmin_today`,
  `station_today.*`) sind Tagesaggregate und damit streng genommen keine
  Messwerte „in present time", wie es die Definition von `measurement`
  verlangt. Die HA-Doku nennt für Tages-Min/Max keine Alternative, und ein
  Entfernen der State-Class würde die bereits aufgezeichnete
  Langzeitstatistik dieser Entitäten entwerten. Sie bleiben daher auf
  `measurement`; der einzige praktische Nachteil ist eine wenig aussagekräftige
  `mean`-Statistik.

## [0.5.4] - 2026-09-08
### Behoben
- `ICON_MAP` folgt jetzt durchgehend einer Regel, statt drei Einträge
  abweichen zu lassen. Maßgeblich ist, was das jeweilige Icon tatsächlich
  zeichnet: Der Sonnen-/Mondanteil eines `sun*`/`moon*`-Codes ist kein
  eigenes Wetter und entfällt, die Niederschlagsart entscheidet; zeichnet ein
  Icon Blitz *und* Tropfen, behält die Bedingung beides. Konkret geändert:
  - `sunsnow`: `snowy-rainy` → `snowy` (in 0.5.3 falsch ergänzt — das Icon
    enthält ausschließlich Schneeflocken, keinen Regentropfen; `snowy-rainy`
    bedeutet in HA Schneeregen).
  - `sunstorm`: `lightning-rainy` → `lightning` (Icon zeigt Sonne, Wolke und
    Blitz, aber keine Tropfen).
  - `storm-rain`: `pouring` → `lightning-rainy` (Icon zeigt Blitz *und*
    Tropfen; der Blitz ging in der Bedingung bisher verloren).
  Die beiden letzten Einträge stammen aus der Zeit vor 0.5.3 und waren mit
  `storm` → `lightning` bzw. `storm-svr` → `lightning-rainy` nicht vereinbar:
  gleiche Bildzusammensetzung, unterschiedliche Bedingung. Die Regel steht
  jetzt als Kommentar über `ICON_MAP`, damit sie bei künftigen Ergänzungen
  nicht wieder auseinanderläuft.

## [0.5.3] - 2026-09-07
### Behoben
- `ICON_MAP` in `weather.py` deckte nur 9 der tatsächlich möglichen API-Icons
  ab, u. a. fehlten `sun` und `moon` für klaren Himmel — dadurch stand die
  aktuelle Wetterlage bei Sonnenschein bzw. klarer Nacht auf `unknown`
  (in der UI „Unbekannt"), genau wie im „Bekannt"-Abschnitt von 0.5.2
  angekündigt. Die vollständige Icon-Liste wurde gegen das SVG-Icon-Register
  des öffentlichen Dashboards (`const I = {...}` auf
  kraichtal-wetter.de/dashboard/) verifiziert und deckt jetzt alle 18 dort
  registrierten Codes ab: neu hinzugekommen sind `sun` → `sunny`,
  `moon` → `clear-night`, `drizzle` und `sunrain` → `rainy`,
  `storm-svr` → `lightning-rainy`, `snow-lgt`/`snow`/`snow-hvy` → `snowy`
  sowie `sunsnow` → `snowy-rainy`.

### Bekannt
- Nebel, Hagel und Wind haben im Dashboard-Icon-Register kein eigenes Icon
  und bleiben daher weiterhin unabgedeckt — dafür existiert offenbar kein
  API-Icon-Code, keine geratene Bedingung.

## [0.5.2] - 2026-08-28
### Behoben
- Wetterlage stand nachts sowie an einzelnen Vorhersagetagen auf `unknown`
  bzw. `condition: null`. Ursache: `ICON_MAP` in `weather.py` deckte nicht
  alle von der API gelieferten Icon-Codes ab — `_condition()` gab für einen
  unbekannten Code bewusst `None` zurück (kein Bug, sondern die 0.5.0-Absicht,
  keine falsche Bedingung zu raten), aber die fehlenden Codes wurden nie
  ergänzt. Live gegen die Produktions-API verifiziert: `mooncloud` (Nacht-
  Pendant zu `suncloud`) für die aktuelle Bedingung sowie `rain` und
  `rain-hvy` für die Tagesvorhersage. Alle drei sind jetzt auf
  `partlycloudy`, `rainy` bzw. `pouring` gemappt.
- Ein unbekannter Icon-Code wird jetzt einmalig als `WARNING` geloggt statt
  ausschließlich als `DEBUG` (das nur sichtbar ist, wenn Debug-Logging für
  die Integration bereits vorher aktiviert wurde). Wiederholungen desselben
  Codes bleiben `DEBUG`, um das Log bei einem dauerhaft unbekannten Code
  nicht mit einem Eintrag pro Abrufintervall zu fluten.

### Bekannt
- `ICON_MAP` deckt weiterhin nur die bisher tatsächlich beobachteten
  API-Icons ab (6 von 15 möglichen HA-Wetterbedingungen). Insbesondere für
  klaren Himmel (`sunny`/`clear-night`) gibt es noch keinen Icon-Code im
  Mapping — ein wolkenloser Tag oder eine klare Nacht zeigt bis dahin
  weiterhin `unknown`, jetzt aber sichtbar per `WARNING` statt lautlos.
  Schnee, Nebel, Hagel und Wind sind ebenfalls noch nicht abgedeckt.

## [0.5.1] - 2026-08-19
### Geändert
- **Der API-Key wird jetzt als `X-API-Key`-Header übertragen statt als `key`-Query-Parameter.** Damit ist die Ursache des Log-Lecks beseitigt statt nur abgefangen: `aiohttp.ClientResponseError` bettet die Request-URL in seine String-Repräsentation ein, Header dagegen nicht. Der Key kann so über keinen Traceback, keine Exception-Chain und kein Debug-Logging der HTTP-Ebene mehr austreten — auch nicht über Code, der erst künftig hinzukommt.
  - Ein in der konfigurierten URL hinterlegter Key (`key`, `api_key`, `apikey`) wird beim Start ausgelesen und ebenfalls in den Header verschoben; die URL wird davon bereinigt. Kein Codepfad setzt den Key noch in eine URL.
  - Bewusst **ohne** Rückfall auf den Query-Parameter: Genau dieser Pfad wäre der undichte. Sollte der Header serverseitig entfallen, quittiert die API das mit 401 und der Reauth-Dialog geht auf — sichtbar statt still.
  - Die defensiven Vorkehrungen aus 0.4.5 (kein `err` im Log, `from None`) bleiben als zweite Ebene bestehen.
- `AUTH_ERROR_STATUSES` gegen die API verifiziert: 401 bei fehlendem, 403 bei ungültigem Key — beide lösen den Reauth-Flow aus.

## [0.5.0] - 2026-08-19
### Geändert (Breaking)
- **Entity-IDs der Sensoren umgestellt.** Bisher erzeugte Home Assistant sie aus den fest im Code stehenden deutschen Namen (`sensor.kraichtal_wetter_boen_max`, `sensor.kraichtal_wetter_gefuhlt`). Die Namen liegen jetzt in `translations/`, wodurch die IDs aus den sprachunabhängigen englischen Namen entstehen (`sensor.kraichtal_wetter_max_gust`, `sensor.kraichtal_wetter_feels_like`). Vollständige Zuordnung in der README.
  - Bestehende Entitäten werden beim ersten Start automatisch umbenannt, die Recorder-Historie bleibt damit erhalten. Entitäten, deren ID von Hand geändert wurde, bleiben unangetastet.
  - **Eigene Dashboards, Automationen, Skripte und Templates müssen manuell angepasst werden** — Home Assistant schreibt Verweise dort nicht mit um.
- Sensornamen werden über `translation_key` aufgelöst; die Anzeige folgt jetzt der Home-Assistant-Sprache (Deutsch und Englisch enthalten) statt fest deutsch zu sein.
- **Die Wetter-Entität ist jetzt die primäre Entität des Geräts** und heißt `weather.kraichtal_wetter` statt `weather.kraichtal_wetter_forecast`; als Anzeigename trägt sie nur noch „Kraichtal Wetter". Sie wird von derselben automatischen Umbenennung erfasst wie die Sensoren.

## [0.4.5] - 2026-08-19
### Behoben
- Sicherheitsfix (Nachtrag zu 0.4.4): Der API-Key konnte weiterhin über die Exception-Chain austreten. `UpdateFailed` wurde mit `from err` geworfen, wodurch die ursprüngliche `ClientResponseError` als `__cause__` erhalten blieb — inklusive der vollständigen URL mit `key`-Parameter in ihrer String-Repräsentation. Wird die Kette irgendwo mit `exc_info=True` ausgegeben, landet der Key doch im Log. Jetzt `from None`.
- Reauth-Flow war nicht erreichbar: HTTP 401/403 wurde als `UpdateFailed` behandelt, sodass ein ungültiger API-Key nur endlos Fehler protokollierte, statt den vorhandenen „API-Key aktualisieren"-Dialog zu öffnen. Diese Status-Codes lösen nun `ConfigEntryAuthFailed` aus.
- `DataUpdateCoordinator` wird mit `config_entry=entry` erzeugt — ohne diese Zuordnung kann der Coordinator den Reauth-Flow gar nicht starten.
- Ungültige Wetterbedingung: `"sunstorm"` war auf `"storm"` gemappt, was keine gültige Home-Assistant-Bedingung ist und in der UI nicht dargestellt wurde. Jetzt `"lightning-rainy"`.
- Forecast-Cache wurde nie invalidiert: Die Invalidierung hing an `async_update()`, das bei `CoordinatorEntity` wegen `should_poll = False` nie aufgerufen wird. Die Vorhersage blieb dadurch dauerhaft auf dem ersten Abruf stehen (die aktuellen Messwerte waren korrekt, was den Fehler verdeckt hat). Läuft jetzt über `_handle_coordinator_update()`.
- Forecast-Zeitzone: Der UTC-Offset `+00:00` wurde unabhängig von der tatsächlichen Zeitzone von `meta.generated` fest an den Zeitstempel gehängt. Umgestellt auf `dt_util.start_of_local_day()` pro Tag, wodurch auch Sommerzeit-Wechsel korrekt behandelt werden.
- `translations/de.json` und `translations/en.json` ergänzt. Home Assistant lädt bei Custom Integrations zur Laufzeit ausschließlich `translations/`; die Texte aus `strings.json` waren in der Oberfläche wirkungslos.
- Entity-IDs in README und Lovelace-Beispiel korrigiert: Dokumentiert waren durchgängig die API-Feldnamen (`sensor.kraichtal_wetter_temp`), tatsächlich erzeugt Home Assistant die IDs aus den deutschen Anzeigenamen (`sensor.kraichtal_wetter_aussentemperatur`). Betraf alle 22 Sensoren.

### Hinzugefügt
- `state_class` für alle numerischen Sensoren, damit Home Assistant Langzeitstatistiken aufzeichnet (`measurement`, für `rain_today` `total_increasing`). `wind_dir` bleibt bewusst ohne, da Mittelwerte über den 0°/360°-Übergang keine sinnvollen Werte ergeben.
- Passende `device_class`-Angaben für Wind, Solarstrahlung und Niederschlag; Einheiten und Geräteklassen durchgängig über HA-Enums statt String-Literale.
- `.gitignore` (u. a. `__pycache__/`).
- `country: "DE"` in `hacs.json` — laut HACS-Aufnahmekriterien anzugeben, wenn ein Repository nur ein einzelnes Land bedient.
- `.github/workflows/validate.yml`: HACS-Action und Hassfest, beides Voraussetzung für die Aufnahme in den HACS-Standardkatalog.
- `LICENSE` (MIT) — bis dahin galt trotz öffentlichem Repository das Standard-Urheberrecht, eine Nachnutzung war damit formal nicht gestattet. Die HACS-Action prüft inzwischen auf eine Lizenz.
- `issue_tracker` im Manifest — Pflichtfeld der HACS-Manifestprüfung, fehlte bisher.

### Behoben (Build)
- Manifest-Keys nach Hassfest-Vorgabe sortiert (`domain`, `name`, danach alphabetisch).
- `actions/checkout` von v4 auf v5 gehoben; v4 löste die Node-20-Deprecation-Warnung der GitHub-Runner aus.

### Entfernt
- `custom_components/kraichtal_wetter/README.md`: wurde von nichts ausgeliefert (HACS rendert das Root-README), enthielt die veralteten Entity-IDs und beschrieb eine YAML-Konfiguration über `configuration.yaml`, die die Integration nie unterstützt hat — ein dort hinterlegter API-Key wurde wirkungslos ignoriert.
- `scripts/generate_logo.py`: nicht lauffähig (schrieb nach `custom_components/kraichtal_wetter_api/`, das seit 0.2.0 nicht mehr existiert), benötigte ein nirgends deklariertes Pillow und erzeugte redundante Kopien der Brand-Icons.

### Geändert
- Unbekannte Icon-Namen liefern jetzt `None` statt `"sunny"` — eine unbekannte Bedingung wurde vorher als „sonnig" ausgegeben. Unbekannte Icons werden auf Debug-Level protokolliert.
- Überflüssiges `async_setup` und ein zu breites `except Exception` in `async_setup_entry` entfernt; letzteres hätte `ConfigEntryAuthFailed` beim Setup verschluckt.
- HTTP-Timeout als `aiohttp.ClientTimeout` statt als nackter Zahl; Response wird als Context-Manager verwendet.
- Entitäten nutzen `_attr_has_entity_name` (bestehende Entity-IDs bleiben unverändert).

## [0.4.4] - 2026-08-13
### Behoben
- Sicherheitsfix: API-Key konnte bei HTTP-Fehlern über `home-assistant.log` geleakt werden, da `aiohttp.ClientResponseError` die vollständige Request-URL (inkl. `key`-Query-Parameter) in seiner String-Repräsentation enthält. `coordinator.py` loggt seitdem nur noch Status und `err.message` statt die Exception selbst. (Unvollständig — siehe 0.4.5.)

## [0.4.3] - 2026-08-11
### Geändert
- README: Hinweis unter dem „In Home Assistant öffnen"-Button ergänzt, dass der Browser die Instanz-URL merkt und diese bei geändertem Port (z. B. Standard-Port 80 statt `:8123`) über das Stift-Symbol auf der my.home-assistant.io-Seite korrigiert werden muss.

## [0.4.2] - 2026-08-11
### Hinzugefügt
- `brand/`-Ordner vervollständigt: 8 Brand-Bilder (icon/logo + `@2x`-Varianten + `dark_*`-Varianten) für lokale Auslieferung über die Brands Proxy API (HA 2026.3+).
- README um `HACS-Custom`-Badge und Installationsanleitung über HACS inkl. „In Home Assistant öffnen"-Button ergänzt.

## [0.4.1] - 2026-07-17
### Hinzugefügt
- `hacs.json` im Repository-Root für korrekte HACS-Erkennung hinzugefügt.

### Entfernt
- Ungenutzte Bilddateien `logo.png` und `dark_logo.png` aus dem Integration-Root entfernt (nur `brand/` wird verwendet).
- Ungenutzte `logo.svg` aus dem Repository-Root entfernt.

## [0.4.0] - 2026-07-17
### Geändert
- Forecast-Implementierung auf `async_forecast_daily()` umgestellt (deprecated `forecast` Property entfernt).
- Forecast-Felder auf `native_`-Präfix umgestellt (`native_temperature`, `native_templow`, `native_wind_speed`).
- `native_temperature_unit` und `native_pressure` als Properties hinzugefügt.
- `wind_bearing` und `native_wind_speed` als separate Properties hinzugefügt.

### Behoben
- Forecast-Datum wird nun korrekt aus `meta.generated` + Tages-Index generiert (RFC 3339 UTC).
- API liefert kein `date`-Feld im `days`-Array – jetzt aus `meta.generated` berechnet.
- Forecast-Caching eingeführt; Cache wird bei Coordinator-Update invalidiert.

## [0.3.0] - 2026-07-17
### Geändert
- `iot_class` von `local_polling` zu `cloud_polling` korrigiert.
- Unnötigen `importlib`-basierten Platform-Import entfernt (`async_forward_entry_setups` übernimmt dies).
- Beim ersten Refresh wird nun `ConfigEntryNotReady` statt `UpdateFailed` geworfen, sodass HA den Setup-Vorgang automatisch erneut versucht.
- Custom Attributes auf dem `DataUpdateCoordinator` (`entry_id`, `api_url`) entfernt; `entry` wird stattdessen über `hass.data` weitergegeben.
- Redundantes `available`-Property in `KraichtalWetterSensor` entfernt (wird von `CoordinatorEntity` geerbt).
- Deprecated `CONNECTION_CLASS` im Config Flow entfernt.
- Unbenutzte Imports in `coordinator.py` bereinigt.
- URL-Key-Anhänge-Logik durch korrekte URL-Parsung via `urllib.parse` ersetzt.

### Hinzugefügt
- Reauth-Flow: API-Key kann über die UI aktualisiert werden, wenn der aktuelle nicht mehr funktioniert.
- Options Flow: Abfrageintervall (`scan_interval`) kann nach der Installation geändert werden.
- Null-Schutz in `weather.py` für `coordinator.data` und `current`.
- `native_wind_speed_unit_of_measurement` in der Weather-Entität gesetzt.
- Forecast verwendet `date`-Feld der API als `datetime` (funktionierte nicht korrekt, siehe 0.4.0).
- Eindeutige `unique_id` zur Vermeidung doppelter Konfigurationen.

### Entfernt
- Unnötiges `import_executor` aus `manifest.json` entfernt.

## [0.2.3] - 2026-07-14
### Geändert
- Icon hinzugefügt

## [0.2.2] - 2026-07-14
### Geändert
- Rebranding finalisiert
- Release ready

## [0.2.1] - 2026-07-14
### Geändert
- Rebranding finalisiert
- Release ready

## [0.2.0] - 2026-07-14
### Geändert
- Integration umbenannt und als `Kraichtal Wetter` angezeigt.
- Alle `kraichtal_wetter`-Entitäten werden nun als ein Gerät in der Integrationen-Übersicht gruppiert.
- Erweiterung der Sensorabdeckung um zusätzliche API-Felder wie `dewpoint`, `wind_dir`, `tmax_today`, `tmin_today`, `rain_today`, `warnings`, `obs_date`, `obs_time`, `realtime` und `station_today.*`.
- Fix: Nested current-Felder über `station_today.*` korrekt aufgelöst.

## [0.0.2] - 2026-07-14
### Geändert
- Konfigurationsfeld von `api_key` zu `key` umgestellt (abwärtskompatibel).
- Korrekte Anhängung des API-Parameters `key=` an die URL.
- Integration-Icon als `logo.png` hinzugefügt.

## [0.0.1] - 2026-07-14
### Hinzugefügt
- Erste Version der Home Assistant Custom Integration für die Kraichtal Wetter API.
- Unterstützung einer `config_flow`-basierten Einrichtung.
- Erste Sensor-Entitäten und `weather.kraichtal_wetter_forecast`.

