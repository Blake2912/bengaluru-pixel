
from shapely.affinity import affine_transform, translate
from shapely.geometry import Polygon, MultiPolygon

from bengaluru_pixel.renderer.models import Building, ExtrudedBuilding


PIXELS_PER_METRE = 1.5

SHADOW_OFFSET_X = 3
SHADOW_OFFSET_Y = 3


def get_polygon_parts(geometry):
    if isinstance(geometry, Polygon):
        return [geometry]

    if isinstance(geometry, MultiPolygon):
        return list(geometry.geoms)

    return []


def to_pixel_geometry(geometry, raster_transform):
    """
    Convert projected map coordinates to raster pixel coordinates.

    raster_transform is the same Affine transform used to create
    the base map.
    """
    inverse = ~raster_transform

    coefficients = [
        inverse.a,
        inverse.b,
        inverse.d,
        inverse.e,
        inverse.c,
        inverse.f,
    ]

    return affine_transform(geometry, coefficients)


def extrude_building(
    building: Building,
    raster_transform,
) -> list[ExtrudedBuilding]:

    results = []

    # Convert geographic geometry to pixel coordinates first.
    pixel_geometry = to_pixel_geometry(
        building.geometry,
        raster_transform,
    )

    height_offset = building.height_m * PIXELS_PER_METRE

    for polygon in get_polygon_parts(pixel_geometry):

        # Roof moves upward on the screen.
        roof = translate(
            polygon,
            yoff=-height_offset,
        )

        # Shadow stays close to the building footprint.
        shadow = translate(
            polygon,
            xoff=SHADOW_OFFSET_X,
            yoff=SHADOW_OFFSET_Y,
        )

        walls = []

        original_coords = list(polygon.exterior.coords)
        roof_coords = list(roof.exterior.coords)

        for i in range(len(original_coords) - 1):
            wall = Polygon([
                original_coords[i],
                original_coords[i + 1],
                roof_coords[i + 1],
                roof_coords[i],
            ])

            if not wall.is_empty and wall.area > 0:
                walls.append(wall)

        results.append(
            ExtrudedBuilding(
                roof=roof,
                walls=walls,
                shadow=shadow,
                category=building.category,
                height_m=building.height_m,
            )
        )

    return results
