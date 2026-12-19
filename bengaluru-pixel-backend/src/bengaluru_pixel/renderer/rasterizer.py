
from pathlib import Path

import geopandas as gpd
import numpy as np

from PIL import Image, ImageDraw

from rasterio.features import rasterize
from rasterio.transform import from_origin

from bengaluru_pixel.renderer import palette
from bengaluru_pixel.renderer.building_geometry import load_buildings
from bengaluru_pixel.renderer.building_extruder import extrude_building
from bengaluru_pixel.renderer.tree_renderer import rasterize_trees
from bengaluru_pixel.renderer.pyramid import generate_pyramid


RESOLUTION = 1.0  # metres per pixel

LAYERS = [
    "landuse",
    "parks",
    "natural",
    "roads",
    "buildings",
]


# ---------------------------------------------------------
# ROAD STYLES
# ---------------------------------------------------------

ROAD_STYLES = {
    # Major roads
    "primary": (12.0, palette.ROAD_PRIMARY),
    "primary_link": (8.0, palette.ROAD_PRIMARY),

    "secondary": (9.0, palette.ROAD_SECONDARY),
    "secondary_link": (7.0, palette.ROAD_SECONDARY),

    "tertiary": (6.0, palette.ROAD_TERTIARY),
    "tertiary_link": (5.0, palette.ROAD_TERTIARY),

    # Local streets
    "residential": (4.5, palette.ROAD_RESIDENTIAL),
    "living_street": (3.5, palette.ROAD_RESIDENTIAL),

    # Minor roads
    "service": (2.5, palette.ROAD_MINOR),
    "unclassified": (2.5, palette.ROAD_MINOR),
    "pedestrian": (2.5, palette.ROAD_MINOR),

    # Paths
    "footway": (1.2, palette.ROAD_MINOR),
    "path": (1.2, palette.ROAD_MINOR),
    "steps": (1.0, palette.ROAD_MINOR),
    "corridor": (0.8, palette.ROAD_MINOR),
}


# ---------------------------------------------------------
# BUILDING CLASSIFICATION
# ---------------------------------------------------------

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


def classify_building(row):
    """Return a visual category using available OSM tags."""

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


# ---------------------------------------------------------
# COLOUR UTILITIES
# ---------------------------------------------------------

def hex_to_rgb(value):
    """Convert hexadecimal colour to RGB tuple."""

    value = value.lstrip("#")

    return tuple(
        int(value[i:i + 2], 16)
        for i in (0, 2, 4)
    )


def darker_color(hex_color, factor=0.72):
    """Return a darker version of a hexadecimal colour."""

    rgb = hex_to_rgb(hex_color)

    return tuple(
        int(channel * factor)
        for channel in rgb
    )


def polygon_coordinates(geometry):
    """Convert polygon exterior coordinates to integer pixel coordinates."""

    return [
        (round(x), round(y))
        for x, y in geometry.exterior.coords
    ]


# ---------------------------------------------------------
# CANVAS
# ---------------------------------------------------------

def get_canvas_bounds(data_dir: Path):
    """Calculate common bounds across all projected layers."""

    bounds = []

    for layer in LAYERS:
        path = data_dir / f"{layer}.gpkg"
        gdf = gpd.read_file(path)

        bounds.append(gdf.total_bounds)

    bounds = np.array(bounds)

    min_x = bounds[:, 0].min()
    min_y = bounds[:, 1].min()
    max_x = bounds[:, 2].max()
    max_y = bounds[:, 3].max()

    return min_x, min_y, max_x, max_y


def create_canvas(data_dir: Path):
    """Create a shared raster canvas and affine transform."""

    min_x, min_y, max_x, max_y = get_canvas_bounds(data_dir)

    width = int(np.ceil((max_x - min_x) / RESOLUTION))
    height = int(np.ceil((max_y - min_y) / RESOLUTION))

    transform = from_origin(
        min_x,
        max_y,
        RESOLUTION,
        RESOLUTION,
    )

    print(f"Canvas dimensions: {width} x {height}")
    print(f"Resolution: {RESOLUTION} m/px")
    print(f"Bounds: {min_x}, {min_y}, {max_x}, {max_y}")

    return width, height, transform


