
from pathlib import Path

import geopandas as gpd
import math
from bengaluru_pixel.renderer.models import Building


DEFAULT_BUILDING_HEIGHT = 6.0
METRES_PER_LEVEL = 3.0


PUBLIC_BUILDING_TYPES = {
    "school",
    "hospital",
    "temple",
    "train_station",
    "university",
    "kindergarten",
    "civic",
    "public",
}

COMMERCIAL_BUILDING_TYPES = {
    "commercial",
    "retail",
    "office",
    "industrial",
    "warehouse",
}

RESIDENTIAL_BUILDING_TYPES = {
    "residential",
    "house",
    "apartments",
    "detached",
    "terrace",
    "semidetached_house",
    "dormitory",
}

PUBLIC_AMENITIES = {
    "school",
    "university",
    "college",
    "kindergarten",
    "hospital",
    "place_of_worship",
    "clinic",
}


def parse_height(value):
    """Parse OSM height values into metres."""

    if value is None:
        return None

    try:
        if isinstance(value, float) and math.isnan(value):
            return None

        text = str(value).strip().lower()

        if not text or text in {"nan", "none", "null"}:
            return None

        if text.endswith("ft"):
            height = float(text[:-2].strip()) * 0.3048
        elif text.endswith("m"):
            height = float(text[:-1].strip())
        else:
            height = float(text)

        if not math.isfinite(height) or height <= 0 or height > 300:
            return None

        return height

    except (ValueError, TypeError):
        return None


def parse_levels(value):
    if value is None:
        return None

    try:
        if isinstance(value, float) and math.isnan(value):
            return None

        levels = float(str(value).strip())

        if not math.isfinite(levels) or levels <= 0 or levels > 100:
            return None

        return round(levels)

    except (ValueError, TypeError):
        return None


def classify_building(row):
    """Classify buildings using OSM attributes."""

    building = str(row.get("building") or "").lower()
    amenity = str(row.get("amenity") or "").lower()
    office = str(row.get("office") or "").lower()

    if building in PUBLIC_BUILDING_TYPES or amenity in PUBLIC_AMENITIES:
        return "public"

    if (
        building in COMMERCIAL_BUILDING_TYPES
        or office not in {"", "nan", "none"}
    ):
        return "commercial"

    if building in RESIDENTIAL_BUILDING_TYPES:
        return "residential"

    return "default"


def normalize_building(row) -> Building:
    """Convert a GeoDataFrame row into a Building model."""

    height = parse_height(row.get("height"))
    levels = parse_levels(row.get("building:levels"))

    if height is not None:
        height_m = height
        height_source = "osm_height"

    elif levels is not None:
        height_m = levels * METRES_PER_LEVEL
        height_source = "osm_levels"

    else:
        height_m = DEFAULT_BUILDING_HEIGHT
        height_source = "default"

    return Building(
        geometry=row.geometry,
        height_m=height_m,
        levels=levels,
        category=classify_building(row),
        height_source=height_source,
    )


def load_buildings(data_dir: Path) -> list[Building]:
    """Load and normalize all building footprints."""

    path = data_dir / "buildings.gpkg"

    if not path.exists():
        raise FileNotFoundError(path)

    gdf = gpd.read_file(path)

    gdf = gdf[
        gdf.geometry.notna()
        & ~gdf.geometry.is_empty
        & gdf.geometry.geom_type.isin(["Polygon", "MultiPolygon"])
    ]

    buildings = [
        normalize_building(row)
        for _, row in gdf.iterrows()
    ]

    return buildings


if __name__ == "__main__":
    buildings = load_buildings(
        Path("data/projected/indiranagar")
    )

    print(f"Loaded buildings: {len(buildings)}")

    for building in buildings[:10]:
        print(
            f"Height: {building.height_m:.1f}m | "
            f"Levels: {building.levels} | "
            f"Category: {building.category} | "
            f"Source: {building.height_source}"
        )

