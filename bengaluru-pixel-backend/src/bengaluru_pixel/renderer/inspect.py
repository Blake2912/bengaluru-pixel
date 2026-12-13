
from pathlib import Path

import geopandas as gpd


DATA_DIR = Path("data/processed/indiranagar")

LAYERS = [
    "buildings",
    "roads",
    "parks",
    "natural",
    "landuse",
]


def inspect_layer(name: str) -> None:
    path = DATA_DIR / f"{name}.geojson"

    print(f"\n{'=' * 60}")
    print(f"LAYER: {name.upper()}")
    print(f"{'=' * 60}")

    if not path.exists():
        print(f"Missing file: {path}")
        return

    gdf = gpd.read_file(path)

    print(f"Features: {len(gdf)}")
    print(f"CRS: {gdf.crs}")
    print(f"Geometry types: {gdf.geom_type.value_counts().to_dict()}")
    print(f"Bounds: {gdf.total_bounds}")

    print("\nColumns:")
    print(list(gdf.columns))

    print("\nNull geometries:")
    print(gdf.geometry.isna().sum())

    print("\nInvalid geometries:")
    print((~gdf.geometry.is_valid).sum())

    for column in [
        "building",
        "highway",
        "landuse",
        "natural",
        "water",
        "leisure",
    ]:
        if column in gdf.columns:
            print(f"\n{column} values:")
            print(gdf[column].value_counts().head(15).to_dict())


def main():
    for layer in LAYERS:
        inspect_layer(layer)


if __name__ == "__main__":
    main()
