# Richard Neutra · Wohnhäuser in Kalifornien

[Maßstabsstudie öffnen](https://open-brick-atlas.github.io/neutra-houses/) · [HTML-Datei](index.html) · [Berechnung](raster.py) · [Prüfungen](test_raster.py)

Welche Fensterteilungen, Raumhöhen und Dachüberstände lassen sich im selben Maßstab bauen? Ausgangspunkt sind gezeichnete oder schriftlich belegte Maße. Die Unterlagen bestimmen, wie weit sich jeder Entwurf bereits rekonstruieren lässt.

**Erste Studie · Cytron House, 1961.** Bei 1 ∶ 50 passen die drei Rahmenmaße aus dem Bauantrag auf 51 × 43 Noppen bei 20 Platten Höhe. Das ergibt 40,8 × 34,4 × 6,4 cm. Der größte Rundungsfehler der drei Maße bleibt unter einem halben Millimeter. Wie nahe das Modell dem Haus kommt, entscheidet sich an den Versätzen des S-förmigen Grundrisses, den Glasflächen und der schlanken Dachkante.

## Planregister

| Haus | Urheber der untersuchten Bauphase | Stand | Was bereits überprüfbar ist |
|---|---|---|---|
| [Connell](connell.md) · Pebble Beach | Richard J. Neutra | Fertigstellung 1958 | Zwei Geschosse, Dachplan, Tragwerk und vier Ansichten in fünf Planabbildungen. |
| [Cytron](cytron.md) · Los Angeles | Richard J. Neutra | Fertigstellung 1961 | Gesamtplan, zwei Detailausschnitte und drei Maße aus dem Bauantrag. |
| [VDL II](vdl-ii.md) · Los Angeles | Richard und Dion Neutra | Wiederaufbau 1966 | Grundrisse, Ansichten, perspektivische Schnitte und das Entwurfsraster. |

Die [Richard and Dion Neutra Papers der UCLA](https://www.library.ucla.edu/collections/explore/neutra-richard-and-dion-papers/) und das [Archivverzeichnis des Neutra Institute](https://neutra.org/resources/) helfen bei der Suche nach weiteren Blättern.

## Vom Blatt zum Modell

1. **Bauzustand wählen.** Beispielsweise die Fertigstellung 1961. Genehmigungszeichnung, tatsächliche Ausführung und spätere Umbauten getrennt behandeln.
2. **Maßketten abgleichen.** Blatt, Fundstelle, Einheit und Bezugspunkt notieren. Für jedes Maß kenntlich machen, ob es angeschrieben, aus einer Zeichnung abgenommen oder geschätzt ist. Bei Abweichungen beide Lesarten aufbewahren.
3. **Alle Achsen gleich skalieren.** Das Abstandsmaß der Noppen beträgt 8 mm. Eine Plattenlage entspricht 3,2 mm, ein Standardstein drei Lagen. Die Noppenhöhe kommt beim Stapeln nicht hinzu. Die Modellbasis liegt außerhalb der Gebäudehöhe.
4. **Eine charakteristische Ecke bauen.** Fensterachsen und Dachkante sind bessere erste Prüfstellen als eine gefüllte Grundplatte. Vorderansicht und Schnitt mit der Vorlage vergleichen. Erst danach die gesamte Skelettkonstruktion festlegen.
5. **Baubarkeit prüfen.** Für jedes Haus sind später ein LDraw-Modell, ein Plan und eine aus demselben Stand erzeugte Teileliste vorgesehen. Für den Verbund und den Abgleich von Bestelllisten ist das [Skyline Toolset](https://github.com/open-brick-atlas/skyline-toolset) vorgesehen. Seitlich versetzte Teile und auskragende Dächer brauchen eine zusätzliche Prüfung am realen Modell.

## Maßstabsprobe öffnen

Die Datei `index.html` läuft auch lokal im Browser. Die Zeichnung zeigt den Maßrahmen des Bauantrags. Die tatsächliche Gebäudekontur ist noch zu rekonstruieren. Für die automatisierten Prüfungen genügt Python 3.10 oder höher ohne zusätzliche Pakete.

```sh
python3 -m unittest -v
python3 raster.py x 50 804
python3 raster.py y 50 677
python3 raster.py z 50 126
```

Die drei Argumente sind die Achse, der Nenner N des Maßstabs 1 ∶ N und eine oder mehrere absolute Koordinaten in Zoll. Brüche wie `13/2` sind zulässig. Der angegebene Fehler ist das gerundete Modellmaß abzüglich des idealen Modellmaßes. Die Rundung erfolgt je Achse ab einem gemeinsamen Nullpunkt. Dadurch addieren sich die Fehler benachbarter Einzelstrecken nicht über die Länge einer Fassade.

**Stand der Arbeit.** Quellenstudie und Rasterberechnung vom 31. Dezember 2026. Für keines der Häuser liegt ein geprüfter Bauplan aus Klemmbausteinen vor. Die historischen Zeichnungen und Fotografien verbleiben bei den jeweiligen Sammlungen. Die Verweise führen direkt zu den Fundstellen.
