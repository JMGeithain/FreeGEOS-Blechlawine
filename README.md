# Blechlawine für FreeGEOS

**Hilfe neu gesetzt (2. Januar 2027):** Inhaltsverzeichnis mit eingerückten blauen Pfeilen, Schrift und Abstände wie in den Originalhilfen. Die Taste F1 und das Fragezeichen öffnen sie wie bisher. Am Programm ändert sich nichts, es genügt, `fertig/BLECHH.000` nach `USERDATA\HELP` zu kopieren. Der Text steht in `hilfe/blechlawine.txt`, gebaut wird mit
`python3 tools/hilfe.py hilfe/blechlawine.txt "Blechlawine Hilfe" fertig/BLECHH.000`.

Ein Denkspiel auf dem Parkplatz: Alles ist zugeparkt, und alle wollen hinaus.
Wer die Autos in der richtigen Reihenfolge vorwärts oder rückwärts losschickt,
macht den Platz frei. Dachs Willi, der Parkwächter, regelt den Verkehr, und auf
einem der Autodächer sitzt eine Katze.

Ein eigenständiges Spiel mit eigenen Figuren, Bildern und Parkplätzen.

![Spiel in FreeGEOS](bilder/blechlawine.gif)

| 1024 x 768 | VGA 640 x 480, 16 Farben |
|---|---|
| ![1024 x 768](bilder/spiel.png) | ![VGA](bilder/vga-16-farben.png) |

## Installation

`fertig/blech.geo` in den Ordner `WORLD` kopieren und **Blechlawine** öffnen.
`blechec.geo` ist die Fehlerprüf-Version.

## Regeln

- Ein Auto fährt nur vorwärts oder rückwärts, und zwar so weit, bis etwas im Weg
  ist oder es den Platz verlässt.
- Hecken, Zäune und Mauern am Rand versperren die Ausfahrt, Kübel den Weg.
- Manchmal muss ein Auto erst zur Seite rangieren, damit ein anderes hinauskommt.
- Auf der Straße fahren die Autos von selbst zur Schranke.
- Drei Sterne gibt es ohne Tipp mit höchstens so vielen Zügen wie das Ziel, zwei
  mit bis zu drei Zügen mehr.

48 Parkplätze mit 3 bis 32 Autos: 1 bis 16 im Sommer, 17 bis 32 am Strand, 33 bis
48 im Winter. Offen ist immer der erste ungelöste und die zwei danach.

## Bedienung

| Eingabe | Wirkung |
|---|---|
| Klick auf die vordere / hintere Hälfte | in diese Richtung losfahren (der Pfeil zeigt es) |
| Auto mit der Maus ziehen | ebenso |
| Pfeiltasten | Auto auswählen |
| Leertaste oder Eingabe, dann Pfeiltaste | Auto fassen und losfahren, Esc lässt es los |
| Z, Rücktaste | Zug zurücknehmen (bis zu 100) |
| H | Tipp |
| L | Lösung vorführen, Klick: selbst weitermachen |
| N, F2 | Platz von vorn |
| P | Parkplatz auswählen |
| V / T | volle Fenstergröße / Töne ein, aus |

Der Spielstand steht in `USERDATA\BLECH.DAT`, in der `GEOS.INI` stehen unter
`[Blechlawine]` nur drei kurze Optionen.

## Quelltext

| Datei | Inhalt |
|---|---|
| `blech.goc` | Klassen, Menüs, Zustand, Nachrichten – **hier anfangen** |
| `bllogik.goh` | Spielablauf, Zurücknehmen, Tipp, Eingaben |
| `blregel.goh` | der Parkplatz und was erlaubt ist |
| `blfahr.goh` | wie die Autos fahren: Platz, Straße, Schranke |
| `blbeweg.goh` | Dachs, Katze, Schmetterling, Konfetti |
| `blbild.goh` | Landschaft, Platz und was sich geändert hat |
| `bltafel.goh` | Leiste, Knöpfe, Sprechblase, Tafel |
| `blmal.goh`, `blasm.h` | Bilder im Speicher zusammensetzen |
| `blton.goh` | Klänge |
| `datei.goh` | Datenblöcke in `USERDATA\BLECH.DAT`; in mehreren Programmen gleich |
| `bllevel.goh` | die Parkplätze, erzeugt von `tools/level.c` |
| `blsprite.goh`, `blicon.goh` | erzeugt von `tools/make_sprites.py`, `make_icon.py` |

Die Autos rechnet `tools/autos.c` aus kleinen Raummodellen, in 13 Richtungen und
vier Größen; der Lack wird erst im Spiel eingefärbt. Alle Texte liegen in
Ressourcen (ResEdit), Schrift ist die Systemschrift. Kennung `BLEC`,
Hersteller-ID 16506.

`tools/pruefe.sh` prüft auf dem PC, ob alle Parkplätze aufgehen und ob der Verkehr
im Fluss bleibt, mit denselben Quelldateien wie das Spiel.

## Bauen

```
copy Blech %LOCAL_ROOT%\Appl\Blech
cd %LOCAL_ROOT%\Appl\Blech
mkmf
pmake depend
pmake blechec.geo
pmake blech.geo
```

## Geprüft

In FreeGEOS (CI-latest, Dezember 2026) unter DOSBox 0.74 mit 60 000 Zyklen: 1024 x 768
mit 64K und 256 Farben, 1280 x 1024 mit 256 Farben, VGA 640 x 480 mit 16 Farben. Auf dem
Fehlerprüf-Kernel: Maus, Tastatur, 580 zufällige Eingaben, Beenden. Alle 48
Parkplätze gehen auf; der Verkehr wurde auf jedem 40-mal ohne Stau nachgerechnet.
Die Klänge sind angehört und in Ordnung.

## Version 1.0.3 (29. Dezember 2026)

Logo-GString im Info-Fenster mit `GSEndString()` abgeschlossen; behebt Schraffur und Diagonale beim wiederholten Öffnen des Info-Fensters.

## Version 1.0.2 (28. Dezember 2026)

Info-Fenster ergänzt: „Programmiert mit Hilfe von KI (Muse, ChatGPT und Claude)“. Übrige Info-Inhalte, Logo und ESC/OK unverändert; nur die Patch-Version ist erhöht.

2026 © Johannes Möller, Syhra – Apache-Lizenz 2.0
