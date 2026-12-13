
from pathlib import Path

import geopandas as gpd


SOURCE_DIR = Path("data/processed/indiranagar")
OUTPUT_DIR = Path("data/projected/indiranagar")

TARGET_CRS = "EPSG:32643"

LAYERS = [
    "buildings",
    "roads",
    "parks",
    "natural",
    "landuse",
]


def project_layer(name: str) -> None:
    input_path = SOURCE_DIR / f"{name}.geojson"
    output_path = OUTPUT_DIR / f"{name}.gpkg"

    if not input_path.exists():
        raise FileNotFoundError(input_path)

    print(f"\nProjecting {name}...")

    gdf = gpd.read_file(input_path)

    if gdf.empty:
        raise ValueError(f"{name} contains no features")

    if gdf.crs is None:
        raise ValueError(f"{name} has no CRS")

    if gdf.crs.to_epsg() != 4326:
        raise ValueError(
            f"Expected EPSG:4326, got {gdf.crs}"
        )

    original_count = len(gdf)

    # Repair only if necessary.
    invalid = ~gdf.geometry.is_valid

    if invalid.any():
        print(f"Repairing {invalid.sum()} invalid geometries")
        gdf.loc[invalid, "geometry"] = (
            gdf.loc[invalid, "geometry"].make_valid()
        )

    # Transform coordinates into metres.
    projected = gdf.to_crs(TARGET_CRS)

    # Remove null and empty geometries.
    projected = projected[
        projected.geometry.notna()
        & ~projected.geometry.is_empty
    ].copy()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Allow the script to be rerun.
    if output_path.exists():
        output_path.unlink()

    projected.to_file(
        output_path,
        driver="GPKG",
        layer=name,
    )

    print(f"Source features: {original_count}")
    print(f"Output features: {len(projected)}")
    print(f"CRS: {projected.crs}")
    print(f"Geometry types: {projected.geom_type.value_counts().to_dict()}")
    print(f"Projected bounds: {projected.total_bounds}")
    print(f"Saved: {output_path}")


def project_area() -> None:
    for layer in LAYERS:
        project_layer(layer)

    print("\nAll layers projected successfully!")


if __name__ == "__main__":
    project_area()