# ---------------------------------------------------------
# LANDUSE
# ---------------------------------------------------------

def rasterize_landuse(width, height, transform, data_dir: Path):
    """Rasterize landuse polygons into a colour image."""

    gdf = gpd.read_file(data_dir / "landuse.gpkg")

    colour_map = {
        "residential": palette.RESIDENTIAL,
        "commercial": palette.COMMERCIAL,
        "retail": palette.COMMERCIAL,
        "industrial": palette.INDUSTRIAL,
    }

    image = np.zeros((height, width, 3), dtype=np.uint8)

    default_colour = hex_to_rgb(palette.BACKGROUND)

    for landuse_type, colour in colour_map.items():

        geometries = [
            geometry
            for geometry in gdf.loc[
                gdf["landuse"] == landuse_type,
                "geometry",
            ]
            if geometry is not None and not geometry.is_empty
        ]

        if not geometries:
            continue

        mask = rasterize(
            [(geometry, 1) for geometry in geometries],
            out_shape=(height, width),
            transform=transform,
            fill=0,
            dtype=np.uint8,
            all_touched=True,
        )

        image[mask == 1] = hex_to_rgb(colour)

    # Fill remaining pixels with background colour.
    unpainted = np.all(image == 0, axis=2)
    image[unpainted] = default_colour

    return image


# ---------------------------------------------------------
# PARKS
# ---------------------------------------------------------

def rasterize_parks(width, height, transform, data_dir:Path):
    """Rasterize park and playground polygons."""

    gdf = gpd.read_file(data_dir / "parks.gpkg")

    gdf = gdf[
        gdf.geometry.notna()
        & ~gdf.geometry.is_empty
        & gdf.geometry.geom_type.isin(["Polygon", "MultiPolygon"])
    ]

    park_shapes = [
        (geometry, 1)
        for geometry in gdf.geometry
    ]

    mask = rasterize(
        park_shapes,
        out_shape=(height, width),
        transform=transform,
        fill=0,
        dtype=np.uint8,
        all_touched=True,
    )

    colour = hex_to_rgb(palette.PARK)

    image = np.zeros((height, width, 3), dtype=np.uint8)
    image[mask == 1] = colour

    return image


# ---------------------------------------------------------
# NATURAL FEATURES
# ---------------------------------------------------------

def rasterize_natural_polygons(width, height, transform, data_dir: Path):
    """Rasterize scrub and water polygon features."""

    gdf = gpd.read_file(data_dir / "natural.gpkg")

    polygons = gdf[
        gdf.geometry.notna()
        & ~gdf.geometry.is_empty
        & gdf.geometry.geom_type.isin(["Polygon", "MultiPolygon"])
    ]

    image = np.zeros((height, width, 3), dtype=np.uint8)

    styles = [
        ("scrub", palette.SCRUB),
        ("water", palette.WATER),
    ]

    for natural_type, colour in styles:

        features = polygons[polygons["natural"] == natural_type]

        if features.empty:
            continue

        mask = rasterize(
            [(geometry, 1) for geometry in features.geometry],
            out_shape=(height, width),
            transform=transform,
            fill=0,
            dtype=np.uint8,
            all_touched=True,
        )

        image[mask == 1] = hex_to_rgb(colour)

    return image


# ---------------------------------------------------------
# ROADS
# ---------------------------------------------------------

def rasterize_roads(width, height, transform, data_dir:Path):
    """
    Rasterize roads using OSM highway classifications.

    Narrow roads are drawn first and major roads last,
    so major roads remain visually prominent at intersections.
    """

    gdf = gpd.read_file(data_dir / "roads.gpkg")

    image = np.zeros((height, width, 3), dtype=np.uint8)
    road_mask = np.zeros((height, width), dtype=bool)

    ordered_styles = sorted(
        ROAD_STYLES.items(),
        key=lambda item: item[1][0],
    )

    for highway_type, (road_width, colour) in ordered_styles:

        features = gdf[gdf["highway"] == highway_type]

        if features.empty:
            continue

        buffered_shapes = []

        for geometry in features.geometry:

            if geometry is None or geometry.is_empty:
                continue

            buffered = geometry.buffer(
                road_width / 2,
                cap_style="flat",
                join_style="mitre",
            )

            buffered_shapes.append((buffered, 1))

        if not buffered_shapes:
            continue

        mask = rasterize(
            buffered_shapes,
            out_shape=(height, width),
            transform=transform,
            fill=0,
            dtype=np.uint8,
            all_touched=True,
        ).astype(bool)

        image[mask] = hex_to_rgb(colour)
        road_mask |= mask

        print(
            f"Rendered {highway_type}: "
            f"{len(buffered_shapes)} features, "
            f"{road_width} m"
        )

    return image, road_mask


