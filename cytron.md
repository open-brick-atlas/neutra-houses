# Cytron House

**Richard J. Neutra · Los Angeles, Kalifornien · 1961**

Das [Neutra Institute](https://neutra.org/project/mr-and-mrs-leo-cytron-house/) beschreibt den Weg über einen Bach und die Beziehung zu den alten Bäumen. Zum Charakter des Hauses gehören die gestaffelten Baukörper, die offenen Ecken unter dem Flachdach und die Übergänge vom Wohnraum zur Terrasse. Das Modell bezieht sich auf die Bauphase von 1961.

[Steckbrief](README.md) · [Eigenzeichnungen als A3-PDF](Cytron-House-Plaene-A3.pdf) · [Interaktives Modell](https://open-brick-atlas.github.io/neutra-houses/#modell) · [Teilgeometrie](cytron.py) · [Prüfregeln](test_cytron.py)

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
| [56](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=56) | Nutzungsgenehmigung vom 17. Oktober 1961 | Zeitliche Einordnung |
| [79](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=79) | Gebäuderegister | Plausibilitätsprüfung der überbauten Fläche |

Die [Kurzbeschreibung der Stadt](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=3) nennt einen eingeschossigen S-förmigen Grundriss und einen angebauten Carport. Der Übersichtsplan verwendet die Bezeichnung Garage. Die Beschreibung der Familie und die [historische Aufnahme](https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-1-1024x838.jpg) stützen den offenen Carport. Die Wand zum Weg bleibt geschlossen.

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

Der [Fassadenvergleich mit Messpunkten und Ablesegrenzen](fassaden.md) prüft Ost und West getrennt. Das Fensterband am Eingang reicht jetzt bis zur Tür bei x = 26. Auf acht Lagen Brüstung folgen sechs Lagen Glas und eine Lage Rahmen. Die meterbezogenen Höhen sind aus dem Modell zurückgerechnet. Das Atelier behält eine niedrigere Brüstung.

- Die [Westansicht von Julius Shulman](https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-10.jpg) zeigt fünf vorstehende Balkenköpfe, die hohe Brüstung am Nordende, bodentiefe Verglasung, den Schornstein und die beiden runden Dachlichter über den Bädern. Die Farbtöne sind angenähert. Die im Foto dunklere Dachfläche über dem Südflügel ist im Modell dunkelgrau.
- Die [Eingangsansicht](https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-8.jpg) und die Beschreibung von Sally Cytron Gati im städtischen Dossier bestimmen Brücke, Platane, Holzbrüstungen und Einbauten. Die Lage des Bachbetts, die Kronenform und der Geländeausschnitt sind frei vereinfacht.
- Die obere Wandkante bei 15 Platten, zwei Lagen Träger und drei Dachlagen sind eine Aufteilung der angenommenen Gesamthöhe von 20 Platten. Oberlichter und der sechs Platten höhere Kamin sowie der Sockel zählen separat. Die Grenzen der Glasfelder folgen den verfügbaren Rasterbreiten. Türen, Beschläge, Haustechnik und schmale Profile sind vereinfacht. Der Viewer zeigt die transparente Hülle der Paneele und die Außenformen der Teile ohne innere Klemmgeometrie. Das Dach ist eine eigene digitale Baugruppe. Die Lösbarkeit am realen Modell bleibt zu erproben.

### Wohnraum am Ostfenster

Der [Einbau aus Regal und Sofa](regal.md) liegt bei y = 29 direkt vor der Brüstung. Die Bücher reichen über der Lehne bis zum seitlichen Abschluss am Kamin. Die untersten drei Reihen beschränken sich auf fünf Noppen neben der Sitzfläche. Im [Grundriss](cytron-a01.svg) verweist die Kontur auf [Blatt A–05](cytron-a05.svg). [Schnitt A](cytron-a04.svg) führt bei x = 21,5 durch Sofa und oberste Bücherreihe. Die Einbautiefe folgt dem Maßraster.

Die [Kaminecke mit zwei Schrankfeldern](kamin.md) schließt bei y = 28 an. Die Haube steht über einer vier Lagen hohen Öffnung. [Blatt A–06](cytron-a06.svg) zeigt die bemaßte Front und in Schnitt C–C die um eine Noppe vorspringende Platte. Die sechs Dachhaltepunkte bleiben erhalten.

Die [Schrankwand zwischen Esszimmer und Küche](schrank.md) steht bei x = 35 und 36. Die Arbeitsplatte reicht bis ans Westfenster. Zwischen Platte und Oberschrank bleibt bei y = 24 ein über die gesamte Tiefe freier Durchlass. [Blatt A–07](cytron-a07.svg) vergleicht beide Fronten.

### Orientierung der Glasflächen

Die Scheiben sollen in der äußeren Wandebene liegen. Die LDraw-Formen [59349](https://library.ldraw.org/library/official/parts/59349.dat) und [4215b](https://library.ldraw.org/parts/8319) haben entgegengesetzte lokale Vorderseiten bei Z = −10 bzw. +10 LDraw-Einheiten. Gegenüber [308bcf2](https://github.com/open-brick-atlas/neutra-houses/commit/308bcf2572059ac4aa7d9e62a0621b52ceb0c711) sind zehn Drehungen im Export korrigiert. An der Ostseite kommen jetzt sieben Paneele [87552](https://library.ldraw.org/library/official/parts/87552.dat) mit Außenfläche bei lokal +Z hinzu. Sie ersetzen drei Paneele 4215b und den Holzstreifen neben der Tür. Der [Fassadentest](test_cytron.py) prüft alle 20 Außenrichtungen direkt an den Transformationsmatrizen. Die Canvas-Ansicht vereinfacht die Paneele zu transparenten Quadern.

## Dach als eigene Baugruppe

Der [Dachhub](https://open-brick-atlas.github.io/neutra-houses/?ansicht=dach) zeigt einen Konstruktionsvorschlag für das Modell. Die Trennebene liegt bei z = 21 über dem Sockel, also 17 Platten über dem Fußboden. Damit bleiben die Höhe bis zur Dachhaut und die Außenkanten des Hauses unverändert. Der Querträger des Carports liegt jetzt direkt auf der Wandscheibe und der äußeren Stütze.

**Oberlichter.** Im ersten Entwurf war jedes Oberlicht nur über den darunterliegenden Balken mit dem Rest des Modells verbunden. Beim rechnerischen Abheben fehlte 12 Teilen der Verbund. Die drei Öffnungen liegen nun je eine Noppe weiter südlich bei (3, 15), (3, 22) und (36, 23). Das ist eine Entscheidung zugunsten eines freien Lichtwegs im Raster. Jede Öffnung lässt in der unteren Dachlage 2 × 2 Felder frei. Zwei transparente 2×2-Platten in der zweiten Lage greifen jeweils eine Reihe weit auf den Rand. Darüber liegen eine durchsichtige runde Platte und eine runde Fliese. Ein Test verfolgt die zwölf senkrechten Rasterspalten ab der Oberkante der Wände. Damit ist die tatsächliche Lichtdurchlässigkeit der Kunststoffteile noch offen.

**Auflage.** Sechs weiße 1×2-Platten verbinden die beiden Baugruppen über zwölf Noppen. Die übrigen Kontaktflächen sind glatt. Alle 26 unteren Dachplatten liegen auf mindestens zwei Rasterfeldern auf. Von den 419 Auflagefeldern entfallen 407 auf Fliesen. Die 20 Platten ohne Noppenverbindung nach unten sind durch die nächste Lage im Dach befestigt. Darum meldet der Gesamtbericht für `hanging` den Wert 20. Innerhalb beider Baugruppen ist der Wert jeweils null, gemessen oberhalb ihrer jeweiligen untersten Lage.

**Freiraum.** Die ursprüngliche Krone am Eingang versperrte den senkrechten Hub. Der Stamm steht nun bei (20, 40), und zwei Seitenäste sind schmaler gebaut. Die Prüfung erweitert die Projektion des gesamten Dachmoduls in alle Richtungen um eine Noppe und schließt darin jedes feste Teil aus, das über die Trennebene ragt. Der Test umfasst auch den Raum über den Oberlichtern. Er gilt für gerades Anheben im Raster, ohne Neigung und Verformung.

### Aufbau im Modell

Die [MPD-Datei](cytron.mpd) enthält zwei Untermodelle mit jeweils eigenem Nullniveau. Das Dach wird zur Montage um −168 LDraw-Einheiten in Y verschoben. Die [Tests](test_modules.py) vergleichen Teil für Teil mit dem flachen [LDR-Export](cytron.ldr). Die Schritte fassen gleiche Unterkanten zusammen. Insbesondere die großen Flächen können beim Bauen weiter unterteilt werden.

| Schritt im [Dachmodell](https://open-brick-atlas.github.io/neutra-houses/?ansicht=dachbau) | Hinzu kommen | Neu | Gesamt |
|---|---|---:|---:|
| 1 | Untere Plattenlage mit drei Aussparungen | 26 | 26 |
| 2 | Querverbund und transparente Platten | 36 | 62 |
| 3 | Deckfliesen, runde Platten und Schornsteinfuß | 183 | 245 |
| 4 | Runde Abdeckungen der Oberlichter | 3 | 248 |
| 5 | Oberer Stein des Schornsteins | 1 | 249 |
| 6 | Schornsteinabdeckung | 2 | 251 |

Schon nach Schritt 2 hängen die Platten im Kontaktgraphen zusammen. Die erste Lage braucht bis dahin eine ebene Unterlage. Für den Probebau zuerst die Verbindung an einer 1×2-Halteplatte auf einem kurzen Träger mit benachbarten Fliesen untersuchen. Beim späteren Abheben des ganzen Dachs sind vor allem das Durchbiegen über dem Carport und das Mitlösen der Halteplatten zu beobachten.

## Sockel und mechanische Grenzen

Der Sockel enthält 56 × 72 Felder je Lage. Der Vergleich variiert nur den Versatz der quer orientierten mittleren Lage. In [cytron.py](cytron.py) lässt er sich über `Build.foundation(offset)` reproduzieren. Die zweite Lage beginnt beim gewählten Versatz zwei Noppen vor dem linken und zwölf vor dem oberen Rand. Die Randstreifen werden mit kleineren Platten gefüllt.

| Mittlere Lage | Platten gesamt | Überbrückte Fugenabschnitte | Deckungsgleiche Abschnitte |
|---|---:|---:|---:|
| Unversetzt | 103 | 472 | 848 |
| Versetzt | 116 | 1.448 | 0 |

Gezählt werden Nachbarpaare mit Noppenkontakt auf beiden Seiten einer Fuge der unteren Lage. Eine darüberliegende Platte kann beide Noppen verbinden. Die Zahl der möglichen Abschnitte hängt selbst vom Verlegemuster ab. Die Null gilt nur für die zwei Schichtübergänge des Sockels. Mit dem Einbau der [Schrankwand](schrank.md) sinkt die Gesamtzahl deckungsgleicher Abschnitte von 1.074 auf 1.073. 56 Teile haben nur einen einzigen Noppenkontakt, eines weniger als zuvor. Aus diesem Rückgang allein lässt sich keine höhere Steifigkeit ableiten. Der nächste physische Versuch sollte die freie Carportecke, die Glasfront und die schmalen Dachüberstände prüfen. Vor einer Bestellung müssen insbesondere die Farbkombinationen und die exakten Varianten der transparenten Elemente kontrolliert werden.
