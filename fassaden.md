# Cytron House · Wie hoch liegen die Fenster?

[Interaktiver Vergleich](https://open-brick-atlas.github.io/neutra-houses/#fassaden) · [Ostseite](https://open-brick-atlas.github.io/neutra-houses/?ansicht=ost) · [Westseite](https://open-brick-atlas.github.io/neutra-houses/?ansicht=west) · [Planmappe](Cytron-House-Plaene-A3.pdf) · [Messpunkte](fotopunkte.json)

**Die Brüstung des Wohnraums im Osten liegt höher als die Küchenbrüstung im Westen.** Im Modell waren beide zunächst sechs Plattenlagen hoch. An der Eingangsseite setzen wir jetzt acht Lagen an und führen das Fensterband bis an die Tür. Im Westen bleiben sechs Lagen. Die hier genannten Metermaße entstehen durch Rückrechnung aus dem Modell im Maßstab 1 ∶ 50.

![Eigenes Schema der drei unterschiedlich unterteilten Achsfelder aus der Ostansicht](ost-foto.svg)

| [Erster Entwurf](https://github.com/open-brick-atlas/neutra-houses/tree/24e2c06a653cc4975858f4970311b8ff32c6c3ac) | Aktuelles Modell |
|---|---|
| ![Ostwand mit sechs Lagen Brüstung und Holzstreifen an der Tür](ost-alt.svg) | ![Durchgehendes Ostfenster über acht Lagen Brüstung](ost-neu.svg) |

Die drei Skizzen vergleichen denselben Ausschnitt. Die gestrichelte Linie und die rote Fläche zeigen die Schätzung aus Bild 11 und ihre Empfindlichkeit gegenüber der Wahl der Bildpunkte. Die Tür dient der Orientierung. Ihre Breite und die Gesamtbreite stammen in allen Skizzen aus dem Modell.

## Quellen und Bildbezug

Die [städtische Beschreibung](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=3) ordnet die Eingangsseite dem Osten zu. Westen ist die Gartenseite mit Schiebetüren. Die Einbauten sind im [Familienbericht](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=35) beschrieben. Die Lage der Räume folgt dem [Gesamtplan](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=47).

Grundlage der Bildauswertung ist die [Galerie des Neutra Institute](https://neutra.org/project/mr-and-mrs-leo-cytron-house/), die das Shulman Photo Archive des Getty Research Institute nennt. Getty verzeichnet Julius Shulmans Auftrag 3679 für 1964 mit [Schwarzweißabzügen](https://www.getty.edu/research/collections/component/10TYB6) und [Dias](https://www.getty.edu/research/collections/component/10TYCT). Unser Zieljahr ist 1961. Den Bauzustand des Fertigstellungstags können spätere Bilder nur annähern. Die Bildnummern hier beziehen sich auf die **Dateinamen beim Neutra Institute**. Eine Zuordnung einzelner Dateien zu Getty-Negativen steht aus. Die Aufnahmen bleiben bei der Quelle.

## Höhen aus drei Ansichten

Wir messen von oben nach unten. Für die drei Bildzeilen Fensterkopf, Brüstungskante und unterer Bezugspunkt ergibt sich der Anteil

$$
r=\frac{y_{\rm unten}-y_{\rm Brüstung}}{y_{\rm unten}-y_{\rm oben}}.
$$

Die Pixelkoordinaten beginnen links oben bei null und beziehen sich auf die gesamte angezeigte Bildfläche einschließlich Rand. Andere Bildgrößen vor dem Ablesen auf das angegebene Format beziehen. Die Zeilen sind manuell gesetzte Näherungswerte. Ein Pixel entspricht hier keiner festen Länge am Bau.

| Bild und Ansicht | Bezugsformat | Zeilen oben / Kante / unten | Anteil | Ableseprobe |
|---|---:|---:|---:|---:|
| [11 · Eingang](https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-11.jpg) | 604 × 768 | 461 / 496 / 536 | 53,3 % | ±2 px ergibt 48,0–58,7 % |
| [03 · Regal im Wohnraum](https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-3.jpg) | 768 × 622 | 177 / 276 / 410 | 57,5 % | ±4 px ergibt 54,1–60,9 % |
| [10 · Westseite](https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-10.jpg) | 768 × 614 | 352 / 393 / 421 | 40,6 % | ±2 px ergibt 34,8–46,4 % |

- **Osten.** Den oberen Rahmen über der Tür und die Schwelle lesen wir bei x ≈ 390 ab. Die Oberkante der Holzbrüstung liegt knapp links davon bei x ≈ 350. Aus 40 von 75 Pixeln ergeben sich acht von 15 Lagen. Die Wandhöhe bis zum Träger ist mit 2,40 m angesetzt. Daraus folgen 1,28 m am Gebäude bzw. 25,6 mm im Modell. Die Änderung beträgt 6,4 mm am Modell.
- **Innenraum.** Im mittleren Bereich bei x ≈ 320 liegen die obere Rahmenschiene, die Regaloberkante und der Regalsockel. Regal und Scheibe liegen in verschiedenen Tiefen. Das Regal ist eine eigene Höhenreferenz, deshalb mitteln wir die beiden Ostwerte nicht. Die Innenansicht stützt die höher gelegene Öffnung, lässt aber auch eine um eine Lage andere Lösung plausibel erscheinen.
- **Westen.** Nur die zurückgesetzte Ebene des Wohn- und Küchenbereichs auswerten. Bei x ≈ 200 ist die Kante der Brüstung unter der Traufe zu erkennen. Als unteren Bezug verwenden wir den Terrassenanschluss nebenan, etwa bei x ≈ 280. Die Traufe verdeckt den genauen Fensterkopf. Der vorspringende Schlafzimmerflügel rechts ist für die Kalibrierung ungeeignet. 6 von 15 Lagen entsprechen 0,96 m bzw. 19,2 mm im Modell.

Für die Ableseprobe verschiebt [fassaden.py](fassaden.py) jede der drei Zeilen unabhängig nach oben und unten und bildet die Extremwerte aller acht Eckkombinationen. Die angesetzten Verschiebungen sind Szenarien zur Wahl der Rahmenkante. Perspektive, Verdeckung, verschiedene Bezugsebenen und ein unbekannter Kamerastand bleiben zusätzliche Fehlerquellen. Die Spannen sind daher keine statistischen Konfidenzintervalle. Die Wahl von acht Lagen bleibt eine Modellentscheidung.

## Teilungen und Balkenköpfe

**Eingang.** Auf [Bild 06](https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-6.jpg) liegen drei Achsfelder zwischen den Bildspalten 219, 324, 438 und 553, bezogen auf 618 × 768 Pixel. Die Zwischenprofile bei 253, 361 und 474 liegen jeweils etwa 31–32 % von links im Feld. Die Fotostudie setzt die drei Hauptfelder gleich breit und trägt darin die einzelnen relativen Teilungen ein. Das ist eine grafische Vereinfachung. [Bild 08](https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-8.jpg) liefert einen zweiten schrägen Blick auf diese Teilung. Die letzten Scheiben reichen auf Bild 06 und 11 bis an die Eingangszarge. Der zuvor angenommene raumhohe Holzstreifen entfällt. Bei beibehaltenem Türort im Raster wächst die Bandbreite von zwölf auf 14 Noppen.

**Garten.** Auf Bild 10 liegen die fünf hellen Balkenköpfe in derselben Tiefenebene. Auf der Bildzeile 356, im Ausschnitt x = 108 bis 387, ergeben sich bei einer mittleren RGB-Helligkeit über 120 von 255 die Bereiche 116–127, 181–191, 247–255, 312–319 und 378–383. Die Endpunkte sind eingeschlossen. Bildkompression und Skalierung können diese Kanten leicht verschieben.

| Von Nord nach Süd | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|
| Mitte der hellen Fläche in Pixeln | 121,5 | 186 | 251 | 315,5 | 380,5 |
| Bildposition relativ zur äußeren Spanne | 0 | 0,249 | 0,500 | 0,749 | 1 |
| Modellachse in Noppen | 38,5 | 33,5 | 28,5 | 23,5 | 18,5 |
| Relative Modellposition | 0 | 0,250 | 0,500 | 0,750 | 1 |

Die äußeren beiden Punkte setzen Nullpunkt und Spannweite. Nur die drei inneren Positionen sind eine Gegenprobe. Die regelmäßige Teilung passt, die absoluten 2 m Achsabstand ergeben sich aus fünf Noppen des Modells. Die hellen Endflächen können gegenüber den tatsächlichen Trägerachsen leicht verschoben erscheinen.

## Ausführung und Nachprüfung

An der Ostwand y = 30 belegen die Paneele den Bereich 12 ≤ x < 26. Auf acht Lagen Brüstung folgen sechs Lagen Glas und eine weiße Rahmenlage. Sieben transparente [Paneele 87552](https://www.bricklink.com/v2/catalog/catalogitem.page?ccName=6000740&id=92475&idColor=12) füllen die Öffnung. Die Außenfläche liegt laut [LDraw](https://library.ldraw.org/library/official/parts/87552.dat) bei lokal +Z. Die sieben gleich breiten Modellfelder lassen die historische asymmetrische Teilung offen. Der Modellvorschlag verwendet sechs Teile mehr als bisher. Dach, Auflager und Grundfläche bleiben unverändert.

Der [Grundriss](cytron-a01.svg) schneidet bei 1,12 m durch das Holz und markiert die höhere Öffnung gestrichelt. Die [Ansichten](cytron-a03.svg) und der [Schnitt A](cytron-a04.svg) zeigen die Brüstungshöhen. Die Fassadenansichten im 3D-Modell verwenden parallele Projektion ohne Bepflanzung.

```sh
python3 cytron.py
python3 fassaden.py
python3 plaene.py --pdf
python3 -m unittest -v
```

[Installationshinweise](README.md#reproduzieren-und-prüfen) · [Testfälle](test_fassaden.py) · [Ausgangsdaten](fotopunkte.json). Die Tests prüfen die Rechnungen ab den gesetzten Bildpunkten. Die Wahl der Kanten am Archivfoto erfordert weiterhin eine visuelle Gegenprüfung.
