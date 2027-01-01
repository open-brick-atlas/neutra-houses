# Cytron House · Katalogprüfung und Bestellvorschlag

Stand 1. Januar 2027 · [Review #6, Abschnitt 8](https://github.com/open-brick-atlas/neutra-houses/issues/6) · [Ausgangsliste auf 0280362](https://github.com/open-brick-atlas/neutra-houses/blob/028036276fedb594a4b70787657a9ddfb38af03a/cytron.csv)

**202 von 212 Kombinationen** sind in beiden Katalogen auf Ebene der Bestellnummer belegt. Für die anderen zehn Positionen mit 31 Teilen schlägt diese Variante 60 Teile in denselben Farben vor. Der Entwurf und seine Baugruppenlisten bleiben unverändert.

| Datei | Verwendung |
|---|---|
| [audit.csv](audit.csv) | Alle 212 Originalpositionen mit Namen, Katalognummern, Nachweisen, Entscheidung und Ersatzmenge |
| [bricklink.xml](bricklink.xml) | [BrickLink Wanted List](https://www.bricklink.com/v2/wanted/upload.page) für das ganze Modell |
| [rebrickable.csv](rebrickable.csv) | Dieselbe Variante als Rebrickable-Teileliste mit Part, Color, Quantity |
| [resolved.csv](resolved.csv) · [proposal.ldr](proposal.ldr) | Stückliste mit LDraw-IDs und dazu passende Anordnung der 1.720 Teile |
| [evidence.csv](evidence.csv) | 217 untersuchte Kombinationen, einschließlich fünf zusätzlicher Ersatzkombinationen |

**Eine Importdatei genügt.** Beide enthalten dieselben 207 Positionen einschließlich Dach, Garten und Einbauten. Weder die Originalliste noch die Baugruppen oder Ersatzmengen hinzuzählen. Die Importdateien wurden lokal zurückgelesen. Es gab keinen Kontoimport, keine Preis- oder Bestandsabfrage und keine Bestellung.

## Die fünf Prüfpositionen aus dem Review

| LDraw | Farbe | Soll | Setnummern¹ | Beispiel / Befund | Vorschlag |
|---|---|---:|---:|---|---:|
| [41539](https://www.bricklink.com/v2/catalog/catalogitem.page?P=41539) · 8×8 | Sandgrün | 11 | 1 | [4723-1](https://rebrickable.com/sets/4723-1/) | 11 |
| [3036](https://www.bricklink.com/v2/catalog/catalogitem.page?P=3036) · 6×8 | Sandgrün | 10 | 1 | [4842-1](https://rebrickable.com/sets/4842-1/) | 10 |
| [3035](https://www.bricklink.com/v2/catalog/catalogitem.page?P=3035) · 4×8 | Sandgrün | 7 | 0 | Nur Element 4158982, bei BrickLink fehlt die Farbe unter Known | 0 |
| [3034](https://www.bricklink.com/v2/catalog/catalogitem.page?P=3034) · 2×8 | Sandgrün | 17 | 5 | [3450-1](https://rebrickable.com/sets/3450-1/) | 31 |
| [4162](https://www.bricklink.com/v2/catalog/catalogitem.page?P=4162) · Fliese 1×8 | Dunkeltürkis | 15 | 2 | [11388-1](https://rebrickable.com/sets/11388-1/) | 15 |

¹ Verschiedene Rebrickable-Setnummern über alle Inventarversionen. Eine geringe Zahl ist ein Anlass zur Beschaffungsprüfung. Sie sagt nichts über aktuelle Stückpreise oder verfügbare Mengen aus. Insbesondere sind auch die 33 dunkelgrünen Rundsteine 3941 nur in einer Setnummer (31015-1) belegt.

Falls die großen Formate schwer zu beschaffen sind, passen alternativ je 4 × 3031 statt 41539, 3 × 3034 statt 3036 oder 2 × 2431 statt 4162. Die jeweilige Farbe bleibt gleich. Diese drei Optionen wurden einzeln auf dem Raster geprüft und sind in den Importen **nicht** enthalten.

## Änderungen gegenüber dem Entwurf

Die Nummern in der Tabelle sind LDraw-IDs. [changes.csv](changes.csv) enthält den Faktor pro Originalteil. Die rechte Spalte nennt die gesamte Ersatzmenge vor dem Zusammenfassen mit vorhandenen Positionen.

| Original | Farbe | Grund | Ersatz |
|---|---|---|---|
| 3 × 14769 | Transparent | Nur historischer Pick-a-Brick-Eintrag | 6 × 3069b, je zwei 1×2-Fliesen |
| 3 × 2454b | Transparent | Form nicht eindeutig abbildbar | 3 × 46212a, 1×2×5 ohne Innenrippen |
| 1 × 3031 | Dunkelbeige | Nur Element 4247155 | 2 × 3020, 2×4 |
| 4 × 3031 | Dunkelgrün | Nur Element 6013802 | 8 × 3020, 2×4 |
| 2 × 3031 | Olivgrün | Ohne Set- oder Elementnachweis | 4 × 3020, 2×4 |
| 7 × 3035 | Sandgrün | Nur Element 4158982 | 14 × 3034, 2×8 |
| 2 × 3795 | Olivgrün | Ohne Set- oder Elementnachweis | 4 × 3666, 1×6 |
| 4 × 3941 | Olivgrün | Ohne Set- oder Elementnachweis | 12 × 4032a, je drei Rundplatten übereinander |
| 3 × 4032a | Transparent | Nur Elemente 403240 und 4243281 | 3 × 3022, quadratisch 2×2 |
| 2 × 87079 | Transparent | Ohne Set- oder Elementnachweis | 4 × 2431, je zwei 1×4-Fliesen |

**Zur Begutachtung.** Die drei Oberlichter erhalten eine quadratische Kontur mit Mittelfuge. Die beiden transparenten Abdeckungen im Innenraum haben ebenfalls eine sichtbare Fuge. Die Baumkronen erhalten zusätzliche Plattenlagen innerhalb der bisherigen Höhe. Bei den hohen transparenten Steinen ändern sich die Innenrippen. Für die Variante ohne Rippen bei BrickLink die Ausführung 46212 vorab beim Anbieter prüfen.

Im Raster bleiben Haus (1.466 Teile) und Dach (254) separat verbunden. Die Dachauflage mit 419 Feldern und zwölf Haltenoppen bleibt gleich. Gegenüber dem Original steigen die überbrückten Fugen von 2.509 auf 2.543 und die deckungsgleichen Fugen von 1.073 auf 1.075. Die zwei zusätzlichen deckungsgleichen Fugen bleiben ein Prüfpunkt. Die Zahl der Teile mit nur einer Kontaktstelle bleibt bei 56. Die Rechnung verwendet die Hüllquader aus [audit.py](../audit.py). Sie belegt weder Klemmkraft noch Innengeometrie, Durchbiegung oder Montagefolge.

## Nachweise und Grenzen

- [Rebrickable](https://rebrickable.com/downloads/) liefert die sechs komprimierten Tabellen aus [rebrickable.sha256](rebrickable.sha256). Der verwendete Datenstand stammt vom 1. Januar 2027, 07:12–07:13 UTC. Ein Setnachweis erfordert einen positiven Bestand im Inventar einer Setnummer außerhalb Thema 746. Eine Elementnummer allein oder ein künstliches Sammelinventar wie Pick-a-Brick genügt nicht. Fehlende Nachweise lassen die tatsächliche Existenz offen.
- Bei [BrickLink](https://www.bricklink.com/v2/catalog/catalogitem.page?P=4032) zählt nur die Farbliste **Known** der jeweiligen Teilenummer. Für weitere Teile den Wert nach `?P=` durch `bl_part` ersetzen. Die [XML-Felder](https://www.bricklink.com/helpLang.asp?helpID=2584) enthalten keine Preisgrenze, Händlerwahl oder Vorgabe zum Zustand.
- [parts.csv](parts.csv) und [colors.csv](colors.csv) ordnen IDs explizit zu. Beispiele sind Olivgrün 330 → Rebrickable 326 → BrickLink 155 und [LDraw 4073](https://library.ldraw.org/library/official/parts/4073.dat) → [6141](https://library.ldraw.org/library/official/parts/6141.dat) → BrickLink 4073. Die Fliesen 3068b, 3069b, 3070b und die Rundplatte 4032a verlieren den Suffix nur bei BrickLink. 4215b behält ihn in beiden Katalogen. Wo Kataloge Formen zusammenfassen, kann die gelieferte Variante abweichen.
- [LDraw 2454b](https://library.ldraw.org/library/official/parts/2454b.dat) hat gesperrte Noppen und symmetrische Rippen. Rebrickable 2454b hat hohle Noppen, 2454a asymmetrische Rippen. Die leere Original-ID im Audit ist beabsichtigt. [LDraw 46212a](https://library.ldraw.org/library/official/parts/46212a.dat) verweist ausdrücklich auf Rebrickable 46212 und [BrickLink 2454](https://www.bricklink.com/v2/catalog/catalogitem.page?P=2454). BrickLink bündelt mehrere Formen.

## Reproduktion und CI

Ab dem Projektverzeichnis, Python ab 3.10, nur Standardbibliothek. Die bestehende [CI](../.github/workflows/raster.yml) findet [test_catalog.py](../test_catalog.py) automatisch. Sie arbeitet offline mit dem versionierten Katalogauszug. Fehlende Kombinationen, unbelegte Ersatzteile, geänderte Zuordnungen ohne aktualisierte Nachweise oder veraltete Exporte lassen die Prüfung scheitern.

```sh
python3 catalog_check.py --check catalog
python3 -m unittest -v test_catalog
python3 -m unittest -v
```

Andere Stücklisten im Format `id,color,count` verwenden standardmäßig keine Ersatzregeln. Das zweite Beispiel übernimmt die Cytron-Regeln ausdrücklich. Für ein anderes Projekt über `--catalog` ein eigenes Verzeichnis mit Zuordnungen und Nachweisen angeben.

```sh
python3 catalog_check.py cytron-regal.csv
python3 catalog_check.py cytron-haus.csv --rules catalog/changes.csv --write /tmp/haus
```

### Datenstand erneuern

1. Die sechs Dateien aus dem Manifest als zusammengehörigen Stand von `https://cdn.rebrickable.com/media/downloads/` in ein lokales Verzeichnis laden. Unterschiedlich alte Inventartabellen können verwaiste IDs verursachen. Für dieselbe Revision die Prüfsummen vergleichen.
2. Je BrickLink-ID aus `parts.csv` die öffentliche Katalogseite als HTML unter der reinen ID ohne Endung lokal ablegen, etwa `/tmp/bl/4032`. Keine Kontodaten oder HTML-Seiten einchecken. Der Parser prüft Seitentitel und Known-Farben. Bei Änderungen des Seitenformats die Extraktion erneut prüfen.
3. Die Zuordnungen und Ersatzregeln bei Bedarf ergänzen. Das Datum im Beispiel durch das Prüfdatum ersetzen. Für weitere Modelle akzeptiert der Aktualisierer `--bom` und `--catalog`. Der Modellaufbau in `catalog_model.py` ist Cytron-spezifisch.

```sh
python3 catalog_refresh.py /tmp/rb /tmp/bl --date 2027-01-01
python3 catalog_check.py --write catalog
python3 catalog_model.py
python3 -m unittest -v
git diff -- catalog
```

Bei einer neuen Katalogrevision die Änderungen an Nachweisen und Ersatzregeln gemeinsam prüfen. Die Tests fixieren außerdem die Eckwerte des hier geprüften Entwurfs.