# ---------------------------------------------------------
# 2.5D BUILDING RENDERER
# ---------------------------------------------------------

def rasterize_extruded_buildings(width, height, transform, data_dir:Path):
    """
    Render 2.5D buildings into a transparent RGBA image.

    Rendering order:
    1. Shadows
    2. Side walls
    3. Roofs
    4. Roof outlines

    Buildings are drawn from back to front using their
    screen-space centroid Y coordinate.
    """

    buildings = load_buildings(data_dir)

    roof_colors = {
        "default": palette.BUILDING_DEFAULT,
        "residential": palette.BUILDING_RESIDENTIAL,
        "commercial": palette.BUILDING_COMMERCIAL,
        "public": palette.BUILDING_PUBLIC,
    }

    wall_colors = {
        category: darker_color(colour, 0.72)
        for category, colour in roof_colors.items()
    }

    outline_color = hex_to_rgb(palette.BUILDING_OUTLINE)

    shadow_color = (45, 39, 32, 45)

    layer = Image.new(
        "RGBA",
        (width, height),
        (0, 0, 0, 0),
    )

    draw = ImageDraw.Draw(layer, "RGBA")

    # Generate extrusion geometry for every building.
    render_parts = []

    for building in buildings:

        parts = extrude_building(
            building,
            transform,
        )

        for part in parts:
            render_parts.append(part)

    # -----------------------------------------------------
    # 1. Draw all shadows first.
    # -----------------------------------------------------

    for part in render_parts:

        shadow_coords = polygon_coordinates(part.shadow)

        draw.polygon(
            shadow_coords,
            fill=shadow_color,
        )

    # -----------------------------------------------------
    # 2. Sort buildings from back to front.
    # -----------------------------------------------------

    render_parts.sort(
        key=lambda part: part.roof.centroid.y,
    )

    # -----------------------------------------------------
    # 3. Draw walls, roofs and outlines.
    # -----------------------------------------------------

    for part in render_parts:

        category = part.category

        roof_colour = hex_to_rgb(
            roof_colors.get(
                category,
                palette.BUILDING_DEFAULT,
            )
        )

        wall_colour = wall_colors.get(
            category,
            darker_color(palette.BUILDING_DEFAULT),
        )

        # Draw side walls with orientation-based shading.
        for wall in part.walls:

            wall_coords = polygon_coordinates(wall)

            coords = list(wall.exterior.coords)

            dx = abs(coords[1][0] - coords[0][0])
            dy = abs(coords[1][1] - coords[0][1])

            # Two tones based on the direction of the footprint edge.
            shade_factor = 0.80 if dx >= dy else 0.60

            shaded_wall = tuple(
                int(channel * shade_factor)
                for channel in wall_colour
            )

            draw.polygon(
                wall_coords,
                fill=(*shaded_wall, 255),
            )


        # Draw roof.
        roof_coords = polygon_coordinates(part.roof)

        draw.polygon(
            roof_coords,
            fill=(*roof_colour, 255),
        )

        # Draw roof outline.
        draw.line(
            roof_coords,
            fill=(*outline_color, 255),
            width=1,
            joint="curve",
        )

    print(f"Rendered extruded buildings: {len(render_parts)}")

    return layer


# ---------------------------------------------------------
# OPTIONAL FLAT BUILDING RENDERER
# ---------------------------------------------------------

