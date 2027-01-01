# Katalognachweise vom 1. Januar 2027 · 16:50 UTC

Für alle [217 Kombinationen aus LDraw-Teil und Farbe](evidence.csv) wurden die Rebrickable-Felder mit sechs zusammengehörigen Tabellen neu berechnet. Der [Vergleich](recheck-diff.csv) enthält jede Änderung gegenüber dem [früheren Nachweis](baseline-36be371/evidence.csv).

| Ergebnis | Anzahl |
|---|---:|
| Eindeutige Zuordnung mit mindestens einem regulären Set | 207 |
| Eindeutige Zuordnung ohne reguläres Set | 9 |
| Keine formgleiche Zuordnung | 1 |
| **Geprüfte Kombinationen** | **217** |

Bei 166 Kombinationen steigt die Setzahl, bei 51 bleibt sie gleich. Keine Kombination verliert ihren Nachweis oder erhält erstmals einen. Für 4032a in Farbe 330 ist das erste Beispiel jetzt 11519-1. Das frühere Beispiel 31222-1 ist weiterhin enthalten. Alle bisherigen Beispielsets wurden im neuen Stand wiedergefunden.

Die [97 Zeilen der beiden Studien](../studies/catalog.csv) stimmen einzeln mit dem vollständigen Nachweis überein. Alle 97 haben einen positiven Setnachweis. Bei 76 davon steigt die Setzahl. Die Modelle und Stückzahlen bleiben unverändert.

## Herkunft der Daten

Quelle der sechs komprimierten Originaldateien ist [Rebrickable](https://rebrickable.com/downloads/). Es gelten die [Nutzungsbedingungen der Quelle](https://rebrickable.com/terms/). Die [Abrufdaten](downloads.csv) geben pro Datei URL, Bytezahl, Zeilenzahl ohne Kopfzeile und drei Zeitstempel in UTC an. Die GZIP-Zeitstempel reichen von 16:50:14 bis 16:50:38 Uhr, die HTTP-Antworten von 22:52:52 bis 22:52:56 Uhr. Die URL kann später andere Daten liefern. Verbindlich sind die [SHA-256-Werte der unveränderten GZIP-Dateien](rebrickable.sha256).

| Tabelle | Datensätze |
|---|---:|
| parts | 66.130 |
| colors | 275 |
| sets | 29.034 |
| inventories | 48.542 |
| inventory_parts | 1.600.870 |
| elements | 116.271 |

Der [frühere Stand aus PR #11](https://github.com/open-brick-atlas/neutra-houses/tree/36be3710c33550773123dc4297dbe334459c279e/catalog) wurde separat gesichert. Dazu gehören die damaligen 217 Nachweise und das [alte Manifest](baseline-36be371/rebrickable.sha256). Die sechs Rohdateien des damaligen Abrufs um 07:12–07:13 UTC liegen hier nicht vor. Auch die Zuordnungen für [Teile](parts.csv) und [Farben](colors.csv) stammen aus diesem Commit. Die Entscheidung über Umbauten am Cytron House bleibt unabhängig von dieser Prüfung.

## Prüfregeln

- Das [Prüfprogramm](recheck.py) vergleicht vor dem Einlesen alle sechs Prüfsummen. Es prüft Spalten, eindeutige Schlüssel und Verweise auf Teile, Farben, Inventare und Sets auch außerhalb der 217 Kombinationen. Alle Sets besitzen ein Inventar. 17.482 Inventare mit Kennungen der Form `fig-…` beziehen sich auf die separate Minifigurentabelle und bleiben bei der Setzählung außen vor. Diese Tabelle ist nicht Teil des Archivs.
- Jede reguläre Setnummer zählt pro Kombination einmal, über alle Inventarversionen hinweg und einschließlich Ersatzteilen. Die lexikografisch erste Nummer dient als Beispiel. Einträge mit Themenkennung 746 stehen in `special`, Elementnummern in `elements`. Beide sind getrennt von `set_count`.
- Die LDraw-Form 2454b in Farbe 47 hat blockierte offene Noppen. Rebrickable bezeichnet mit derselben Nummer eine andere Ausführung. Das Feld `rb_part` bleibt leer. Der Wert null in dieser Zeile bedeutet fehlende Zuordnung.
- Die BrickLink-Kennungen wurden mit den Zuordnungstabellen verglichen. 2454b und 46212a in Farbe 47 führen beide zum BrickLink-Paar 2454/12. Es gibt deshalb 216 verschiedene BrickLink-Paare. Die Angaben in `bl_known` stammen aus der früheren Prüfung. Es gab keine neue Abfrage bei BrickLink. Der Nachweis eines Sets belegt weder Lagerbestand noch Preis oder Lieferbarkeit.

## Offline nachrechnen

Die sechs Originaldateien liegen im [GitHub-Release zum Datenstand](https://github.com/open-brick-atlas/neutra-houses/releases/tag/rebrickable-20270101T1650Z). Im Quellcode dieses Tags das Verzeichnis `raw` neben `catalog` anlegen und die sechs CSV.GZ-Dateien unverändert dort ablegen. Zur Prüfung genügen Python 3.10 oder neuer und die Standardbibliothek.

```sh
python3 catalog/recheck.py raw --verify
```

Der Befehl vergleicht den neu berechneten Nachweis, den Änderungsbericht und das [Prüfergebnis](recheck.json) byteweise mit den gespeicherten Dateien. Optional lassen sich die Prüfsummen separat mit `(cd raw && sha256sum -c ../catalog/rebrickable.sha256)` prüfen.

Im Repository läuft zusätzlich `python3 -m unittest -v test_catalog_evidence test_catalog_recheck` ohne Rohdaten. Diese Tests prüfen die archivierten und aktuellen Nachweise, den Studienauszug, das Änderungsprotokoll und die Zählregeln an kleinen Testtabellen. Sie decken auch fehlerhafte Prüfsummen, doppelte Schlüssel und fehlende Verweise ab. Die vollständige Neuberechnung erfordert das Datenarchiv.
