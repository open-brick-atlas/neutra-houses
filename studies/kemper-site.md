# Haus Kemper · Vom Nordhang in den Garten

Die Zufahrt fällt von Norden zum Hof unter dem Querflügel ab. Westlich davon steigt das Gelände am Rand des Modells bis 2,72 m über das Hofniveau an. Vor der Pergola öffnet sich die flachere Gartenwiese. Der Ausschnitt umfasst 36,8 × 25,6 m des rund 6.000 m² großen Grundstücks.

Die [Neutra-Gesellschaft](https://neutra-gesellschaft.de/haus-kemper/) beschreibt die Zufahrt, den asphaltierten Hof und die Gartenanlage von Roland Weber. Die [Grundrisse](https://neutra-gesellschaft.de/wp-content/uploads/2023/01/Grundrsiss-1_Haus-Kemper_1309.png) und [Schnitte](https://neutra-gesellschaft.de/wp-content/uploads/2023/01/Grundrsiss-2_Haus-Kemper_1309.png) zeigen eine Variante ohne Schwimmhalle. Die [Fotografien von 1967](archive.md) ergänzen den Befund zur Terrasse. Zur Orientierung im heutigen Straßennetz dient der [Kartenausschnitt in Ronsdorf](https://www.openstreetmap.org/#map=16/51.236/7.177) · [© OpenStreetMap-Mitwirkende](https://www.openstreetmap.org/copyright).

## Vom Höhenraster zur Platte

Die drei großen Dachflächen des Modells wurden mit dem [digitalen Oberflächenmodell DOM1](https://www.opengeodata.nrw.de/produkte/geobasis/hm/dom1_tiff/dom1_tiff/dom1_32_372_5677_1_nw_2020.tif) abgeglichen. Die Schwimmhalle blieb dabei außen vor. Modellnord liegt ungefähr 36° im Uhrzeigersinn zu Gitternord. Die Geländehöhen stammen aus dem [digitalen Geländemodell DGM1](https://www.opengeodata.nrw.de/produkte/geobasis/hm/dgm1_tiff/dgm1_tiff/dgm1_32_372_5677_1_nw_2020.tif). Die Aufnahme von 2020 kann spätere Veränderungen enthalten.

Im [lokalen Raster](kemper_site.py) liegt (0, 0) links oben im Grundriss. 14 × 15 Stützpunkte übernehmen die Werte der jeweils getroffenen Meterzelle, auf Zentimeter relativ zum Hofbezug von 296,64 m über NHN gerundet. Zwischen ihnen wird bilinear interpoliert. Eine Noppe entspricht 40 cm, eine Platte 16 cm. Die Differenzen zeigen nur die Umsetzung der Stichproben im Modell.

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
