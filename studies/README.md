# Richard Neutra · Haus Kemper und Lovell Health House

[Haus Kemper](https://open-brick-atlas.github.io/neutra-houses/kemper/?lang=de) · [Lovell Health House](https://open-brick-atlas.github.io/neutra-houses/lovell/?lang=de)

Die zweisprachigen Projektseiten zeigen die Gartenperspektive wahlweise als KI-Illustration oder als direkt aus den Steinen gerenderte Ansicht, sechs Architekturzeichnungen, drei Detailblätter und einen Geländeplan. Die Einbauten lassen sich schrittweise aufbauen und im Haus lokalisieren. Die einzelnen LDraw-Modelle und Stücklisten sind Teilmengen des jeweiligen Hauses. Die MPD trennt Baukörper, Dach, Gelände und Einbauten. Alle Teilmodelle verwenden denselben Ursprung.

- Kemper hat eine Küche, eine Sitzecke und einen Kamin mit Schrankwand mit zusammen 125 Teilen in 21 Bauschritten. Für die Möblierung dienen Fotos nach der Restaurierung als Anhaltspunkte, insbesondere [Schüco Profile 26, S. 28](https://www.schueco.com/resource/blob/2506468/5a1770aefc833c8b3b505d4455877471/Profile_26.pdf?domain=il#page=28). Die Schwimmhalle zeigt dagegen den älteren Zustand.
- Lovell enthält Kamin, Einbausofa und Bibliothek mit zusammen 117 Teilen in 25 Bauschritten. Das zusätzliche L-Sofa im Arbeitszimmer umfasst 25 Teile. Grundlage ist die [Bauaufnahme HABS CA-1936, S. 7](https://tile.loc.gov/storage-services/master/pnp/habshaer/ca/ca0200/ca0236/data/ca0236data.pdf#page=8). Abmessungen, Bücher und Polster sind Annäherungen im Noppenraster.

[Vergleichsviewer](index.html) herunterladen und als lokale HTML-Datei im Browser öffnen. Die Datei enthält beide Modelle und je sechs Zeichnungen in Deutsch und Englisch. Die Pläne lassen sich einzeln als SVG sichern oder pro Haus als A3-Satz drucken. Der Modellmaßstab beträgt nominell 1:50. Die Druckgröße der Ansichten variiert. Maßgeblich ist jeweils der grafische Maßstab.

[Maßprüfung Kemper](kemper-review.md) · [Maßprüfung Lovell](lovell-review.md) · [Lovell-Mappen](lovell-collections.md) · [UCLA-Findstellen](archive.md) · [Koordinaten der Vergleichsstrecken](targets.csv) · [Teile- und Farbnachweise](catalog.csv)

| Modell | Mit Sockel und Gelände | Teil/Farbe | Sockel | Noppenverbund vorher → jetzt |
|---|---:|---:|---|---:|
| Haus Kemper | 3.474 | 78 | 92 × 64 Noppen, 736 × 512 mm | 35 → 1 |
| Lovell Health House | 5.692 | 82 | 104 × 40 Noppen, 832 × 320 mm | 38 → 1 |

„Vorher“ bezieht sich auf [b585a7a](https://github.com/open-brick-atlas/neutra-houses/commit/b585a7af28eec23eab2109ce2f4ebe2897e093e1). Ein Verbund umfasst alle Teile, die direkt oder indirekt durch vertikal übereinanderliegende Noppen verbunden sind. Beide Häuser bleiben auch nach dem digitalen Ausblenden der Dachteile zusammenhängend. Die Dachfunktion ist eine Sichtbarkeitswahl. Die Platten können im realen Modell über viele Noppen fest mit den Wänden verbunden sein.

Im [dreilagigen Sockel](plinth.md) bleiben die Außenkanten sandgrün. Die 118 vollständig verdeckten 8 × 8-Platten der Mittellage verwenden Dark Bluish Gray. Die Zahl der Teile und ihre Lage bleiben gleich. Die Gesamtstücklisten für [Kemper](../kemper/kemper.csv) und [Lovell](../lovell/lovell.csv) berücksichtigen den Wechsel.

## Gelände und Gartenperspektiven

Blatt G–01 zeigt den Dachumriss, die Becken am Boden und die Höhe der Geländesteine über dem Sockel. Das Profil darunter folgt dem höchsten Geländepunkt jeder Noppenspalte. Die Höhe ist im gleichen Maßstab wie die Breite gezeichnet. Die Höhenwerte des Modells sind gerastert. Eine Noppe steht für 40 cm, eine Platte für 16 cm. Die Himmelsrichtungen der Zeichnungen und des 3D-Modells beziehen sich auf die Hausachsen.

- [Haus Kemper](kemper-site.md) · 877 Geländeteile für Nordhang, Einfahrt, Hof und Wiese. 210 Stützwerte aus dem DGM1 von Geobasis NRW beschreiben das heutige Gelände. Das DOM1 hilft bei der Ausrichtung. [Gelände in 3D](https://open-brick-atlas.github.io/neutra-houses/kemper/?lang=de&view=terrain#modell)
- [Lovell Health House](lovell-site.md) · 1.477 Geländeteile vom Beckenweg bis zum Dundee Drive. Vergleich der Bauaufnahme mit OpenStreetMap und zwei USGS-Höhenrastern. [Gelände in 3D](https://open-brick-atlas.github.io/neutra-houses/lovell/?lang=de&view=terrain#modell)

„Gelände“ blendet den ganzen Teilbestand ein oder aus. „Nur Gelände“ lässt den Sockel sichtbar. Die separaten Dateien `terrain.ldr` und `terrain.csv` enthalten ausschließlich die Geländeteile. Bei Lovell stützt das östliche Widerlager des Hauses den Straßenanschluss. Die Maßprüfung der Architektur verwendet die Steine ohne diesen Geländebestand. Für beide Häuser prüfen Tests den Verbund mit und ohne Gelände, jeweils mit und ohne Dach.

Die WebGL-Projektionen `modell.webp` geben die Geometrie im Modell wieder. Die separat erstellten KI-Illustrationen `garten.webp` nutzen diese Ansichten als Vorlagen. Sie ergänzen Umgebung und Materialien frei. Bei Modelländerungen zuerst die Projektion aktualisieren, anschließend die Illustration überprüfen und bei Bedarf anpassen. Das Manifest `garden.json` hält die Prüfsummen von Bauteilen, Darstellungsparametern und beiden Bildern fest. Der automatisierte Vergleich der Prüfsummen ersetzt die Sichtprüfung nicht.

## 02 · Haus Kemper, Wuppertal-Ronsdorf, 1961–67

![Südöstlicher Blick auf das Modell mit Wohnpavillon, Loggia und Carport](kemper.png)

Die [Neutra-Gesellschaft](https://neutra-gesellschaft.de/haus-kemper/) beschreibt drei Hauptflügel und eine im Westen ergänzte Schwimmhalle. Die Studie zeigt das Schwimmbad vor der Umnutzung. [Historische Gartenseite](https://neutra-gesellschaft.de/wp-content/uploads/2023/02/Haus-Kemper_ul-832-sw.png) und [Terrasse mit Außentreppe](https://neutra-gesellschaft.de/wp-content/uploads/2023/01/Haus-Kemper_ol-864.png) stützen die Lage der tiefen Loggia, der Holzblenden, des Schornsteins und des Spiegelbeckens. Die Aufnahmen in [Schüco Profile 26, S. 26–27](https://www.schueco.com/resource/blob/2506468/5a1770aefc833c8b3b505d4455877471/Profile_26.pdf?domain=il#page=26) zeigen den Zustand nach der Restaurierung. Am Hof sind der offene Carport unter einer geschlossenen Schieferfläche und die Fensterbänder des gegenüberliegenden Flügels erkennbar.

Die [Arbeit von Ann-Kathrin Speicher, TU Darmstadt, 2018](https://www.ebk.architektur.tu-darmstadt.de/lehre_ebk/auszeichnungen_ebk/stillger_preis_ebk/index.de.jsp) unterscheidet Entwurfsstände. [Abbildung 2 des Posters](https://www.ebk.architektur.tu-darmstadt.de/media/ebk/ebk_auszeichnungen/stillgerpreis/stillger_2018/a_k_speicher.jpg) vergleicht eine undatierte Variante mit dem Endstand. Speicher verweist auf Richard Neutra, *Naturnahes Bauen*, 1970, S. 154. Abbildung 1 nennt für eine frühe Axonometrie vom Juni 1963 UCLA 1179, Box 828, Folder 03. Die westliche Schwimmhalle lässt sich aus dieser Planvariante allein nicht dimensionieren.

**Kalibrierung.** Die [Grundrisse der Neutra-Gesellschaft](https://neutra-gesellschaft.de/wp-content/uploads/2023/01/Grundrsiss-1_Haus-Kemper_1309.png) zeigen einen Maßstabsbalken von 10 m auf 192 Pixeln. Damit ersetzen 25/192 Noppen je Pixel die frühere Schätzung am verkleinerten Poster. Die [bemaßten Schnitte](https://neutra-gesellschaft.de/wp-content/uploads/2023/01/Grundrsiss-2_Haus-Kemper_1309.png) geben die Staffelung der drei Hauptflügel vor. Die fünf geprüften Breiten weichen im Mittel um 0,30 statt 0,70 Noppen von dieser Planvariante ab. Die mittlere absolute Differenz der fünf Geschosshöhen beträgt 1,6 statt 20 cm im Gebäudemaß. Diese Angaben beschreiben die Rasterung der Planvariante. Für die spätere Schwimmhalle und die tatsächlichen Ausführungsmaße fehlt eine entsprechende Grundlage. Das Gelände ist vereinfacht.

Die [vier UCLA-Aufnahmen von 1967](archive.md) dienen der Kontrolle von Fensterband, Pergola, Kamin und Beckenumgang. Die [Maßprüfung für Haus Kemper](kemper-review.md) trennt diese Beobachtungen vom späteren Restaurierungszustand.

## 03 · Lovell Health House, Los Angeles, 1927–29

![Blick von Südwesten auf den Pool, die vorspringende Schlafveranda und die Treppenverglasung](lovell.png)

Grundlage sind [HABS CA-1936](https://www.loc.gov/item/ca0236/), [Erläuterungsbericht, Abschnitt II](https://tile.loc.gov/storage-services/master/pnp/habshaer/ca/ca0200/ca0236/data/ca0236data.pdf#page=4) und die 1969 gezeichneten Blätter [3](https://www.metalocus.es/sites/default/files/metalocus_richard-neutra_lovell-house_12.jpg), [4](https://www.metalocus.es/sites/default/files/metalocus_richard-neutra_lovell-house_13.jpg), [5](https://www.metalocus.es/sites/default/files/metalocus_richard-neutra_lovell-house_14.jpg), [6](https://www.metalocus.es/sites/default/files/metalocus_richard-neutra_lovell-house_15.jpg), [7](https://www.metalocus.es/sites/default/files/metalocus_richard-neutra_lovell-house_16.jpg) und [8](https://www.metalocus.es/sites/default/files/metalocus_richard-neutra_lovell-house_17.jpg). Die HABS-Blätter 3–9 einschließlich [Garage und Atelier](https://tile.loc.gov/storage-services/service/pnp/habshaer/ca/ca0200/ca0236/sheet/00009v.jpg) verweisen auf Entwurfspläne vom 6. April 1928. Der [Blattvergleich](lovell-review.md) ordnet UCLA 2 und 4 vom 6. April den HABS-Blättern 4, 6 und 7 gegenüber. UCLA 9 vom Juni passt zeitlich zum [Eintrag der Schlussfassung](archive.md). Die Rollenzuordnung bleibt offen. [Zwei Varianten von Blatt 2](lovell-collections.md) zeigen, warum das Datum allein für die Zuordnung nicht ausreicht. [Alle neun Blätter der Bauaufnahme als JPG und TIFF](https://open-brick-atlas.github.io/neutra-houses/lovell/?lang=de#habs) sind über die Projektseite direkt bei der Library of Congress abrufbar.

| Bezug | Quelle | Modellraster | Abweichung im Gebäudemaß |
|---|---|---|---:|
| Bezugsrechteck | 78′ 9″ × 42′ | 60 × 32 Noppen | −3 mm und −1,6 mm |
| Achsabstand | 5′ 1½″ | 4 Noppen | +37,9 mm |
| Gesamtlänge mit Vorsprüngen | 130′ | 99 Noppen ohne Sockel | −24 mm |
| Wohnebene über südlichem Beckenweg | 781′ 5″ − 769′ | 24 Platten | +55,4 mm |
| Eingang über Beckenweg | 792′ − 769′ | 44 Platten | +29,6 mm |
| Attika Nord über Beckenweg | 804′ − 769′ | 67 Platten | +52 mm |
| Dachrand Nord minus Süd | 2′ 3″ | 4 Platten | −45,8 mm |

Eine Noppe entspricht 0,40 m, eine Platte 0,16 m. Außenmaß und Summe der Achsabstände sind unterschiedliche Größen. Die globale Rasterung des Bezugsrechtecks ordnet die 15 × 8 Felder gleichmäßig an. Die tatsächlichen Geschosse springen gegeneinander zurück. Das Hauptdach überdeckt 48 × 32 Noppen. Es folgen die schmalen Träger im Osten. Der obere Luftraum an der Treppe bleibt offen. Der Pool liegt im Südwesten teilweise unter der Wohnebene. Das vereinfachte Gelände, die zusätzlichen Stützen, Pergola, Wandstärken, Treppenläufe und Ausstattung sind Modellinterpretationen. Gefälle des Daches, Teilkeller, nördliche Nebentreppen, Garage und Atelier fehlen.

## Vergleich und Reproduktion

Die mit [measure.py](measure.py) generierten Tabellen auf beiden Projektseiten vergleichen die aktuellen Maße mit dem Stand von [PR #14](https://github.com/open-brick-atlas/neutra-houses/pull/14). Die in [targets.csv](targets.csv) erfassten Pixelstrecken beziehen sich auf die oben verlinkten Scans in 1000 Pixel Breite für Lovell und 1.309 Pixel Breite für Kemper. Bei Lovell entspricht ein rund 30 Pixel breites Feld vier Noppen. Im Modell liegt der lokale Ursprung um 16 Noppen nach Osten und vier nach Süden versetzt. Der Beckenweg liegt drei Platten über der Sockelunterkante. Die Spalten `slice`, `along`, `at` bezeichnen die Lage z, die fixe Querkoordinate und eine Startposition im Streifen, jeweils ab vollständigem Modellsockel. Für zusammengesetzte Strecken führt [measure.py](measure.py) die Messung über mehrere Schnittlinien aus. Die Toleranzen markieren bewusst gewählte Grenzen zur Erkennung von Änderungen. Der Vergleich benutzt die Vorlagen, aus denen das Modell entstand, und ist keine unabhängige Bestätigung der historischen Maße.

```sh
python3 studies/build.py
python3 -m studies.measure
python3 -m studies.garden
python3 -m studies.print_folio
python3 -m studies.projects
python3 -m unittest -v test_studies test_plinth test_catalog_evidence test_geolinks test_kemper_samples test_garden test_kemper_site test_lovell_site test_study_validation test_study_sheets test_projects test_study_exports test_detail_sheet test_kemper_interior test_lovell_interior test_house_viewer
```

Die Modellgeneratoren und die Prüfung der gespeicherten Dateien verwenden die Standardbibliothek von Python 3. Die Projektionen benötigen Playwright und Chromium mit WebGL 2. Für neue PDFs benötigt studies.print_folio zusätzlich pypdf, Playwright und Chromium. Die PDF-Quelldaten sind über einen Fingerabdruck prüfbar. Nach Änderungen an den PDFs, an den Modellen oder am Viewer die Projektseiten mit studies.projects neu erzeugen. Der Browsertest der Einzelprojekte läuft in Chrome oder Chromium mit WebGL 2 und prüft auch den Canvas-Modus. Die optionale Prüfung des Vergleichsviewers benötigt Playwright und Chromium. Bei Bedarf verweist `CHROME_HEADLESS_SHELL` auf die lokale Browserdatei.

```sh
python3 -m studies.preview /tmp/neutra-preview
```

Der Viewer exportiert LDraw und CSV immer vollständig. Negative LDraw-Y-Werte bezeichnen Höhen. STEP gruppiert nach Unterkante. Die Browserprüfung liest alle Platzierungen, Drehungen und Mengen wieder ein und vergleicht sie mit dem Python-Export. Die Baufolge ist ungetestet. In der 3D-Ansicht wird Glas zur besseren Lesbarkeit blau getönt. Die Noppenoption setzt WebGL 2 voraus.

Die Farbauswahl ist auf einen [festen Nachweisstand der Cytron-Prüfung](../catalog/evidence.csv) begrenzt. [catalog.csv](catalog.csv) ist ein Auszug der dabei in beiden Katalogen belegten Kombinationen einschließlich Alternativen. Jeder verwendete Eintrag braucht eine positive Rebrickable-Setanzahl, Beispielset, Katalogkennungen und einen positiven BrickLink-Farbnachweis. Diese Auswertung verwendet vorhandene Nachweise. Es gab keine neue Abfrage von Händlerangeboten. Die reale Verfügbarkeit der Mengen, Klemmkraft, Durchbiegung und Montierbarkeit sind offen. Keine Bestellfreigabe.


[Herkunft und Prüfsummen](../catalog/sources.md) dokumentieren den übernommenen Katalogstand mit 217 Einträgen und das Manifest für sechs Rebrickable-Tabellen. Der Offline-Test gleicht alle 97 Zeilen des Auszugs mit dem gesicherten Stand ab.

### Prüfung der Archivlinks

Der [separate Workflow](../.github/workflows/archives.yml) ruft dienstags um 06:23 UTC und bei manuellem Start die verlinkten Bilddateien der UCLA, die Zeichnungen der Neutra-Gesellschaft, die HABS-Dateien und zwei Bestandsseiten ab. Aus den beiden Geländenotizen kommen zwölf Geodatenquellen hinzu. Bei GeoTIFF, ZIP, LAZ und dem Lizenz-PDF genügen die ersten 4.096 Bytes zur Prüfung der Dateisignatur. Der Test liest die USGS-Metadaten als XML und den Punktwolkenindex als JSON. OpenStreetMap-Links werden nur zur manuellen Kontrolle ausgegeben. Lokal läuft derselbe Test mit `python3 -m studies.check_archives`. Status und Dateisignaturen beziehungsweise charakteristische Textstellen werden geprüft. Die regulären Modelltests laufen offline. Die Katalogseiten der UCLA, OAC, Calisphere und der Katalog der Library of Congress benötigen eine manuelle Prüfung. Ein erfolgreicher Dateiaufruf belegt keine inhaltliche Zuordnung.
