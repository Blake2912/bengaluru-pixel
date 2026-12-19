
from pathlib import Path

import geopandas as gpd


LANDUSE_CATEGORIES = {
    "residential": "residential",
    "commercial": "commercial",
    "retail": "commercial",
    "industrial": "industrial",
    "grass": "green",
    "recreation_ground": "green",
    "greenfield": "undeveloped",
    "religious": "religious",
    "depot": "transport",
}


def classify_landuse(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    gdf = gdf.copy()

    gdf["category"] = (
        gdf["landuse"]
        .map(LANDUSE_CATEGORIES)
        .fillna("other")
    )

    return gdf


def classify_buildings(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    gdf = gdf.copy()

    if "building" not in gdf.columns:
        raise ValueError("Missing building attribute")

    gdf["category"] = gdf["building"].fillna("unknown")

    return gdf


def classify_natural(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    gdf = gdf.copy()

    def get_category(row):
        natural = row.get("natural")
        water = row.get("water")

        if natural == "water":
            return "water"

        if natural == "scrub":
            return "vegetation"

        if water in ("pond", "lake", "reservoir"):
            return "water"

        return "other"

    gdf["category"] = gdf.apply(get_category, axis=1)

    return gdf


def export_categories(
    gdf: gpd.GeoDataFrame,
    output_dir: Path,
    layer_name: str,
) -> None:

    output_dir.mkdir(parents=True, exist_ok=True)

    for category in gdf["category"].dropna().unique():

        subset = gdf[gdf["category"] == category]

        if subset.empty:
            continue

        output_path = output_dir / f"{category}.geojson"

        subset.to_file(output_path, driver="GeoJSON")

        print(f"Exported {len(subset)} {layer_name}: {category}")


def classify_area(data_dir: str, output_dir: str):

    data = Path(data_dir)
    output = Path(output_dir)

    print("Loading geographical layers...")

    buildings = gpd.read_file(data / "buildings.geojson")
    landuse = gpd.read_file(data / "landuse.geojson")
    natural = gpd.read_file(data / "natural.geojson")

    print("Classifying buildings...")
    buildings = classify_buildings(buildings)

    print("Classifying landuse...")
    landuse = classify_landuse(landuse)

    print("Classifying natural features...")
    natural = classify_natural(natural)

    export_categories(
        buildings,
        output / "buildings",
        "buildings",
    )

    export_categories(
        landuse,
        output / "landuse",
        "landuse",
    )

    export_categories(
        natural,
        output / "natural",
        "natural",
    )

    print("Classification completed!")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Classify geographic features for a Bengaluru area"
    )

    parser.add_argument(
        "--area",
        required=True,
        help="Area name (e.g. indiranagar, koramangala)",
    )

    args = parser.parse_args()
    area = args.area.lower()

    classify_area(
        f"data/processed/{area}",
        f"data/classified/{area}",
    )