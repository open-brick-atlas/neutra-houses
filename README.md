# Richard Neutra · Wohnhäuser in Kalifornien

[Cytron House in 3D öffnen](https://open-brick-atlas.github.io/neutra-houses/) · [Grundlagen](cytron.md) · [LDraw](cytron.ldr) · [Teileliste](cytron.csv) · [Maßstabsrechner](https://open-brick-atlas.github.io/neutra-houses/massstab.html) · [CI](https://github.com/open-brick-atlas/neutra-houses/actions)

**Studie 01 · Cytron House, 1961.** Ein S-förmiges Wohnhaus, an dem sich die Fensterachsen, der Dachrand und der Übergang vom Wohnraum zur Terrasse im Maßstab 1 ∶ 50 untersuchen lassen. Die Ansicht zeigt die 1.646 Teile des [Modells](cytron.json). Ziehen dreht, Mausrad oder zwei Finger zoomen, Umschalt + Ziehen oder zwei Finger verschieben. Ein Klick zeigt Element und LDraw-Farbnummer. Für die Orientierung von Blatt 47 „Grundriss“ wählen. „Sockel“ zeigt die Plattenlage am Schieberegler.

Die Breite und Länge des Baukörpers einschließlich Carport entsprechen gerastert 34,4 × 40,8 cm, die angesetzte Höhe bis zur Dachhaut 6,4 cm. Überstände, Schornstein und Gelände kommen hinzu. Der Sockel misst 44,8 × 57,6 cm. Der Maßstabsrechner verändert nur seinen separaten Maßrahmen.

## Planregister

| Haus | Urheber der untersuchten Bauphase | Stand | Was bereits überprüfbar ist |
|---|---|---|---|
| [Connell](connell.md) · Pebble Beach | Richard J. Neutra | Fertigstellung 1958 | Zwei Geschosse, Dachplan, Tragwerk und vier Ansichten in fünf Planabbildungen. |
| [Cytron](cytron.md) · Los Angeles | Richard J. Neutra | Fertigstellung 1961 | Erste 3D-Studie mit gerastertem Grundriss, Einrichtung und Garten. |
| [VDL II](vdl-ii.md) · Los Angeles | Richard und Dion Neutra | Wiederaufbau 1966 | Grundrisse, Ansichten, perspektivische Schnitte und das Entwurfsraster. |

Die [Richard and Dion Neutra Papers der UCLA](https://www.library.ucla.edu/collections/explore/neutra-richard-and-dion-papers/) und das [Archivverzeichnis des Neutra Institute](https://neutra.org/resources/) helfen bei der Suche nach weiteren Blättern.

## Vom Blatt zum Modell

1. **Bauzustand wählen.** Beispielsweise die Fertigstellung 1961. Genehmigungszeichnung, tatsächliche Ausführung und spätere Umbauten getrennt behandeln.
2. **Maßketten abgleichen.** Blatt, Fundstelle, Einheit und Bezugspunkt notieren. Für jedes Maß kenntlich machen, ob es angeschrieben, aus einer Zeichnung abgenommen oder geschätzt ist. Bei Abweichungen beide Lesarten aufbewahren.
3. **Alle Achsen gleich skalieren.** Das Abstandsmaß der Noppen beträgt 8 mm. Eine Plattenlage entspricht 3,2 mm, ein Standardstein drei Lagen. Die Noppenhöhe kommt beim Stapeln nicht hinzu. Die Modellbasis liegt außerhalb der Gebäudehöhe.
4. **Eine charakteristische Ecke bauen.** Fensterachsen und Dachkante sind bessere erste Prüfstellen als eine gefüllte Grundplatte. Vorderansicht und Schnitt mit der Vorlage vergleichen. Erst danach die gesamte Skelettkonstruktion festlegen.
5. **Baubarkeit prüfen.** Die Prüfungen in [audit.py](audit.py) arbeiten auf dem Raster der Modellteile. Sie folgen den Grundfragen des [Skyline Toolsets](https://github.com/open-brick-atlas/skyline-toolset) zu Bestellumfang, Verbund und Fugen. Die Auswertung läuft hier eigenständig mit LDraw-IDs.

## Reproduzieren und prüfen

Python ab 3.10, für den Browsertest Chrome oder Chromium. Der Viewer läuft mit WebGL oder, wenn der Browser kein WebGL 2 unterstützt, mit einer vereinfachten Canvas-Projektion. Er verwendet eine lokale Kopie von Three.js r170 mit [MIT-Lizenz](three-license.md). Keine externen Skripte oder Dienste zur Anzeige erforderlich.

```sh
python3 -m unittest -v
python3 -m http.server 8000 --bind 127.0.0.1
```

[Lokale Ansicht](http://127.0.0.1:8000/) öffnen. Nach einer Entwurfsänderung in [cytron.py](cytron.py) die Ausgaben mit `python3 cytron.py` neu erzeugen und erneut testen. Die Website liest die JSON-Datei unmittelbar. Die CSV zählt nach LDraw-Teil und -Farbe. Das LDraw-Modell ist eine zusammenhängende Baugruppe ohne Bauschritte.

Der vorhandene GitHub-Actions-Workflow startet bei Push, Pull Request und manuell alle `test_*.py`. Die Tests prüfen unter anderem die folgenden Punkte.

- [Maßstab](test_raster.py) und [Planbezug](test_cytron.py) einschließlich S-Form, Geschosshöhe, Fensterbändern, freier Einfahrt und drei Oberlichtern.
- [Geometrie und Verbund](test_audit.py) einschließlich Prüffällen mit Kollision, Luftspalt, glatter Fliese, unverbundener Fundamentinsel und fehlerhafter Teileliste.
- Vollständige Neuberechnung aller drei Exportdateien, Rückvergleich jeder LDraw-Platzierung und unabhängiges Nachzählen der CSV. Ein Negativtest entfernt alle 1×8-Platten aus der Liste.
- Sockel ohne deckungsgleiche Fugenabschnitte. Kein Teil oberhalb der ersten Lage ohne Kontakt von unten. Die Zahlen zu Teilen und Einzelkontakten sind Grenzen dieses Entwurfs und bei Änderungen zu begründen.
- [WebGL- und Canvas-Tests](test_viewer.py) in zwei Fenstergrößen mit tatsächlicher Pixelprobe, Dachschalter, Grundriss, Teileauswahl und Sockellagen. Die CI verlangt Chrome. Lokal ist alternativ Playwright mit `CHROME_HEADLESS_SHELL` nutzbar. Ohne Browser wird der lokale Webtest ausgewiesen und übersprungen.

Die [Auswertung](cytron.json) steht im Feld `report`. Die Prüfungen erkennen Fehler in der digitalen Konstruktion. Aussagen zu Klemmkraft, Durchbiegung, Farblieferbarkeit und Montagefolge erfordern zusätzliche Nachweise. Die Liste ist keine Bestellfreigabe. Die historischen Zeichnungen und Fotografien verbleiben bei den jeweiligen Sammlungen.
