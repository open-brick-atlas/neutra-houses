# Cytron House

**Richard J. Neutra · Los Angeles, Kalifornien · 1961**

Das [Neutra Institute](https://neutra.org/project/mr-and-mrs-leo-cytron-house/) beschreibt den Weg über einen Bach und die Beziehung zu den alten Bäumen. Zum Charakter des Hauses gehören die gestaffelten Baukörper, die offenen Ecken unter dem Flachdach und die Übergänge vom Wohnraum zur Terrasse. Für das erste Modell ist die Bauphase von 1961 vorgesehen.

## Pläne finden

Das Denkmaldossier der Stadt Los Angeles vom Juli 2017 zeigt Reproduktionen mit unterschiedlichen Bildausschnitten. Die Blattzählung hier beginnt beim PDF-Deckblatt.

| PDF-Blatt | Inhalt | Nächste Messung |
|---|---|---|
| [47](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=47) | Gesamtplan mit Gelände | Nordrichtung, Versatz der Flügel und Lage des Zugangs |
| [48](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=48) | Ausschnitt mit Schlafbereich, Bädern und Studio | Gebäudekanten und Öffnungen |
| [49](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=49) | Wohn- und Essbereich, Küche und Hauswirtschaft | Gemeinsame Achsen im Wohnraum suchen |
| [50–52](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=50) | Beschriftete Wiedergaben derselben Pläne | Zuordnung der Ausschnitte prüfen |
| [54](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=54) | Bauantrag von 1960, Feld 10 | Gesamtmaße als Prüfwerte |
| [55](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=55) | Lageskizze | Lage auf dem Grundstück abgleichen |

Die [Kurzbeschreibung der Stadt](https://planning.lacity.org/StaffRpt/CHC/2017/5-18-2017/6_CytronHouse_2249%20N%20Benedict%20Canyon%20Drive.pdf#page=2) nennt einen eingeschossigen S-förmigen Grundriss und einen angebauten Carport. Der Übersichtsplan verwendet die Bezeichnung Garage. Für die offene oder geschlossene Ausführung sind datierte Fotos und ein Fassadenplan heranzuziehen.

## Maßstabsprobe 1 ∶ 50

Alle drei Maße stammen aus Feld 10 des Antrags. Sie beschreiben einen vorläufigen Maßrahmen. Die Zuordnung zu den Himmelsrichtungen, der Bezug der Dachüberstände und die Ausführung vor Ort sind separat zu prüfen.

| Angabe | Original | Soll im Modell | Nächster Rasterwert | Abweichung im Modell |
|---|---:|---:|---:|---:|
| Erstes Horizontalmaß | 67′ = 20.421,6 mm | 408,432 mm | 51 Noppen = 408 mm | −0,432 mm |
| Zweites Horizontalmaß | 56′ 5″ = 17.195,8 mm | 343,916 mm | 43 Noppen = 344 mm | +0,084 mm |
| Höhe | 10′ 6″ = 3.200,4 mm | 64,008 mm | 20 Platten = 64 mm | −0,008 mm |

```sh
python3 raster.py x 50 804 677
python3 raster.py z 50 126
```

Auf dem Raster entsprechen eine Noppe 400 mm und eine Platte 160 mm am Bauwerk. Eine volle Noppe wäre für viele Fensterprofile zu breit. Ein erster Fassadenversuch sollte daher schmale Profile, zurückgesetzte Verglasung, den Dachrand und einen verdeckten Träger zusammen prüfen. Das Höhenmaß gilt ohne Modellsockel.

## Detailprobe am Grundriss

Auf [Blatt 48](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=48) ist im Badbereich ein Teilmaß von 5 Fuß zu erkennen. Bei 1 ∶ 50 entspricht das 30,48 mm. Vier Noppen ergeben 32 mm, also +1,52 mm oder +76 mm am Gebäude. Bereits dieses Detail weicht stärker ab als alle drei Außenmaße. Vor Festlegung der Wandpositionen deshalb beide Endpunkte der Maßlinie prüfen.

## Vor dem ersten Bauplan

1. Zwei gemeinsame Bezugspunkte beider Grundrissausschnitte lokalisieren. Die abfotografierten Pläne auf perspektivische Verzerrung prüfen.
2. Die S-Kontur aus den Maßketten ableiten. Das umschließende Rechteck von 51 × 43 Noppen ist keine belegte Grundfläche.
3. Geschosshöhe, Unterkante der Auskragung und Stützenraster mit einem Schnitt oder einer bemaßten Ansicht belegen. Die Gesamthöhe des Antrags allein reicht dafür nicht.
4. Eine Gebäudeecke mit Dachüberstand als Probemodul bauen. Nach der Prüfung von Proportionen und Tragfähigkeit folgt das gesamte Haus.
