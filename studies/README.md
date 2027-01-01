# Richard Neutra · 02 / 03

Die eigenständige index.html im Browser öffnen. Mit der Maus, per Touch oder mit den Pfeiltasten drehen. Die Draufsicht zeigt Norden oben. Der Schieber blendet Teile aus, die über die gewählte Plattenhöhe hinausragen. Die Exporte enthalten immer das vollständige Haus. Gläser erscheinen zur besseren Lesbarkeit als blaue Flächen. Noppen sind nur in LDraw sichtbar.

## 02 · Haus Kemper, Wuppertal-Ronsdorf

Die [Neutra-Gesellschaft](https://neutra-gesellschaft.de/haus-kemper/) beschreibt den Entwurfszeitraum 1961–67, den nördlichen Hof, zwei versetzte Obergeschosse, den südwestlichen Wohnbereich und die im Westen ergänzte Schwimmhalle. Die Studie zeigt das Schwimmbad vor der Umnutzung. [Baukunst NRW](https://baukunst-nrw.de/objekte/716-haus-dr-kemper) bestätigt den Südhang und 390 m² Wohnfläche.

Ohne bemaßten Plan sind alle Abmessungen Entwurfsannahmen. Ostflügel 16 × 36, Querflügel 28 × 12, Wohnbereich 36 × 16, Badehalle 20 × 22 Noppen. 3 Platten Dachversatz entsprechen 48 cm am Gebäude. Die Wohnfläche wurde nicht in Außenmaße umgerechnet. Hang, Türen, Treppen und private Raumteilung bleiben offen.

## 03 · Lovell Health House, Los Angeles

[HABS CA-1936, Bauaufnahme, Abschnitt II](https://tile.loc.gov/storage-services/master/pnp/habshaer/ca/ca0200/ca0236/data/ca0236data.pdf#page=4) und [MoMA, Grundrisse](https://assets.moma.org/documents/moma_catalogue_2705_300296448.pdf#page=45). Maßgeblich ist die Beschreibung der Bauaufnahme einschließlich späterer Veränderungen. Die Veranden sind als offene Entwurfsformen dargestellt.

| Größe | Bericht | Raster bei 1:50 |
|---|---|---|
| Kern | 78′ 9″ × 42′ | 60 × 32 Noppen |
| Achsen | 15 × 8 Felder zu 5′ 1½″ | 4 Noppen je Feld (+2,43 %) |
| Ost-West einschließlich Vorsprüngen | 130′ | 99 Noppen |
| Kamin | 5′ 4″ × 3′ 2″, Höhe 4′ 7″ | 4 × 2 Noppen, 9 Platten |

Achssumme und Außenmaß unterscheiden sich. Die Studie priorisiert das Außenmaß. Der Pool liegt teilweise unter dem Haus. Das hohe südöstliche Treppenfenster bleibt über beide Wohnebenen sichtbar. Geschosshöhen, Verandentiefe, Gelände, Fensterteilung und Innenräume sind schematisch. Der Teilkeller fehlt.

## Reproduktion

Vom Repository-Stamm aus mit Python 3 und Standardbibliothek ausführen.

    python3 studies/build.py
    python3 -m unittest -v test_studies

Eine Noppe entspricht 40 cm, eine Platte 16 cm am Bau. LDraw verwendet 20 bzw. 8 Einheiten und negative Y-Werte nach oben. STEP gruppiert nach Unterkante. Die Tests prüfen Dateigleichheit, Teilemaße, Kollisionen und ausgewählte Merkmale. Die Entwürfe enthalten frei spannende und unverbundene Teile. Vor einem realen Bau sind insbesondere Deckenverbund, Auflager, Materialfarben und Montagefolge zu überarbeiten. Keine Bestelllisten.