def rasterize_buildings(width, height, transform, data_dir:Path):
    """
    Rasterize flat building footprints.

    Retained as a fallback for comparing the 2.5D renderer.
    """

    gdf = gpd.read_file(data_dir / "buildings.gpkg")

    gdf = gdf[
        gdf.geometry.notna()
        & ~gdf.geometry.is_empty
        & gdf.geometry.geom_type.isin(["Polygon", "MultiPolygon"])
    ].copy()

    gdf["category"] = gdf.apply(classify_building, axis=1)

    colour_map = {
        "default": palette.BUILDING_DEFAULT,
        "residential": palette.BUILDING_RESIDENTIAL,
        "commercial": palette.BUILDING_COMMERCIAL,
        "public": palette.BUILDING_PUBLIC,
    }

    image = np.zeros((height, width, 3), dtype=np.uint8)
    building_mask = np.zeros((height, width), dtype=bool)

    for category, colour in colour_map.items():

        features = gdf[gdf["category"] == category]

        if features.empty:
            continue

        shapes = [
            (geometry, 1)
            for geometry in features.geometry
        ]

        mask = rasterize(
            shapes,
            out_shape=(height, width),
            transform=transform,
            fill=0,
            dtype=np.uint8,
            all_touched=True,
        ).astype(bool)

        image[mask] = hex_to_rgb(colour)
        building_mask |= mask

    outline_shapes = [
        (geometry.boundary.buffer(0.35), 1)
        for geometry in gdf.geometry
    ]

    outline_mask = rasterize(
        outline_shapes,
        out_shape=(height, width),
        transform=transform,
        fill=0,
        dtype=np.uint8,
        all_touched=True,
    ).astype(bool)

    image[outline_mask] = hex_to_rgb(
        palette.BUILDING_OUTLINE
    )

    building_mask |= outline_mask

    return image, building_mask


# ---------------------------------------------------------
# MAIN COMPOSITOR
# ---------------------------------------------------------


def main(area: str = "indiranagar"):
    data_dir = Path("data/projected") / area
    output_dir = Path("data/rendered") / area

    if not data_dir.is_dir():
        raise FileNotFoundError(
            f"Projected data directory not found: {data_dir}"
        )

    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Rendering area: {area}")
    print(f"Input directory: {data_dir}")
    print(f"Output directory: {output_dir}")

    width, height, transform = create_canvas(data_dir)

    print("\nRendering ground layers...")

    landuse = rasterize_landuse(
        width, height, transform, data_dir
    )

    natural = rasterize_natural_polygons(
        width, height, transform, data_dir
    )

    parks = rasterize_parks(
        width, height, transform, data_dir
    )

    roads, roads_mask = rasterize_roads(
        width, height, transform, data_dir
    )

    composite = landuse.copy()

    for layer in [natural, parks]:
        mask = np.any(layer != 0, axis=2)
        composite[mask] = layer[mask]

    composite[roads_mask] = roads[roads_mask]

    print("\nRendering trees...")

    tree_layer = rasterize_trees(
        width,
        height,
        transform,
        data_dir,
    )

    base_image = Image.fromarray(composite).convert("RGBA")
    base_image = Image.alpha_composite(base_image, tree_layer)

    print("\nRendering 2.5D buildings...")

    building_layer = rasterize_extruded_buildings(
        width,
        height,
        transform,
        data_dir,
    )

    final_image = Image.alpha_composite(
        base_image,
        building_layer,
    ).convert("RGB")

    output_path = output_dir / "base_map.png"
    final_image.save(output_path)

    print("\nGenerating Deep Zoom pyramid...")
    
    generate_pyramid(area)

    building_alpha = np.array(
        building_layer.getchannel("A")
    )

    building_pixels = np.count_nonzero(building_alpha)

    print(f"\nSaved: {output_path}")
    print(f"Building layer pixels: {building_pixels:,}")
    print(
        f"Building layer coverage: "
        f"{building_pixels / (width * height) * 100:.2f}%"
    )




if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Render a Bengaluru Pixel map")
    parser.add_argument(
        "--area",
        default="indiranagar",
        help="Area to render (e.g. indiranagar, koramangala)",
    )

    args = parser.parse_args()
    main(args.area)
