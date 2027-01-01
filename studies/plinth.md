# Sockel und selten belegte Platten

Gegenüber [PR #17](https://github.com/open-brick-atlas/neutra-houses/pull/17) wechselt bei 118 verdeckten 8 × 8-Platten (41539) die Farbe von Sand Green (378) auf Dark Bluish Gray (72). Teilenummern, Lage, Ausrichtung und Stückzahl bleiben gleich. Die beiden Decklagen schließen die Mittellage oben und unten vollständig ein. Jede Platte mit Außenkante bleibt sandgrün.

| 41539 | Haus Kemper | Lovell Health House |
|---|---:|---:|
| Sand Green vor der Änderung | 84 | 48 |
| Davon umgefärbt | 70 | 48 |
| Sand Green am Sockelrand | 7 | 0 |
| Sand Green im Gelände | 7 | 0 |
| Dark Bluish Gray insgesamt nach der Änderung | 71 | 49 |

Der [Katalog](catalog.csv) weist die sandgrüne 41539 in einem Set nach, die dunkelgraue in 141. Für die Prüfung aus [Issue #18](https://github.com/open-brick-atlas/neutra-houses/issues/18) gilt eine Kombination aus Form und Farbe mit höchstens fünf Setnachweisen als selten belegt. So erfasst die Prüfung auch die sandgrünen 3036 (ein Set), 3032 (zwei) und 3034 (fünf). Die Setzahl sagt nichts Verbindliches über Lagerbestand, Einkaufspreis oder Lieferbarkeit aus.

Der [Regressionstest](../test_plinth.py) prüft diese Kombinationen im vollständigen Modell. Mindestens eine Teilfläche muss an den Außenraum grenzen. Dafür verfolgt der Test zusammenhängende Luftzellen im Raster von einer Noppe × einer Noppe × einer Platte. Nur flächige Übergänge zählen, geschlossene Hohlräume bleiben ausgeschlossen. Eine so erreichbare Fläche kann aus einer bestimmten Blickrichtung verdeckt sein. Bei beiden Häusern bestehen alle selten belegten Teile diese Prüfung.

## Varianten für die sichtbaren Platten

Die folgende Rechnung ersetzt jeweils nur eine Gruppe, innerhalb derselben Grundfläche und Lage. Bei 41539 liegen die neuen Platten in Reihen mit vier Noppen Breite entlang der x-Achse. Bei 3032 teilen die Ersatzteile die sechs Noppen lange Seite auf, beginnend am kleineren Achsenwert. Die Variante mit 3031 beginnt dort mit der 4 × 4-Platte. Die Prüfung umfasst das gesamte Haus mit Gelände und Dach.

| Variante | Kemper · Teile / Kontaktpaare | Lovell · Teile / Kontaktpaare |
|---|---:|---:|
| Veröffentlicht | 3.474 / 5.491 | 5.692 / 7.465 |
| Alle 14 sichtbaren 41539 jeweils durch vier 3031 | 3.516 / 5.537 | entfällt |
| Alle 14 sichtbaren 41539 jeweils durch acht 3020 | 3.572 / 5.671 | entfällt |
| Jede 3032 am Sockelrand durch eine 3031 und eine 3020 | 3.503 / 5.521 | 5.724 / 7.499 |
| Jede 3032 am Sockelrand durch drei 3020 | 3.532 / 5.576 | 5.756 / 7.558 |

Die 3031 (4 × 4) ist in Sand Green in 16 Sets belegt, die 3020 (2 × 4) in 84. Beide könnten die Beschaffung erleichtern. Bei Kemper erfordert schon der sparsamere Ersatz der 14 Platten 42 weitere Teile. Der Ersatz der 3032 am Sockelrand würde bei Kemper mindestens 29 weitere Teile und bei Lovell mindestens 32 weitere Teile erfordern. In beiden Fällen entstünden neue Fugen. Deshalb bleiben die sichtbaren Platten im Modell erhalten. Die Varianten sind getrennte Rechenproben und in keiner Stückliste enthalten.

Alle Varianten bilden rechnerisch einen Verbund. Die Teile überschneiden sich nicht und jedes Teil hat eine direkte Auflage. Eine höhere Zahl an Kontaktpaaren ergibt sich bereits durch die Unterteilung. Die mechanische Stabilität müsste ein Probebau klären.

## Kontaktprüfung

Mit `python3 -m unittest -v test_plinth` lassen sich der Randstreifen, die Farbwahl verdeckter Platten und der Noppenverbund prüfen. Die Referenzwerte stammen aus dem Modellstand `b078d0e` und bleiben bei der Umfärbung erhalten.

| Kontaktpaare | Mit Dach und Gelände | Ohne Dach | Ohne Gelände | Ohne Dach und Gelände |
|---|---:|---:|---:|---:|
| Haus Kemper | 5.491 | 5.122 | 3.472 | 3.103 |
| Lovell Health House | 7.465 | 7.118 | 5.182 | 4.835 |
