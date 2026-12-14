| Feature | How it's measured | Source |
|---------|-------------------|--------|
| Home costs | Median home value per tract (ACS table B25077)| Census ACS 5-year, via API |
| Rent costs | Median rent value per tract (ACS table B25064) | Census ACS 5-year via API |
| Parks | Park distance from tract centroid | Anoka County GIS open data |
| Schools | School district for each tract | Minnesota Dept. of Education |
| Dining/nightlife | bars/dining count within a 2-mile radius from tract centroid | OpenStreetMap |
| Tract boundaries (supporting) | Polygon shape of each tract, used for centroids, distances, and the map | Census TIGER/Line shapefiles |

## User inputs

| Input | Control type | Filter or weight | Fair housing OK? |
|-------|--------------|------------------|------------------|
| Rent or Buy? | Toggle | Picks which budget filter applies | Yes |
| Monthly rental budget | Number box | Filter | Yes |
| Home purchase price | Number box | Filter | Yes |
| Parks proximities | Sliding scale 0-5 (0=ignore parks completely 5=more important) | Weight | Yes |
| Dining/nightlife | Sliding scale 0-5 (Counts places within a 2-mile radius) | Weight | Yes |
| School district | Dropdown (Includes No Preference option) | Filter | Yes |

## Architecture

![Architecture diagram](architecture.png)