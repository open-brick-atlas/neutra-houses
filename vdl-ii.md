# VDL II

**Richard und Dion Neutra · Los Angeles, Kalifornien · Wiederaufbau 1966**

Das Haus kombiniert Wohnen und Arbeiten. Für die Rekonstruktion sind das ursprüngliche Haupthaus von 1932, das Gartenhaus von 1939 und der Wiederaufbau des Haupthauses bis 1966 zu unterscheiden.

- Das Hausmuseum zeigt [Grundrisse und Ansichten](https://neutra-vdl.org/explore/media/drawings-of-vdl-i-and-ii) sowie [perspektivische Schnitte](https://neutra-vdl.org/explore/media/perspective-sections-of-vdl-i-and-ii). Die Schnitte wurden von Cal Poly Pomona nachträglich erstellt.
- Die [Denkmaldokumentation des National Park Service](https://npgallery.nps.gov/NRHP/GetAsset/dd656e37-b3c6-4365-b547-3b972f61e2f0/#page=15) beschreibt das Achsraster in Abschnitt 7. Bei der westlichen Verglasung des Dachaufbaus gilt dieses Raster ausdrücklich nur eingeschränkt. Die dortigen Scheiben sind separat auszumessen.
- Belegt sind 3 Fuß 3 Zoll Achsabstand und 60 × 70 Fuß Grundstücksmaß. Letzteres begrenzt das gesamte Gelände einschließlich Außenraum.

## Was kostet eine zusätzliche Noppe pro Achse an Platz?

Ein Achsabstand von 39 Zoll entspricht 990,6 mm. Der Maßstabsnenner ist 990,6 geteilt durch die gewünschte Modelllänge in Millimetern.

| Noppen je Achsabstand | Maßstab | Grundstück gerundet | Grundfläche des Modells |
|---:|---:|---:|---:|
| 3 | 1 ∶ 41,275 | 55 × 65 Noppen | 44,0 × 52,0 cm |
| 4 | 1 ∶ 30,95625 | 74 × 86 Noppen | 59,2 × 68,8 cm |

Die vielen Nachkommastellen folgen aus der rechnerischen Rasterwahl. Sie sagen nichts über die Genauigkeit einer Vermessung aus. Ein Schnitt mit zuverlässigen Geschosshöhen bleibt erforderlich, um zwischen beiden Entwürfen zu wählen.

```sh
python3 raster.py x 41.275 39 720 840
python3 raster.py x 30.95625 39 720 840
```
