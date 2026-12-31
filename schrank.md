# Cytron House · Ein Schrank für zwei Räume

[Vom Esszimmer](https://open-brick-atlas.github.io/neutra-houses/?lang=de&ansicht=schrank) · [Von der Küche](https://open-brick-atlas.github.io/neutra-houses/?lang=de&ansicht=kueche) · [Blatt A–07](cytron-a07.svg) · [LDraw](cytron-schrank.ldr) · [Stückliste](cytron-schrank.csv)

![Eigene Perspektivstudie vom Essplatz nach Norden. Links das Fensterband, rechts die Durchreiche über der dunklen Platte.](schrank.svg)

Von der Esszimmerseite aus wirkt die Front wie eine Holzvertäfelung. Auf der Rückseite stehen die Teller griffbereit. Eine Durchreiche über der Arbeitsplatte verbindet beide Räume. Am Fenster endet der hohe Schrank zwei Noppen vor dem Ende der Platte. Am anderen Ende bleibt der Weg zwischen den Räumen frei.

## Welche Seite ist belegt?

| Quelle | Ablesung und Umsetzung |
|---|---|
| [Grundriss, PDF-S. 49](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=49) und [Übersicht, S. 47](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=47) | Küche nördlich des Essplatzes. Auf [A–01](cytron-a01.svg) liegt Norden rechts, Westen oben. |
| [Sally Cytron Gati, Familienbericht, PDF-S. 35](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=35) | Die Familie beschreibt die trennenden Holzschränke und ihre Doppelnutzung als Küchenschränke mit Schiebetüren aus glasähnlichem Kunststoff. |
| [Bild 04 · aus dem Wohnraum](https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-4.jpg) | Das Band unter den Oberschränken erscheint geschlossen. Der weite Blick erlaubt einen Vergleich mit der angenommenen Raumhöhe. |
| [Bild 05 · vom Esstisch](https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-5.jpg) | Drei fast gleich breite Felder. Rechts über der dunklen Platte ist die Durchreiche offen. Diese Stellung zeigen wir. |
| [Bild 07 · aus der Küche](https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-7.jpg) | Links liegt eine helle Schiebefront, rechts sind drei Fächer mit Geschirr zu erkennen. Die Ansicht ist gegenüber der Esszimmerseite seitenverkehrt. |

Die Fotos stammen aus der [Galerie des Neutra Institute](https://neutra.org/project/mr-and-mrs-leo-cytron-house/) mit Aufnahmen von Julius Shulman. Die abweichenden Ansichten von 04 und 05 legen zwei Stellungen nahe. Die Führung des Verschlusses bleibt offen. Der Familienbericht belegt die Schiebetüren am Geschirrschrank. Ob die Durchreiche denselben Mechanismus hatte, lässt sich daraus nicht ableiten.

## Vom Foto zum Raster

Die [Bildpunkte](fotopunkte.json) unter `cabinet` beziehen sich auf die vollständigen Webbilder mit Ursprung links oben. Die folgenden Werte sind Näherungen. Beide Fotos werden an derselben angenommenen Höhe des [Hausmodells](cytron.md) orientiert. Perspektive, verdeckte Kanten und verschiedene Tiefen im Bild begrenzen die Aussagekraft.

1. **Raumhöhe aus Bild 04 als Bezug.** Zwischen Schrankkopf bei y ≈ 283 und geschätztem Boden bei 457 liegen 174 Pixel. Wir setzen hier die 15 Plattenlagen des Hausmodells an. Die Oberkante der Arbeitsplatte liegt bei y ≈ 402, die Unterkante des Oberschranks bei 372. Das ergibt 15 × 55 / 174 ≈ 4,74 und 15 × 85 / 174 ≈ 7,33 Lagen über dem Boden. Wir setzen die Kanten auf 5 und 7 Lagen. Verschiebt man nur den angenommenen Boden um ±5 Pixel, ergeben sich rund 4,44 bis 5,03 bzw. 7,10 bis 7,54 Lagen.
2. **Breite aus zwei Blickwinkeln.** Eine Platte ist 3,2 mm hoch, eine Noppe steht für 8 mm Rasterweite. Aus Bild 04 folgen für die obere Front (502 − 395) / 174 × 15 × 0,4 ≈ 3,69 Noppen. In Bild 05 ist der Oberschrank 488 − 169 = 319 Pixel hoch. Mit den gewählten acht Lagen ergeben sich (742 − 349) / 319 × 8 × 0,4 ≈ 3,94 Noppen. Wir wählen vier.
3. **Teilung.** Bild 05 zeigt Breiten von etwa 133, 127 und 133 Pixeln. Eine maßstäbliche Dreiteilung würde je 1⅓ Noppen erfordern. Wir halten die Symmetrie mit 1 + 2 + 1 und verbreitern damit das mittlere Feld. An der Küchenfront zeigt Bild 07 bei x ≈ 216, 378 und 445 die Abfolge von Schieber und Geschirr. Wegen der starken Verkürzung ist die hälftige Teilung auf der Rückseite eine Entwurfsentscheidung.
4. **Durchreiche.** Die sichtbare Öffnung reicht in Bild 05 von x ≈ 546 bis 684. Das sind 138 / 393 × 4 ≈ 1,40 Noppen. Der Abstand von Schrankunterkante bis zum hinteren Plattenanschluss ergibt (586 − 488) / 319 × 8 ≈ 2,46 Lagen. Der helle Durchblick im Foto ist kleiner als dieser ganze Zwischenraum. Im Modell ist eine Noppe über zwei Lagen durchgehend frei. Fliesen lassen die Sohle glatt.

| Bauteil | Raster | Modell 1 ∶ 50 | Entsprechung im Haus |
|---|---|---|---|
| Länge und Tiefe der Arbeitsplatte | 6 × 2 Noppen | 48 × 16 mm | 2,40 × 0,80 m |
| Höhe der Arbeitsplatte | 5 Lagen | 16 mm | 0,80 m |
| Oberschrank, Breite und Höhe | 4 Noppen × 8 Lagen | 32 × 25,6 mm | 1,60 × 1,28 m |
| Öffnung, Breite und Höhe | 1 Noppe × 2 Lagen | 8 × 6,4 mm | 0,40 × 0,32 m |
| Gesamthöhe | 15 Lagen | 48 mm | 2,40 m |

Das sind aus dem Raster zurückgerechnete Maße. Länge, Tiefe, Schubkastenteilung, Farben und Geschirr sind Modellannahmen. Ein bemaßter Werkplan der Schreinerei liegt uns nicht vor. In der freien Perspektive auf [A–07](cytron-a07.svg) folgt die Front den Proportionen des Fotos. Die beiden Ansichten darunter werden aus den Bauteilen gezeichnet und zeigen die tatsächlichen Fugen im Modell.

## Acht Bauschritte

[Bei Schritt 1 beginnen](https://open-brick-atlas.github.io/neutra-houses/?lang=de&ansicht=schrank&step=1). Die Zahlen sind kumuliert. Ein Kontakt bezeichnet eine besetzte Noppenposition zwischen zwei Teilen des Einbaus. Der Anschluss an den Fußboden wird getrennt gezählt.

| Schritt | Neu in diesem Schritt | Teile | Kontakte |
|---|---|---:|---:|
| 1 | Schwarze Sockelplatte 2×6 | 1 | 0 |
| 2 | Drei Fronten zum Tisch, drei Schubladenreihen zur Küche | 10 | 24 |
| 3 | Dunkle Arbeitsplatte mit glatten Sichtflächen | 14 | 36 |
| 4 | Laibungen links und rechts der Durchreiche | 18 | 48 |
| 5 | Durchgehende Platte 2×4 über der Öffnung | 19 | 54 |
| 6 | Untere Fronten, fest eingebauter Schieber, erstes und zweites Fach | 28 | 66 |
| 7 | Obere Fronten und drittes Fach mit zwei Stapeln | 37 | 78 |
| 8 | Abdeckfliese 2×4 | 38 | 86 |

Die beige Front steht für Holz (LDraw 19). Weiß (15) markiert Schieber und Geschirr, Schwarz (0) die dunklen Flächen. Acht runde 1×1-Platten deuten die Teller an. Die Türen, Schubladen und der Schieber sind fest. Die [14 Positionen](cytron-schrank.csv) sind in der [Hausliste](cytron-haus.csv) bereits enthalten.

## Anschluss und Prüfung

- Im Haus belegt die Gruppe `cabinet` die Rasterfelder x = 35…36, y = 20…25 und z = 4…18. Vom lokalen [Einzelmodell](cytron-schrank.ldr) zum [Gesamtmodell](cytron.ldr) beträgt die Verschiebung in LDraw-Koordinaten (+700, −32, +400). Die Öffnung liegt bei y = 24, z = 9…10.
- Die Sockelplatte greift mit zwölf Noppen auf vier Bodenplatten. Über der glatten Abdeckung bleiben die beiden Trägerlagen frei. Das abnehmbare Dach bleibt unverändert.
- Die [Tests](test_schrank.py) prüfen jede Stufe auf Kollisionen und Verbund. Im fertigen Einbau verteilen sich 86 interne Kontakte auf 50 Teilepaare. Zwölf Teile greifen unten nur auf eine Noppe, erhalten aber zusätzlichen Halt von oben. Vor dem Schließen des Aufbaus einzelne Rundteile und Seitensteine gegen Verdrehen sichern.
- Gegenüber [PR #7](https://github.com/open-brick-atlas/neutra-houses/pull/7) kommt das Haus mit geänderter Boden- und Kücheneinteilung auf 1.440 feste Teile. Mit den 251 Dachteilen sind es 1.691, netto 26 mehr. Die Zahl der deckungsgleichen Fugenabschnitte im Gesamtmodell sinkt von 1.074 auf 1.073. Davon entfallen 17 auf den Einbau samt Anschlüssen und 51 auf das Regal samt Anschlüssen.

Die Rasterprüfung erfasst weder Klemmkraft noch Durchbiegung. Beim Probebau sind die Deckplatte, der freie Durchlass und der Halt der Geschirrfächer zu prüfen. Auch die Lieferbarkeit aller Teil-Farb-Kombinationen bleibt offen.
