
import argparse
import re
from pathlib import Path


def create_area(area: str) -> None:
    area = area.strip().lower()

    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", area):
        raise ValueError(
            "Area name must contain only lowercase letters, "
            "numbers, and hyphens."
        )

    directories = [
        Path("data/areas") / area,
        Path("data/raw/areas") / area,
        Path("data/processed") / area,
        Path("data/projected") / area,
        Path("data/rendered") / area,
    ]

    print(f"Setting up area: {area}")

    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
        print(f"Created/verified: {directory}")

    boundary_path = Path("data/areas") / area / "boundary.geojson"
    pbf_path = Path("data/raw/areas") / area / f"{area}.osm.pbf"

    print("\nArea setup completed!")
    print("\nNext steps:")
    print(f"1. Save the boundary GeoJSON to: {boundary_path}")
    print(f"2. Place the extracted OSM PBF at: {pbf_path}")
    print(f"3. Validate the boundary:")
    print(
        f"   uv run python scripts/validate_boundary.py "
        f"--area {area}"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Create the directory structure for a new area"
    )
    parser.add_argument(
        "--area",
        required=True,
        help="Neighbourhood slug, e.g. jayanagar",
    )

    args = parser.parse_args()
    create_area(args.area)
