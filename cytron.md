# Cytron House

**Richard J. Neutra · Los Angeles, Kalifornien · 1961**

Das [Neutra Institute](https://neutra.org/project/mr-and-mrs-leo-cytron-house/) beschreibt den Weg über einen Bach und die Beziehung zu den alten Bäumen. Zum Charakter des Hauses gehören die gestaffelten Baukörper, die offenen Ecken unter dem Flachdach und die Übergänge vom Wohnraum zur Terrasse. Für das erste Modell ist die Bauphase von 1961 vorgesehen.

[Interaktives Modell](https://open-brick-atlas.github.io/neutra-houses/) · [Teilgeometrie](cytron.py) · [Prüfregeln](test_cytron.py)

## Auswertung der Quellen

Die Studie basiert auf den im Denkmaldossier reproduzierten Zeichnungen. Sie hält den Bauzustand der frühen 1960er Jahre als Entwurfsziel fest. Der Antrag, die Zeichnungen und die spätere Bestandsbeschreibung haben verschiedene Bezugsgrößen. Eine vollständige Ausführungsplanung mit Schnitten liegt der Studie nicht zugrunde.

Das Denkmaldossier der Stadt Los Angeles vom Juli 2017 zeigt Reproduktionen mit unterschiedlichen Bildausschnitten. Die Blattzählung hier beginnt beim PDF-Deckblatt.

| PDF-Blatt | Inhalt | Verwendung |
|---|---|---|
| [47](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=47) | Gesamtplan mit Gelände | Nordrichtung, Versatz der Flügel und Lage des Zugangs |
| [48](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=48) | Ausschnitt mit Schlafbereich, Bädern und Studio | Gebäudekanten und Öffnungen |
| [49](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=49) | Wohn- und Essbereich, Küche und Hauswirtschaft | Gemeinsame Achsen im Wohnraum suchen |
| [50–52](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=50) | Beschriftete Wiedergaben derselben Pläne | Zuordnung der Ausschnitte prüfen |
| [54](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=54) | Bauantrag von 1960, Feld 10 | Gesamtmaße als Prüfwerte |
| [55](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=55) | Lageskizze | Lage auf dem Grundstück abgleichen |

Die [Kurzbeschreibung der Stadt](https://planning.lacity.org/StaffRpt/CHC/2017/5-18-2017/6_CytronHouse_2249%20N%20Benedict%20Canyon%20Drive.pdf#page=2) nennt einen eingeschossigen S-förmigen Grundriss und einen angebauten Carport. Der Übersichtsplan verwendet die Bezeichnung Garage. Die Beschreibung der Familie und die [historische Aufnahme](https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-1-1024x838.jpg) stützen den offenen Carport. Die Wand zum Weg bleibt geschlossen.

## Maßstabsprobe 1 ∶ 50

Alle drei Maße stammen aus Feld 10 des Antrags. Die lange Achse verläuft nach dem Seitenverhältnis des Plans von West nach Ost. Der Dachüberstand wird separat modelliert. Die Zuordnung der Höhe zur Dachhaut ist eine Annahme.

| Angabe | Original | Soll im Modell | Nächster Rasterwert | Abweichung im Modell |
|---|---:|---:|---:|---:|
| Erstes Horizontalmaß | 67′ = 20.421,6 mm | 408,432 mm | 51 Noppen = 408 mm | −0,432 mm |
| Zweites Horizontalmaß | 56′ 5″ = 17.195,8 mm | 343,916 mm | 43 Noppen = 344 mm | +0,084 mm |
| Höhe | 10′ 6″ = 3.200,4 mm | 64,008 mm | 20 Platten = 64 mm | −0,008 mm |

```sh
python3 raster.py x 50 804 677
python3 raster.py z 50 126
```

## Einpassung auf Blatt 47

Die Blattansicht zeigt Süden links, Norden rechts und den Eingang unten im Osten. Der Modellursprung ist die linke obere Außenkante des Schlafraums. X läuft nach rechts, Y nach unten und Z nach oben aus der Zeichnung. Im LDraw-Export entspricht das den Achsen X, Z und −Y. Eine Noppe steht für 400 mm am Bau, eine Plattenlage für 160 mm. Der Nullpunkt der Höhe des Gebäudes liegt auf Lage 4, über drei Lagen Sockel und dem Belag.

Bei einer Anzeige der Seite mit 816 Pixeln Breite lag der gemessene Rahmen bei etwa 315 × 373 Pixeln. Getrennt normiert sind das 7,33 bzw. 7,31 Pixel pro Noppe. Die Kanten wurden entlang der Außenwände und der Carportbegrenzung abgenommen. Die Breite des Südflügels ergibt etwa 12,4, sein östlicher Abschluss etwa 36,5 Noppen. Die Werte in der Tabelle sind gerundete Modellentscheidungen. Die obere Grenze gehört jeweils schon zum nächsten Bereich.

| Bereich | X | Y | Abgleich |
|---|---:|---:|---|
| Schlafzimmer, zwei Bäder, Atelier | 0–12 | 0–37 | Blatt 48 mit Badkernen, Flur und Einbauten |
| Wohnraum mit Kamin und Eingang | 12–29 | 19–31 | Glas zum Westen, Sitzbank am Ostfenster |
| Essen, Küche, Hauswirtschaft | 29–43 | 19–34 | Blatt 49, im Detailblatt gedreht |
| Offener Carport | 29–43 | 34–51 | Eigene Zufahrt im Norden |

**Gegenprobe.** 858 überbaute Rasterfelder ohne Carport ergeben 137,28 m². Auf [Blatt 79](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=79) stehen für Building 1 insgesamt 1.480 ft² oder 137,50 m². Die Differenz von −0,16 % ist eine Plausibilitätskontrolle. Sie sagt wenig über einzelne Zimmer aus. Das Feld „Bldg. Area“ auf Blatt 54 nennt 2.500 ft² mit unklarer Abgrenzung. Dieses Maß wurde zur Skalierung nicht benutzt. Auf Blatt 48 entsprechen 5 Fuß etwa 3,81 Noppen. Vier Noppen ergeben am Gebäude bereits 76 mm Übermaß.

## Beobachtung und Interpretation

- Die [Westansicht von Julius Shulman](https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-10.jpg) zeigt fünf vorstehende Balkenköpfe, die hohe Brüstung am Nordende, bodentiefe Verglasung, den Schornstein und die beiden runden Dachlichter über den Bädern. Die Farbtöne sind angenähert. Die im Foto dunklere Dachfläche über dem Südflügel ist im Modell dunkelgrau.
- Die [Eingangsansicht](https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-8.jpg) und die Beschreibung von Sally Cytron Gati im städtischen Dossier bestimmen Brücke, Platane, Holzbrüstungen und Einbauten. Die Lage des Bachbetts, die Kronenform und der Geländeausschnitt sind frei vereinfacht.
- Die obere Wandkante bei 15 Platten, zwei Lagen Träger und drei Dachlagen sind eine Aufteilung der angenommenen Gesamthöhe von 20 Platten. Oberlichter und der sechs Platten höhere Kamin sowie der Sockel zählen separat. Die Grenzen der Glasfelder folgen den verfügbaren Rasterbreiten. Türen, Beschläge, Haustechnik und schmale Profile sind vereinfacht. Der Viewer zeigt die transparente Hülle der Paneele und die Außenformen der Teile ohne innere Klemmgeometrie. Das Dach lässt sich digital ausblenden. Eine separate abnehmbare Baugruppe ist noch nicht erprobt.

## Sockel und mechanische Grenzen

Der Sockel enthält 56 × 72 Felder je Lage. Der Vergleich variiert nur den Versatz der quer orientierten mittleren Lage. In [cytron.py](cytron.py) lässt er sich über `Build.foundation(offset)` reproduzieren. Die zweite Lage beginnt beim gewählten Versatz zwei Noppen vor dem linken und zwölf vor dem oberen Rand. Die Randstreifen werden mit kleineren Platten gefüllt.

| Mittlere Lage | Platten gesamt | Überbrückte Fugenabschnitte | Deckungsgleiche Abschnitte |
|---|---:|---:|---:|
| Unversetzt | 103 | 472 | 848 |
| Versetzt | 116 | 1.448 | 0 |

Gezählt werden Nachbarpaare mit Noppenkontakt auf beiden Seiten einer Fuge der unteren Lage. Eine darüberliegende Platte kann beide Noppen verbinden. Die Zahl der möglichen Abschnitte hängt selbst vom Verlegemuster ab. Die Null gilt nur für die zwei Schichtübergänge des Sockels. Im Modell insgesamt bleiben 1.215 deckungsgleiche Abschnitte. 60 Teile haben nur einen einzigen Noppenkontakt. Der nächste physische Versuch sollte die freie Carportecke, die Glasfront und die schmalen Dachüberstände prüfen. Vor einer Bestellung müssen insbesondere die Farbkombinationen und die exakten Varianten der transparenten Elemente kontrolliert werden.
