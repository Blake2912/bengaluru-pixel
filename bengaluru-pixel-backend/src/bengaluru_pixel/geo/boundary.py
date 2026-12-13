import geopandas as gpd


def create_greater_bengaluru_boundary(
    input_path: str,
    output_path: str
) -> gpd.GeoDataFrame:

    gdf = gpd.read_file(input_path)
    if gdf.empty:
        raise ValueError("No geographical features found in the file")

    if gdf.crs is None:
        raise ValueError("Input boundary has no CRS Information")

    gdf = gdf.to_crs("EPSG:4326")

    gdf = gdf[
        gdf.geometry.geom_type.isin(["Polygon", "MultiPolygon"])
    ].copy()

    if gdf.empty:
        raise ValueError("No Polygon geometries found")

    gdf.geometry = gdf.geometry.make_valid()

    boundary = gdf.dissolve()
    # Export as GeoJSON
    boundary.to_file(
        output_path,
        driver="GeoJSON"
    )

    print("Greater Bengaluru boundary created")
    print("CRS:", boundary.crs)
    print("Bounds:", boundary.total_bounds)

    return boundary
