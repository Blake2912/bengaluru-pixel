
from pathlib import Path

import geopandas as gpd
from pyrosm import OSM
import argparse


def load_boundary(path: Path) -> gpd.GeoDataFrame:
    boundary = gpd.read_file(path)

    if boundary.empty:
        raise ValueError(f"Empty boundary: {path}")

    if boundary.crs is None:
        raise ValueError("Boundary CRS is missing")

    boundary = boundary.to_crs("EPSG:4326")
    boundary.geometry = boundary.geometry.make_valid()

    return boundary.dissolve()


def process_layer(
    data: gpd.GeoDataFrame,
    boundary: gpd.GeoDataFrame,
    output_path: Path,
) -> None:

    if data is None or data.empty:
        print(f"No features found for {output_path.stem}")
        return

    if data.crs is None:
        raise ValueError(f"Missing CRS in {output_path.stem}")

    data = data.to_crs(boundary.crs)

    data = data[
        data.geometry.notna()
        & ~data.geometry.is_empty
    ].copy()

    if data.empty:
        print(f"No valid geometries: {output_path.stem}")
        return

    clipped = gpd.clip(data, boundary)

    if clipped.empty:
        print(f"No intersecting features: {output_path.stem}")
        return

    clipped.geometry = clipped.geometry.make_valid()

    clipped = clipped[
        clipped.geometry.notna()
        & ~clipped.geometry.is_empty
    ]

    clipped.to_file(
        output_path,
        driver="GeoJSON"
    )

    print(
        f"{output_path.stem}: "
        f"{len(clipped)} features exported"
    )


def extract_area(
    pbf_path: str,
    boundary_path: str,
    output_dir: str,
) -> None:

    pbf = Path(pbf_path)
    boundary_file = Path(boundary_path)
    output = Path(output_dir)

    if not pbf.exists():
        raise FileNotFoundError(pbf)

    if not boundary_file.exists():
        raise FileNotFoundError(boundary_file)

    output.mkdir(parents=True, exist_ok=True)

    print("Loading area boundary...")
    boundary = load_boundary(boundary_file)

    print("Initializing OSM reader...")
    osm = OSM(str(pbf))

    # Extract roads
    print("Extracting roads...")
    roads = osm.get_network(network_type="all")

    # Extract building footprints
    print("Extracting buildings...")
    buildings = osm.get_buildings(keep_nodes=False)

    print("Extracting parks...")
    parks = osm.get_data_by_custom_criteria(
        custom_filter={
            "leisure": ["park", "garden", "playground"]
        },
        osm_keys_to_keep="leisure",
    )

    print("Extracting natural features...")
    natural = osm.get_natural()

    print("Extracting landuse...")
    landuse = osm.get_landuse()

    # Export individual layers
    print("Processing roads...")
    process_layer(
        roads,
        boundary,
        output / "roads.geojson",
    )

    print("Processing buildings...")
    process_layer(
        buildings,
        boundary,
        output / "buildings.geojson",
    )


    print("Processing parks...")
    process_layer(
        parks,
        boundary,
        output / "parks.geojson",
    )


    print("Processing natural...")
    process_layer(
        natural,
        boundary,
        output / "natural.geojson",
    )


    print("Processing landuse...")
    process_layer(
        landuse,
        boundary,
        output / "landuse.geojson",
    )

    print("Extraction completed!")


def main():
    parser = argparse.ArgumentParser(
        description="Extract OSM data for a Bengaluru area"
    )

    parser.add_argument(
        "--area",
        required=True,
        help="Area name (e.g. indiranagar, koramangala)",
    )

    parser.add_argument(
        "--pbf",
        help="Optional path to the area's OSM PBF file",
    )

    args = parser.parse_args()

    area = args.area.lower()

    pbf_path = args.pbf or f"data/raw/areas/{area}/{area}.osm.pbf"
    boundary_path = f"data/areas/{area}/boundary.geojson"
    output_dir = f"data/processed/{area}"

    extract_area(
        pbf_path=pbf_path,
        boundary_path=boundary_path,
        output_dir=output_dir,
    )


if __name__ == "__main__":
    main()
