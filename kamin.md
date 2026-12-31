# Cytron House · Kaminecke und Einbauschränke

[Wohnecke in 3D](https://open-brick-atlas.github.io/neutra-houses/?ansicht=wohnecke) · [Kamin in neun Schritten](https://open-brick-atlas.github.io/neutra-houses/?ansicht=kamin) · [Blatt A–06](cytron-a06.svg) · [LDraw](cytron-kamin.ldr) · [Teileliste](cytron-kamin.csv)

[![Blick nach Süden, links das Regal am Ostfenster, in der Mitte die Holzfronten, rechts der Kamin](kamin.svg)](cytron-a06.svg)

## Vom Regal zum Kamin

Im Sitzen läuft das oberste Bücherfach hinter der Lehne entlang. Am Ende des [Regals](regal.md) knickt die Möblierung nach Westen ab. Zwei Schrankfelder führen zum Kamin. Ihre Oberkante setzt sich in der Unterkante der Haube fort. Darunter zieht sich eine zweite Linie über die ganze Breite der Ecke. Sie gehört zur vorderen Kante einer niedrigen, vorspringenden Platte.

| Quelle | Was sich daraus ablesen lässt |
|---|---|
| Neutra Institute, [Bild 02](https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-2.jpg) und [Bild 03](https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-3.jpg) | Helle Haube, versetzte Fugen in der Rückwand, zwei glatte Schrankfelder, Fugen auf der Platte und ein zurückliegender Sockel. Die zweite Perspektive zeigt den Anschluss ans Ostregal. |
| Sally Cytron Gati, [Familienbericht im Denkmaldossier der Stadt Los Angeles, PDF-S. 35](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=35) | Gaskamin, benachbarte Holzschränke mit Drucköffnung und eingebautes braunes Ledersofa mit Bücherregalen. |
| [Denkmaldossier vom 18. Mai 2017, PDF-S. 14](https://planning.lacity.gov/StaffRpt/CHC/2017/5-18-2017/6_CytronHouse_2249%20N%20Benedict%20Canyon%20Drive.pdf#page=14) | Die Beschreibung späterer Veränderungen erwähnt die Ziegel am Kamin. Daraus folgt keine Materialangabe für die Platte. |
| [Architecture/West, August 1966, S. 29](https://www.usmodernist.org/AW/AW-1966-08.pdf#page=29) | Die Bildunterschrift zur Aufnahme von Julius Shulman ordnet Sitzbank und Bücherregal ausdrücklich der Kaminecke zu. |
| [Grundriss im Denkmaldossier, PDF-S. 47](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=47) | Orientierung der Wohnraumecke im Haus. Auf [A–01](cytron-a01.svg) liegt Norden rechts, beim Blick zum Kamin auf A–06 liegt Osten links. |

Die Fugen sind sichtbar. Das Material der Platte, ihre innere Tragkonstruktion und die Beschläge der Schränke bleiben offen. Die obere Zeichnung auf A–06 ist eine freie perspektivische Studie. Die Front und der Schnitt C–C darunter zeigen die tatsächlich gesetzten Modellteile im Druckmaßstab 1 ∶ 25.

## Abgleich mit Bild 02

Die [Bildpunkte](fotopunkte.json) unter `fireplace` beziehen sich auf die Aufnahme mit 1.000 × 806 Pixeln und Ursprung links oben. Die Fotografie ist perspektivisch. Wir vergleichen die Teilung der Front und zwei Höhen bei vorgegebenem Modellraster. Die absolute Größe ist damit nicht gemessen.

- **Breite.** Bei x ≈ 422, 490, 560 und 710 liegen linker Schrankrand, Mittelfuge und die beiden Haubenkanten. Auf acht Noppen normiert ergibt das 0, 1,89, 3,83 und 8. Das Modell teilt in 2 + 2 + 4 Noppen. Bei festen Außenkanten beträgt die größte Abweichung im Bild sechs Pixel.
- **Höhe.** Wir setzen die Deckenlinie bei y ≈ 284 und den teilweise verdeckten Bodenanschluss bei y ≈ 495 an. Der Abstand entspricht den angenommenen 15 Wandlagen des [Hausmodells](cytron.md). Für die Haubenunterkante bei y ≈ 415 ergeben sich 5,69 Lagen über dem Boden, für die Platte am Schrank bei y ≈ 465 sind es 2,13. Gerundet sind das sechs und zwei Lagen. Die Rückprojektion weicht um weniger als fünf Pixel ab. Diese Toleranz gilt bei festen Bezugslinien. Sie erfasst weder die unsichere Bodenlage noch perspektivische Verkürzung.
- **Tiefe.** Der Überstand beträgt im Modell eine Noppe. Die Tiefe lässt sich aus dieser Aufnahme allein nicht kalibrieren. Die Dicke von einer Plattenlage und die Farben folgen dem Teilesortiment. Die beiden Fronten bleiben fest. Brenner, Leitungen und Drucköffner sind nicht nachgebildet.

| Maß im Modellraster | Noppen oder Plattenlagen | Modell 1 ∶ 50 | Rückrechnung |
|---|---:|---:|---:|
| Gesamtbreite | 8 Noppen | 64 mm | 3,20 m |
| Tiefe einschließlich Überstand | 3 Noppen | 24 mm | 1,20 m |
| Überstand der Platte vor dem Sockel | 1 Noppe | 8 mm | 0,40 m |
| Oberkante der Platte | 2 Lagen | 6,4 mm | 0,32 m |
| Lichter Abstand zur Haube | 4 Lagen | 12,8 mm | 0,64 m |
| Schrankoberkante und Unterkante der Haube | 6 Lagen | 19,2 mm | 0,96 m |
| Oberkante der Haube | 15 Lagen | 48 mm | 2,40 m |

## Separater Probebau

Im [Viewer](https://open-brick-atlas.github.io/neutra-houses/?ansicht=kamin) „9 Schritte“ wählen. „Wohnecke“ zeigt, wie die Schränke an das Regal stoßen. Alle 18 Teile aus der [Teileliste](cytron-kamin.csv) sind in der [Hausliste](cytron-haus.csv) enthalten. Der lokale Ursprung der [LDraw-Datei](cytron-kamin.ldr) liegt im Haus bei x = 12, y = 21 und z = 4. Die Noppenachsen x und y zeigen nach Norden und Osten, z zählt Plattenlagen.

| Schritt | Neu | Gesamt | Montage |
|---|---:|---:|---|
| 1 | 1 | 1 | Schwarze 2×8-Platte als Sockel ausrichten. |
| 2 | 3 | 4 | Hinten eine 1×8-Platte setzen. Davor zwei glatte 2×4-Fliesen mit je einer frei auskragenden Reihe aufdrücken. |
| 3 | 5 | 9 | Erste dunkle Lage, hellen Pfeiler und beide Schrankfronten auf die hintere Reihe setzen. |
| 4 | 1 | 10 | Eine 1×3-Platte über die erste Mauerfuge legen. |
| 5 | 2 | 12 | In der dritten Lage die kurze und die lange Platte gegenüber Schritt 3 vertauschen. |
| 6 | 3 | 15 | Mauer und Pfeiler abschließen. Die Schrankfronten mit einer glatten 1×4-Fliese verbinden. |
| 7 | 1 | 16 | Weißen 2×4-Stein auf vier Noppen hinter der Öffnung setzen. |
| 8 | 1 | 17 | Zweiten Stein bündig aufdrücken. |
| 9 | 1 | 18 | Dritten Stein bündig bis zur Trägerunterkante ergänzen. |

## Anschluss und Grenzen der Prüfung

Der [Test](test_kamin.py) prüft in jedem Schritt einen zusammenhängenden Verbund. Das fertige Detail hat 58 Noppenkontakte zwischen 21 Teilepaaren. Vier Teile greifen nach unten an einer einzelnen Noppe. Im fertigen Detail hat jedes Teil insgesamt mindestens zwei Kontakte. Beide Fliesen greifen mit je vier Noppen auf den Sockel. Unter ihrer Vorderkante bleibt eine Lage Luft.

Im Gesamtmodell greift der Sockel mit 16 Noppen auf zwei Bodenplatten. Die Haube trägt oben zwei Trägerplatten mit sechs und zwei Kontakten. Eine 2×2-Fliese überspannt deren Stoß. Die 1×2-Halteplatte bei y = 22 gehört zum Tragwerk des Hauses. Die sechs [Haltepunkte des Dachs](cytron.md#dach-als-eigene-baugruppe) bleiben unverändert. Beim praktischen Versuch sollte man zuerst prüfen, ob sich die Haube beim Abnehmen des Dachs löst und wie sich die freie Vorderkante beim Andrücken der Fliesen verhält. Das Rastermodell berechnet keine Klemmkräfte.

**Stand [PR #7](https://github.com/open-brick-atlas/neutra-houses/pull/7), vor der [Schrankwand](schrank.md).** Gegenüber [PR #5](https://github.com/open-brick-atlas/neutra-houses/pull/5) ersetzen 18 Teile die bisherige Kaminform aus 27 Teilen. Eine durchgehende 2×12-Platte verbindet Regal und Ostwand am Boden. Zusammen mit den geänderten Bodenstreifen sinkt die Zahl der Bodenteile von 146 auf 144. Das Gesamtmodell umfasst 1.665 Teile. Die Zahl deckungsgleicher Fugenabschnitte sinkt von 1.117 auf 1.074. Davon entfallen 1.023 auf den Bau ohne Regal und 51 auf das Regal samt Anschlüssen. Die [Regaldatei](cytron-regal.ldr) und die 251 Teile des Dachs bleiben unverändert.
