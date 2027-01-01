# Haus Kemper · Vom Nordhang in den Garten

Die Zufahrt fällt von Norden zum Hof unter dem Querflügel ab. Westlich davon steigt das Gelände am Rand des Modells bis 2,72 m über das Hofniveau an. Vor der Pergola öffnet sich die flachere Gartenwiese. Der Ausschnitt umfasst 36,8 × 25,6 m des rund 6.000 m² großen Grundstücks.

Die [Neutra-Gesellschaft](https://neutra-gesellschaft.de/haus-kemper/) beschreibt die Zufahrt und die Gartenanlage von Roland Weber. Für den Eingangshof nennt sie schmale Schieferplatten, braune Wandscheiben, Natursteinmauern und Asphaltflächen. Im Modell steht Dark Bluish Gray für Schiefer und Asphalt. Die genaue Grenze zwischen beiden Belägen bleibt offen. Die [Grundrisse](https://neutra-gesellschaft.de/wp-content/uploads/2023/01/Grundrsiss-1_Haus-Kemper_1309.png) und [Schnitte](https://neutra-gesellschaft.de/wp-content/uploads/2023/01/Grundrsiss-2_Haus-Kemper_1309.png) zeigen eine Variante ohne Schwimmhalle. Die [Fotografien von 1967](archive.md) ergänzen den Befund zur Terrasse. Zur Orientierung im heutigen Straßennetz dient der [Kartenausschnitt in Ronsdorf](https://www.openstreetmap.org/#map=16/51.236/7.177) · [© OpenStreetMap-Mitwirkende](https://www.openstreetmap.org/copyright).

## Vom Höhenraster zur Platte

Die drei großen Dachflächen des Modells wurden mit dem [digitalen Oberflächenmodell DOM1](https://www.opengeodata.nrw.de/produkte/geobasis/hm/dom1_tiff/dom1_tiff/dom1_32_372_5677_1_nw_2020.tif) abgeglichen. Die Geländehöhen stammen aus dem [digitalen Geländemodell DGM1](https://www.opengeodata.nrw.de/produkte/geobasis/hm/dgm1_tiff/dgm1_tiff/dgm1_32_372_5677_1_nw_2020.tif). Die Aufnahme von 2020 kann spätere Veränderungen enthalten.

### Ausrichtung und Dachvergleich

Die Einpassung verwendet drei rechteckige Dachbereiche im lokalen Noppenraster. Die Schwimmhalle bleibt außen vor. Die folgenden Grenzen sind links und oben eingeschlossen, rechts und unten ausgeschlossen. Als Vergleich zählen die Zellmitten des DOM1 in einem Höhenband von weniger als 0,22 m Abstand zur jeweiligen Zielhöhe. Wie beim ursprünglichen Abgleich sind Raster und Zielhöhe in einfacher Genauigkeit (Float32) angegeben.

| Dachbereich von (x, y) bis (x, y) | Zielhöhe über NHN | Zellen im Rechteck | Im Höhenband | Gemeinsam | Abweichend |
|---|---:|---:|---:|---:|---:|
| (32, 8) bis (56, 34) | 302,84 m | 99 | 128 | 89 | 49 |
| (46, 34) bis (84, 52) | 302,15 m | 109 | 123 | 98 | 36 |
| (18, 35) bis (46, 52) | 300,40 m | 78 | 128 | 78 | 50 |

Die Zuordnung erfolgt nach Flächen. Vermessene Passpunkte liegen nicht vor. Das Prüffenster reicht vom Bezugspunkt (46, 34) aus 33 m nach Gitterwest und 26 m nach Gitterost sowie 32 m nach Gitternord und 22 m nach Gittersüd. Die freie Anpassung von Verschiebung und Drehung ergab bei 36,0633° insgesamt 133 abweichende Zellzuordnungen. Mit dem für die Abtastung verwendeten, auf volle Meter gerundeten Bezugspunkt und genau **36°** sind es 135. Gezählt wird pro Dach die symmetrische Differenz zwischen Rechteck und Höhenband. Andere Flächen im selben Höhenband können den Wert erhöhen. Daraus lässt sich keine Lagegenauigkeit in Metern ableiten.

### Abtastung und Nachrechnung

Der Ursprung (0, 0) liegt links oben im Grundriss. Seine absoluten Koordinaten bleiben zum Schutz der Wohnadresse lokal. Der öffentliche Kartenlink dient nur der Orientierung. Für die Abtastung sind die beiden Ursprungskomponenten E₀ und N₀ in ETRS89/UTM32 (EPSG:25832) in Metern mit mindestens sechs Nachkommastellen zu übergeben. Die Stellenzahl verhindert Rundungswechsel an Zellgrenzen und beschreibt keine Vermessungsgenauigkeit.

Die x-Achse verläuft 36° südlich von Gitterost, die y-Achse 36° westlich von Gittersüd. Mit c = cos(36°) und s = sin(36°) gilt je Noppe

- E = E₀ + 0,4 m × (x c − y s)
- N = N₀ − 0,4 m × (x s + y c)

Die Abtastung verwendet die ganzzahligen Noppenkoordinaten ohne zusätzlichen Versatz. Spalte und Zeile ergeben sich durch Abrunden der Meterabstände von der westlichen und der nördlichen Kachelkante. Der DGM1-Wert dieser Zelle wird mit 100 multipliziert und auf ganze Zentimeter gerundet (Python `round`, bei Gleichstand zur geraden Zahl). Die Hofzelle am Modellpunkt (64, 40) ergibt 29.664 cm über NHN und dient als reproduzierbarer Nullbezug. Erst nach Abzug dieses Werts interpoliert [das Modell](kemper_site.py) bilinear zwischen den Stützpunkten.

Die [Stichprobe](kemper-samples.csv) enthält 14 × 15 Punkte mit absoluten und relativen Höhen. Der Offline-Test prüft alle 210 Werte gegen `kemper_site.CM`. Zur erneuten Extraktion aus den Originalkacheln braucht man zusätzlich Pillow und den lokal hinterlegten Ursprung. Das [Skript](sample_kemper.py) prüft beide SHA-256-Werte und gibt die Dachstatistik auf dem Fehlerkanal aus. Ohne die privaten Lageparameter ist der öffentliche Vergleich ab der Stichprobendatei möglich.

```sh
python3 -m unittest test_kemper_samples
python3 -m studies.sample_kemper dgm1.tif --dom1 dom1.tif --origin "$E0" "$N0" > samples.csv
cmp samples.csv studies/kemper-samples.csv
```

| Kachel | SHA-256 der GeoTIFF-Datei |
|---|---|
| DGM1 | `7731b2e4b86f7ac646b20f7cbbf647ab2277f12b44c88ac011f3c6fc6e5c902a` |
| DOM1 | `fbf1ec1e4f6fdc6fc0bbe4fd93c95f0cfb0dd83fe170be06823af37a8d866be6` |

### Umsetzung im Modell

Die Differenzen zeigen nur die Umsetzung der Stichproben im Modell.

| Ort im Modell (x, y) | DGM1 relativ zum Hof | Platten über Hof | Modell minus Stichprobe |
|---|---:|---:|---:|
| Nordwestrand (0, 0) | +206 cm | 13 | +2 cm |
| Nordhang (24, 0) | +269 cm | 17 | +3 cm |
| Einfahrt (72, 0) | +34 cm | 2 | −2 cm |
| Hof (72, 28) | −2 cm | 0 | +2 cm |
| Garten (24, 60) | +36 cm | 1 | −20 cm |
| Garten (56, 60) | −15 cm | 0 | +15 cm |

Der Hof bleibt eben. Die Zufahrt folgt der Höhe ihrer Mittellinie und weitet sich zum Hof auf. Das Haus hat im [Teilemodell](kemper-review.md) einen gemeinsamen Unterboden. Deshalb liegen Terrasse und Hof auf gleicher Höhe. Im Garten halbiert das Modell positive Höhenunterschiede vor dem Runden und schneidet Vertiefungen am Hofniveau ab. An den Glaswänden sind Böschungen zurückgenommen. Breiten der Wege, Beläge und Stufenverlauf sind Annäherungen.

## Geodaten und Prüfung

Land Nordrhein-Westfalen, Bezirksregierung Köln, Geobasis NRW · [Metadaten DGM1](https://www.opengeodata.nrw.de/produkte/geobasis/hm/dgm1_tiff/dgm1_tiff/dgm1_meta.zip) und [Metadaten DOM1](https://www.opengeodata.nrw.de/produkte/geobasis/hm/dom1_tiff/dom1_tiff/dom1_meta.zip) · Kachel `32_372_5677_1_nw_2020` · Stand 18.12.2020 · ETRS89/UTM32, DHHN2016. Die angegebene Genauigkeit von 0,20 m gilt für die Ausgangsdaten. Die Einpassung der Dächer, das Meterraster und die Modellierung bringen weitere Unsicherheit mit sich. Es gelten die [Nutzungsbedingungen von Geobasis NRW](https://www.bezreg-koeln.nrw.de/system/files/media/document/file/lizenzbedingungen_geobasis_nrw.pdf) mit der [Datenlizenz Deutschland – Zero – Version 2.0](https://www.govdata.de/dl-de/zero-2-0).

`python3 -m unittest test_kemper_site test_studies` prüft die gebauten Profile, den freien Zugang und den Verbund mit und ohne Gelände und Dach.
