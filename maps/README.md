# Ukraine administrative boundaries

Source: https://github.com/darmat1/ukraine-geo-data/blob/main/geodata/Ukraine.geojson
Original Git blob SHA: 1273ebd8f371fcad8cfc032c7b4518a41231afcd.
Original GeoJSON copied without modification. Contains 25 MultiPolygon features: 24 oblasts and the Autonomous Republic of Crimea; Kyiv and Sevastopol are not separate features.
Data source: © OpenStreetMap contributors, https://www.openstreetmap.org/copyright
Database license: Open Data Commons Open Database License (ODbL) 1.0, https://opendatacommons.org/licenses/odbl/1-0/
Upstream licensing statement: https://github.com/darmat1/ukraine-geo-data#license--ліцензія

The map is used only as an administrative background. Region assignment is artificial and independent of event truth, predictions, actual geography, people, infrastructure, and current conditions. No real threat estimates or live operational data are present. Boundaries are not a current official cadastral or operational map.

## Lviv oblast

Source: https://github.com/darmat1/ukraine-geo-data/tree/main/geodata ; original district file `lvivska_oblast.geojson` (blob 041dfbd25e46ec74dadb0ed0aadd6eeaa88f0db4), plus seven `lvivska_oblast.*_rayon.geojson` files. District file copied unchanged; community file derived by keeping admin_level=7 polygon/multipolygon features, excluding duplicate point objects, retaining name/KATOTTG/district, simplifying rings (0.003 degrees) and rounding coordinates. All 73 unique community KATOTTG codes retained. Derived map under ODbL 1.0; not cadastral quality. Standalone `lviv_demo.html` embeds the simplified dataset for offline use, with independent randomly generated abstract event examples; not real threat estimates.
