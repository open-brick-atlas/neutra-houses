# Katalognachweise der Architekturstudien

Die [217 Nachweise](evidence.csv) und das [Manifest der sechs Rebrickable-Tabellen](rebrickable.sha256) entsprechen bytegenau dem [Stand vom 1. Januar 2027](https://github.com/open-brick-atlas/neutra-houses/tree/36be3710c33550773123dc4297dbe334459c279e/catalog). Aus dem Entwurf [#11](https://github.com/open-brick-atlas/neutra-houses/pull/11) sind nur diese zwei Dateien übernommen. Die Entscheidung über Teilevorschläge für das Cytron House bleibt davon unabhängig.

Der [Auszug für Haus Kemper und Lovell Health House](../studies/catalog.csv) umfasst 97 Kombinationen aus LDraw-Teil und Farbe. Die übrigen 120 Positionen stehen nur im vollständigen Nachweis. Das Feld `set_count` zählt Sets im damaligen Rebrickable-Abgleich. `bl_known` gibt den damals erfassten Farbnachweis bei BrickLink an. Ein positiver Nachweis sagt nichts über aktuelle Lagerbestände aus.

## Zwei getrennte Prüfungen

1. `python3 -m unittest test_catalog_evidence` prüft offline die beiden gesicherten Dateien, die eindeutigen Kennungen und die Übereinstimmung jeder Auszugszeile mit dem zugehörigen Eintrag im vollständigen Nachweis.
2. Für den Vergleich mit den [Rebrickable-Rohdaten](https://rebrickable.com/downloads/) werden alle sechs unveränderten komprimierten Originaldateien benötigt. Der [Katalogbericht](https://github.com/open-brick-atlas/neutra-houses/blob/36be3710c33550773123dc4297dbe334459c279e/catalog/README.md) nennt als Datenstand den 1. Januar 2027, 07:12–07:13 UTC. Im Verzeichnis dieser Dateien prüft `sha256sum -c /pfad/zum/repository/catalog/rebrickable.sha256` alle sechs Prüfsummen.

Am 1. Januar 2027 abends lieferte der [Downloadserver](https://cdn.rebrickable.com/media/downloads/) unter allen sechs Dateinamen abweichende SHA-256-Werte. Die später abgerufenen Dateien sind daher als Beleg für diesen Stand ungeeignet. Ein Release der Originaldateien bleibt offen. Der Offline-Test kann weder den damaligen Rebrickable-Abzug neu erzeugen noch historische BrickLink-Seiten bestätigen.
