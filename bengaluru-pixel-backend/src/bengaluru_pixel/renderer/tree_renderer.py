
import math
from pathlib import Path

import geopandas as gpd
from PIL import Image, ImageDraw
from shapely.ops import unary_union

from bengaluru_pixel.renderer import palette


DATA_DIR = Path("data/projected/indiranagar")

# Base canopy radii in pixels at 1 m/px.
TREE_RADII = {
    "tree": 3.8,
    "sapling": 1.8,
    "tree_row": 2.8,
    "tree_stump": 1.0,
}

# Park trees receive a fuller canopy.
PARK_TREE_SCALE = 1.25
ROAD_TREE_SCALE = 0.90

TREE_OUTLINE = "#527B50"
TREE_CANOPY = "#63885A"
TREE_HIGHLIGHT = "#9DBB80"
TREE_SHADOW = (50, 65, 43, 55)

STUMP_FILL = "#876B50"
STUMP_OUTLINE = "#66513D"


def hex_to_rgb(value):
    value = value.lstrip("#")
    return tuple(
        int(value[i:i + 2], 16)
        for i in (0, 2, 4)
    )


def get_park_union():
    """Return the union of all park polygons."""

    parks = gpd.read_file(DATA_DIR / "parks.gpkg")

    parks = parks[
        parks.geometry.notna()
        & ~parks.geometry.is_empty
        & parks.geometry.geom_type.isin(
            ["Polygon", "MultiPolygon"]
        )
    ]

    if parks.empty:
        return None

    return unary_union(parks.geometry)


def get_tree_variation(x, y):
    """Return stable size variation based on projected coordinates."""

    return 0.85 + (
        abs(math.sin(x * 0.17 + y * 0.13)) * 0.30
    )


def draw_tree_canopy(
    draw,
    x,
    y,
    radius,
    canopy_colour,
    outline_colour,
):
    """
    Draw a softly layered canopy.

    The overlapping circles create a fuller illustrated
    appearance without changing the source tree location.
    """

    r = max(1, round(radius))

    outline = hex_to_rgb(outline_colour)
    canopy = hex_to_rgb(canopy_colour)
    highlight = hex_to_rgb(TREE_HIGHLIGHT)

    # Main canopy.
    draw.ellipse(
        (x-r, y-r, x+r, y+r),
        fill=(*canopy, 255),
        outline=(*outline, 180),
        width=1,
    )

    # Smaller foliage lobes.
    lobe_radius = max(1, round(r * 0.48))
    offset = max(1, round(r * 0.48))

    draw.ellipse(
        (
            x - offset - lobe_radius,
            y - lobe_radius,
            x - offset + lobe_radius,
            y + lobe_radius,
        ),
        fill=(*canopy, 255),
    )

    draw.ellipse(
        (
            x + offset - lobe_radius,
            y - lobe_radius,
            x + offset + lobe_radius,
            y + lobe_radius,
        ),
        fill=(*canopy, 255),
    )

    # Soft highlight near the upper-left side.
    highlight_radius = max(1, round(r * 0.32))

    draw.ellipse(
        (
            x - highlight_radius - 1,
            y - highlight_radius - 1,
            x + highlight_radius - 1,
            y + highlight_radius - 1,
        ),
        fill=(*highlight, 150),
    )


def rasterize_trees(width, height, transform):
    """
    Render mapped trees into a transparent RGBA layer.

    Trees inside park polygons receive larger canopies.
    Trees outside parks use the roadside canopy scale.
    """

    natural = gpd.read_file(DATA_DIR / "natural.gpkg")

    points = natural[
        natural.geometry.notna()
        & ~natural.geometry.is_empty
        & (natural.geometry.geom_type == "Point")
        & natural["natural"].isin(TREE_RADII)
    ].copy()

    park_union = get_park_union()

    inverse_transform = ~transform

    shadow_layer = Image.new(
        "RGBA",
        (width, height),
        (0, 0, 0, 0),
    )

    canopy_layer = Image.new(
        "RGBA",
        (width, height),
        (0, 0, 0, 0),
    )

    shadow_draw = ImageDraw.Draw(shadow_layer)
    canopy_draw = ImageDraw.Draw(canopy_layer)

    rendered_trees = 0
    park_trees = 0
    roadside_trees = 0
    rendered_stumps = 0

    # First draw shadows, then draw all canopies above them.
    tree_records = []

    for _, feature in points.iterrows():

        geometry = feature.geometry
        natural_type = feature["natural"]

        pixel_x, pixel_y = inverse_transform * (
            geometry.x,
            geometry.y,
        )

        x = round(pixel_x)
        y = round(pixel_y)

        if natural_type == "tree_stump":
            tree_records.append(
                (x, y, natural_type, 1.0, False)
            )
            continue

        if park_union is not None:
            is_park_tree = park_union.covers(geometry)
        else:
            is_park_tree = False

        variation = get_tree_variation(
            geometry.x,
            geometry.y,
        )

        scale = (
            PARK_TREE_SCALE
            if is_park_tree
            else ROAD_TREE_SCALE
        )

        radius = (
            TREE_RADII[natural_type]
            * variation
            * scale
        )

        # Ignore trees entirely outside the image.
        if (
            x + radius < 0
            or y + radius < 0
            or x - radius >= width
            or y - radius >= height
        ):
            continue

        tree_records.append(
            (x, y, natural_type, radius, is_park_tree)
        )

    # Draw shadows.
    for x, y, natural_type, radius, is_park_tree in tree_records:

        if natural_type == "tree_stump":
            continue

        r = max(1, round(radius))

        shadow_draw.ellipse(
            (
                x - r + 1,
                y - r + 2,
                x + r + 1,
                y + r + 2,
            ),
            fill=TREE_SHADOW,
        )

    # Draw canopies and stumps.
    for x, y, natural_type, radius, is_park_tree in tree_records:

        if natural_type == "tree_stump":

            r = max(1, round(radius))

            canopy_draw.ellipse(
                (x-r, y-r, x+r, y+r),
                fill=(
                    *hex_to_rgb(STUMP_FILL),
                    255,
                ),
                outline=(
                    *hex_to_rgb(STUMP_OUTLINE),
                    255,
                ),
            )

            rendered_stumps += 1
            continue

        draw_tree_canopy(
            canopy_draw,
            x,
            y,
            radius,
            TREE_CANOPY,
            TREE_OUTLINE,
        )

        rendered_trees += 1

        if is_park_tree:
            park_trees += 1
        else:
            roadside_trees += 1

    result = Image.alpha_composite(
        shadow_layer,
        canopy_layer,
    )

    print(f"Rendered trees: {rendered_trees}")
    print(f"Trees inside parks: {park_trees}")
    print(f"Trees outside parks: {roadside_trees}")
    print(f"Tree stumps: {rendered_stumps}")

    return result
