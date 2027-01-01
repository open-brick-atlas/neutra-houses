# Lovell Health House · Hang am Dundee Drive

[4616 Dundee Drive, Los Angeles, Kalifornien](https://tile.loc.gov/storage-services/master/pnp/habshaer/ca/ca0200/ca0236/data/ca0236data.pdf#page=2) liegt am oberen Ende der Straße. Auf OpenStreetMap sind der [Hausumriss](https://www.openstreetmap.org/way/426658941) und der [Verlauf des Dundee Drive](https://www.openstreetmap.org/way/172083763) einzeln einsehbar. Kartendaten © [OpenStreetMap-Mitwirkende, ODbL](https://www.openstreetmap.org/copyright).

## Historische Bezugshöhen

Der Beckenweg ist die Bezugsebene. Die Höhen für Wohnen und Eingang stehen im [HABS-Schnitt 2, Blatt 8](https://tile.loc.gov/storage-services/master/pnp/habshaer/ca/ca0200/ca0236/sheet/00008a.tif). Für die Straße übernimmt das Modell die obere Grundstückshöhe aus dem [Bericht, S. 8](https://tile.loc.gov/storage-services/master/pnp/habshaer/ca/ca0200/ca0236/data/ca0236data.pdf#page=9). Das passt zu den rund 4′ 6″ zwischen Eingangsterrasse und Straße auf [S. 3](https://tile.loc.gov/storage-services/master/pnp/habshaer/ca/ca0200/ca0236/data/ca0236data.pdf#page=4). Eine Noppe entspricht 40 cm, eine Platte 16 cm im Gebäudemaß.

| Bezug | HABS | Platten über Beckenweg | Modell minus Quelle |
|---|---:|---:|---:|
| Südlicher Beckenweg | 769′ | 0 | 0 mm |
| Wohnen, Patio und angrenzender Rasen | 781′ 5″ | 24 | +55 mm |
| Eingangsterrasse | 792′ | 44 | +30 mm |
| Dundee Drive am oberen Podest | 796′ 6″ | 52 | −62 mm |

Die genaue Höhe des Rasens ist offen. Er schließt im Modell bündig an den Patio an. Die graue Straßenkante folgt dem Bogen auf [Blatt 5](https://tile.loc.gov/storage-services/master/pnp/habshaer/ca/ca0200/ca0236/sheet/00005a.tif). Am oberen Podest beträgt der Unterschied zum Eingang damit 1,28 m statt rund 1,37 m.

## Hangprofile und Grenzen

In der [Südansicht, Blatt 6](https://tile.loc.gov/storage-services/master/pnp/habshaer/ca/ca0200/ca0236/sheet/00006a.tif) steigt die Geländelinie zwischen Beckenweghöhe und Rasen von etwa (1275, 885) bis (1530, 735) an. Die Bildpunkte zählen von links oben bei einer Abbildung von 2.600 Pixeln Breite. Das ergibt einschließlich des Absatzes rund 59 % mittlere Steigung in der Ansicht. Im [lokalen Raster](lovell-review.md) steigt das Gelände vor der Südwand bei y = 32 von x = 33 bis 48 um 23 Platten auf 15 Noppen, etwa 61 %. An der [Nordseite, Blatt 7](https://tile.loc.gov/storage-services/master/pnp/habshaer/ca/ca0200/ca0236/sheet/00007a.tif), beginnt der Anstieg weiter westlich. Die Zwischenstufen, seitlichen Versätze, Erd- und Grüntöne sind Modellentscheidungen. Die Ansichten liefern keine flächige Höhenaufnahme.

Der Sockel schneidet den Hang auf Höhe des Beckenwegs ab. Der flache grüne Rand im Südwesten markiert diesen Schnitt. Der Keller unter dem Beckenweg, der Abstieg zum früheren Tennisplatz, die Garage und der weitere Hang bis etwa 695′ bei Aberdeen liegen außerhalb des Ausschnitts. Der schmale Übergang vom Podest zur Straße ruht auf dem östlichen Widerlager. Die Geländegruppe allein benötigt daher das Haus mit Sockel als Unterbau. Mit `python3 -m unittest test_lovell_site test_studies` lassen sich Profile, Podestanschluss und Teileverbund mit und ohne Gelände und Dach prüfen.

## Gegenprobe mit offenen Höhendaten

Zwei Laserscans aus der Luft erlauben eine Kontrolle unabhängig von der Bauaufnahme. Der U.S. Geological Survey stellt die Geländemodelle des 3D Elevation Program (3DEP) über [The National Map](https://apps.nationalmap.gov/downloader/) bereit. Ausgewertet wurde jeweils die 1-m-Kachel x38y378 für [2015/16](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1m/Projects/CA_LosAngeles_2016/metadata/USGS_one_meter_x38y378_CA_LosAngeles_2016_meta.xml) und [2023/24](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1m/Projects/CA_LosAngeles_B23/metadata/USGS_1M_11_x38y378_CA_LosAngeles_B23.xml). Der Höhenbezug ist NAVD88. Für den Vergleich mit HABS zählen nur Höhenunterschiede.

Der Modellursprung liegt für diese Näherung an der Nordwestecke des Hausumrisses (OSM-Knoten 4259339677) bei 381224,629 m Ost und 3776015,757 m Nord in NAD83 / UTM 11N (EPSG:26911). Die Kante zum Knoten 4259339672 bestimmt die x-Richtung, 24,88° südlich von Gitterost. Die y-Achse verläuft rechtwinklig dazu nach Südwesten. Die Nachkommastellen dienen der Reproduktion. Die Lage des historischen Hauses im heutigen Raster bleibt unsicher.

| Höhenanstieg zwischen zwei Rasterpunkten (x, y) | USGS 2015/16 | USGS 2023/24 | Modell |
|---|---:|---:|---:|
| Südhang (33, 32) → (48, 32) | 3,25 m | 2,95 m | 3,68 m |
| Rasen (65, 32) → Straße (86, 16) | 4,69 m | 4,68 m | 4,48 m |
| Nordseite (31, −2) → (46, −2) | 2,16 m | 0,74 m | 3,68 m |

Die Höhen sind bilinear aus den vier benachbarten Zellmitten interpoliert. Am zuverlässigsten erscheint die Differenz zwischen Rasen und Straße. Verschiebt man beide Endpunkte gemeinsam um jeweils 1 m in die vier Achsrichtungen, ergeben sich über beide Datensätze 4,54 bis 4,81 m. An der Nordseite weichen die beiden Raster bereits am Ausgangspunkt um 5,19 m voneinander ab.

Am Südhang ergeben sich auf 6 m Länge rund 54 % und 49 % Steigung. Im Streifen 32 ≤ x < 48 und 32 ≤ y < 36 enthält jedoch weder die [LARIAC-Punktwolke von 2016](https://www.fisheries.noaa.gov/inport/item/55233) ([Kachel 6471_1863d](https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/laz/geoid18/8651/20160202_CA_LosAngeles_2016_L4_6471_1863d.copc.laz)) noch die [USGS-Punktwolke CA_LosAngeles_1_B23](https://usgs-lidar-public.s3.amazonaws.com/CA_LosAngeles_1_B23/ept.json) einen als Boden klassifizierten Messpunkt (LAS-Klasse 2). Die Raster überbrücken dort eine Messlücke. Für die Stufen unmittelbar am Haus bleibt deshalb das historische Profil maßgeblich.
