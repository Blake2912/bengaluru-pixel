from pathlib import Path
import geopandas as gpd

data_dir = Path("data/processed/koramangala")

for filename in ["roads", "buildings", "parks", "natural", "landuse"]:
    path = data_dir / f"{filename}.geojson"

    if path.exists():
        gdf = gpd.read_file(path)
        print(f"{filename:12} {len(gdf):>8,} features | {gdf.crs}")
    else:
        print(f"{filename:12} MISSING")