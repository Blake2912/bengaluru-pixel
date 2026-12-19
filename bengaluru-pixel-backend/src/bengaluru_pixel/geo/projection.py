
from pathlib import Path

import geopandas as gpd

TARGET_CRS = "EPSG:32643"

LAYERS = [
    "buildings",
    "roads",
    "parks",
    "natural",
    "landuse",
]


def project_layer(name: str, source_dir: Path, output_dir: Path) -> None:
    input_path = source_dir / f"{name}.geojson"
    output_path = output_dir / f"{name}.gpkg"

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

    output_dir.mkdir(parents=True, exist_ok=True)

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


def project_area(area: str) -> None:
    source_dir = Path("data/processed") / area
    output_dir = Path("data/projected") / area

    if not source_dir.is_dir():
        raise FileNotFoundError(source_dir)

    output_dir.mkdir(parents=True, exist_ok=True)

    for layer in LAYERS:
        project_layer(layer, source_dir, output_dir)

    print(f"\nAll layers projected successfully for {area}!")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Project geographic layers"
    )
    parser.add_argument("--area", required=True)

    args = parser.parse_args()
    project_area(args.area.lower())
