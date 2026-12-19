
import argparse
from pathlib import Path

import geopandas as gpd


def validate_boundary(area: str) -> None:
    boundary_path = Path("data/areas") / area / "boundary.geojson"

    if not boundary_path.is_file():
        raise FileNotFoundError(
            f"Boundary file not found: {boundary_path}"
        )

    gdf = gpd.read_file(boundary_path)

    if gdf.empty:
        raise ValueError(f"No features found in {boundary_path}")

    if gdf.crs is None:
        raise ValueError("Boundary CRS is missing")

    gdf = gdf.to_crs("EPSG:4326")

    polygon_types = ["Polygon", "MultiPolygon"]

    if not gdf.geometry.geom_type.isin(polygon_types).all():
        raise ValueError("Boundary must contain only Polygon or MultiPolygon geometries")

    if gdf.geometry.isna().any() or gdf.geometry.is_empty.any():
        raise ValueError("Boundary contains null or empty geometries")

    valid = gdf.geometry.is_valid

    if not valid.all():
        raise ValueError(
            f"Invalid geometries at indices: {list(gdf.index[~valid])}"
        )

    print(f"Area: {area}")
    print(f"File: {boundary_path}")
    print(f"Features: {len(gdf)}")
    print(f"CRS: {gdf.crs}")
    print(f"Geometry types: {gdf.geom_type.value_counts().to_dict()}")

    bounds = gdf.total_bounds
    print(f"Bounds: {bounds}")

    projected = gdf.to_crs("EPSG:32643")
    area_km2 = projected.geometry.area.sum() / 1_000_000

    print(f"Area: {area_km2:.2f} km²")
    print("\nBoundary validation passed!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Validate a neighbourhood boundary"
    )
    parser.add_argument("--area", required=True)

    args = parser.parse_args()
    validate_boundary(args.area.lower())
