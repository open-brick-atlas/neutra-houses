# Cytron House · Das Bücherregal am Ostfenster

[3D-Ansicht](https://open-brick-atlas.github.io/neutra-houses/?ansicht=regal) · [Blatt A–05](cytron-a05.svg) · [Einbau in acht Schritten](cytron-regal.ldr) · [46 Teile](cytron-regal.csv) · [Prüfungen](test_regal.py)

![Innenstudie mit durchlaufender Bücherreihe, Sofa und Kamin](regal.svg)

*Blick nach Osten, Norden links. Eigene Zeichnung von Open Brick Atlas nach der Innenaufnahme. Bücher, Ausblick und Beschläge sind zeichnerisch interpretiert.*

## Befund am Haus

[Sally Cytron Gati, Denkmaldossier S. 35](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=35) beschreibt eingebaute Bücherregale über dem braunen Ledersofa und Holzschränke neben dem Kamin. Der [Gesamtplan, S. 47](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=47) gibt die Orientierung vor. Für die Innenansicht nutzen wir drei Aufnahmen aus der [Galerie des Neutra Institute](https://neutra.org/project/mr-and-mrs-leo-cytron-house/), Bildnachweis Shulman Photo Archive, Getty Research Institute. Die Nummern folgen den Dateinamen.

| Aufnahme | Was sich erkennen lässt |
|---|---|
| [02 · Zum Kamin](https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-2.jpg) | Die obere Abdeckung steht vor den Buchrücken vor. Die Schrankfront am Kamin schließt im rechten Winkel an. |
| [03 · Zum Ostfenster](https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-3.jpg) | Vier fast gleich hohe Reihen neben der Lehne. Im zweiten Fach von unten liegen zwei Stapel. Das oberste Fach läuft hinter dem Sofa weiter. |
| [04 · Zum Essbereich](https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-4.jpg) | Drei Sitzpolster, zurückgesetzter Unterbau und ein schmaler Zwischenraum über der Lehne. |

Das Haus wurde 1961 fertiggestellt. [Getty, Auftrag 3679](https://www.getty.edu/research/collections/component/10TYB6) datiert die Aufnahmeserie auf 1964. Der genaue Bestand der Bücher zum Einzug ist offen. Die Fotos bleiben beim Archiv. Auf Blatt A–05 stehen die freie Innenzeichnung und die aus den Bauteilen errechnete Ansicht übereinander. Nur die untere Ansicht ist beim A3-Druck in Originalgröße maßstäblich (1 ∶ 25, bezogen auf die aus dem Modell zurückgerechneten Gebäudemaße).

## Vier Fächer in acht Lagen

Auf [Bild 03](https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-3.jpg) lesen wir im mittleren Regalbereich ungefähr bei x = 320 die Höhen der Kanten ab. Die [Bildpunkte](fotopunkte.json) beziehen sich auf 768 × 622 Pixel einschließlich Rand, vom linken oberen Bildpunkt aus. Die [Brüstung am Ostfenster](fassaden.md) setzt mit acht Plattenlagen die Höhe für den Einbau. Für eine Bildzeile y rechnen wir darum mit 8 × (410 − y) / (410 − 276).

| Kante von oben | Zeile in Pixeln | Höhe in Plattenlagen | Modell |
|---|---:|---:|---:|
| Deckplatte | 276 | 8,00 | 8 |
| Unter dem durchlaufenden Fach | 308 | 6,09 | 6 |
| Zwischenbrett | 342 | 4,06 | 4 |
| Unteres Brett | 374 | 2,15 | 2 |
| Sockel | 410 | 0,00 | 0 |

Nur die drei inneren Kanten prüfen die Gleichteilung. Endpunkte und Gesamthöhe sind vorgegeben. Schon bei vier Pixeln Ablesespielraum pro innerer Kante variiert deren Position um rund 0,24 Plattenlagen, wenn die Endpunkte fest bleiben. Die dünnen Bretter bekommen im Modell dieselbe Dicke wie eine Buchgruppe. Damit stimmen die Abstände der Reihen besser als die Brettstärken.

Zwischen den Bildspalten 248 und 478 liegen die unteren Fächer. Bei gleicher Bildskala in beiden Achsen ergibt sich aus der Breite und der angesetzten Höhe (230 / 134) × 1,28 m ≈ 2,20 m oder 5,49 Noppen. Perspektive und Verdeckung lassen fünf oder sechs Noppen plausibel erscheinen. Wir behalten die sieben Noppen der Sofabreite und zwei für den Abschluss zum Kamin bei. Im 14 Noppen langen Fensterband bleiben damit fünf Noppen für die drei unteren Reihen.

| Modellentscheidung | Raster | Am Modell 1 ∶ 50 | Auf das Haus hochgerechnet |
|---|---:|---:|---:|
| Obere Reihe bis zur Türseite | 14 Noppen | 112 mm | 5,60 m |
| Untere Reihen zwischen Sofa und Schrank | 5 Noppen | 40 mm | 2,00 m |
| Tiefe des Bücherregals | 1 Noppe | 8 mm | 0,40 m |
| Gesamttiefe mit Sofa | 3 Noppen | 24 mm | 1,20 m |
| Deckplatte über dem Boden | 8 Lagen | 25,6 mm | 1,28 m |

Die Tiefe und der Abschluss am Kamin sind Annahmen. Die Deckplatte schließt im Raster bündig ab. Der kleine Überstand, einzelne Buchrücken, der Luftspalt über den Polstern und der genaue Anschluss des seitlichen Schrankes bleiben vereinfacht. Die Schwarzweißbilder bestimmen keine Buchfarben.

## Probebau

Im [Modell](cytron.py) belegt die hintere Reihe die Felder x = 12 bis 25 bei y = 29. Der Boden liegt bei z = 4, die sieben transparenten Paneele beginnen eine Noppe weiter östlich bei z = 12. Das [separate LDraw-Modell](cytron-regal.ldr) verschiebt den Einbau um 12 und 27 Noppen sowie vier Plattenlagen zum eigenen Ursprung. Die [Teileliste](cytron-regal.csv) ist eine Teilmenge der [Hausliste](cytron-haus.csv). Beim Bau des ganzen Hauses jedes Teil nur einmal zählen.

| Schritt | Neu | Insgesamt | Aufbau |
|---|---:|---:|---|
| 1 | 5 | 5 | Sockel und unterste Buchgruppen auf ebener Fläche ausrichten |
| 2 | 6 | 11 | Sitzträger mit Überstand und erstes Brett |
| 3 | 14 | 25 | Polster, Lehne, seitlicher Abschluss und zweites Fach |
| 4 | 2 | 27 | Brett zwischen den mittleren Reihen |
| 5 | 4 | 31 | Dritte Bücherreihe |
| 6 | 2 | 33 | Langes Brett verbindet Lehne und Regal |
| 7 | 11 | 44 | Durchgehende obere Bücherreihe |
| 8 | 2 | 46 | Glatte Deckfliesen mit versetzter Fuge |

Die Lehne nutzt in [LDraw-Farbe 308](https://library.ldraw.org/documentation/quick-reference-guides/colour-definition-reference) die Steine [3004](https://www.bricklink.com/catalogItemIn.asp?P=3004&colorID=120&in=S) und [3005](https://www.bricklink.com/catalogItemIn.asp?P=3005&colorID=120&in=S). Die mittlere Lehnenpartie ist geteilt, damit der seltene dunkelbraune [1×3-Stein](https://www.bricklink.com/v2/catalog/catalogitem.page?P=3622) entfallen kann.

**Verbund.** Der fertige Einbau bildet allein eine zusammenhängende Gruppe mit 101 Noppenkontakten. 17 Teile greifen nach unten an nur einer Noppe. Im fertigen Einbau hat jedes Teil insgesamt mindestens zwei Kontakte. Vor dem Anbringen der oberen Bretter sind einzelne Abschnitte lose. Am Probebau wären zuerst der Überstand der Sitzfläche und die Stabilität des langen Bretts beim Aufdrücken zu prüfen. Klemmkräfte und Lieferbarkeit sind offen.

**Stand [PR #5](https://github.com/open-brick-atlas/neutra-houses/pull/5) im Vergleich mit [PR #4](https://github.com/open-brick-atlas/neutra-houses/pull/4).** 46 Teile ersetzen 19 bisherige Möbelteile. Vier zusätzliche Bodenteile ergeben insgesamt 1.676 Teile. Zwei Streifen aus je einer 1×4- und einer 1×3-Fliese vermeiden einzelne kleine Bodenfliesen vor dem Regal und unter der Sitzkante. Außerhalb des Einbaus liegen 1.063 Fugenabschnitte übereinander. Mit Einbau kommen 54 hinzu, davon 12 innerhalb des Möbels. Die Gesamtzahl steigt von 1.083 auf 1.117. Die [Regressionstests](test_cytron.py) prüfen den restlichen Bau und den Anteil des Einbaus getrennt.

Der spätere [Umbau der Kaminecke](kamin.md) ändert den Bodenanschluss und die Gesamtzahlen. Die 46 Teile des Regals mit Sofa und die acht Bauschritte bleiben gleich.
