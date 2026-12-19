
import argparse
import re
import shutil
import subprocess
from pathlib import Path

from bengaluru_pixel.geo.extract import extract_area
from bengaluru_pixel.geo.projection import project_area
from bengaluru_pixel.renderer.rasterizer import main as render_area
from bengaluru_pixel.scripts.validate_boundary import validate_boundary


ROOT = Path.cwd()
INDIA_PBF = ROOT / "data/raw/india.osm.pbf"


def run_pipeline(area: str, refresh_pbf: bool = False) -> None:
    area = area.strip().lower()

    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", area):
        raise ValueError(f"Invalid area name: {area}")

    boundary_path = ROOT / "data/areas" / area / "boundary.geojson"
    pbf_path = ROOT / "data/raw/areas" / area / f"{area}.osm.pbf"
    processed_dir = ROOT / "data/processed" / area

    print("\n" + "=" * 55)
    print(f" BENGALURU PIXEL PIPELINE: {area.upper()}")
    print("=" * 55)

    # -------------------------------------------------
    # 1. Validate inputs
    # -------------------------------------------------

    print("\n[1/4] Validating inputs...")

    if not INDIA_PBF.is_file():
        raise FileNotFoundError(
            f"India OSM PBF not found: {INDIA_PBF}"
        )

    if not boundary_path.is_file():
        raise FileNotFoundError(
            f"Area boundary not found: {boundary_path}"
        )

    validate_boundary(area)

    # -------------------------------------------------
    # 2. Extract area PBF using Osmium
    # -------------------------------------------------

    print("\n[2/4] Preparing area OSM data...")

    if refresh_pbf or not pbf_path.exists():
        if shutil.which("osmium") is None:
            raise RuntimeError("Osmium Tool is not installed.")

        pbf_path.parent.mkdir(parents=True, exist_ok=True)

        command = [
            "osmium",
            "extract",
            "-p", str(boundary_path),
            "-s", "smart",
            str(INDIA_PBF),
            "-o", str(pbf_path),
        ]

        if refresh_pbf:
            command.append("--overwrite")

        print("Running Osmium extraction...")
        subprocess.run(command, check=True)

        print(f"Created: {pbf_path}")
    else:
        print(f"Using existing PBF: {pbf_path}")

    # -------------------------------------------------
    # 3. Extract and project geographic layers
    # -------------------------------------------------

    print("\n[3/4] Extracting geographic layers...")

    extract_area(
        pbf_path=str(pbf_path),
        boundary_path=str(boundary_path),
        output_dir=str(processed_dir),
    )

    print("\nProjecting geographic layers...")

    project_area(area)

    # -------------------------------------------------
    # 4. Render map and Deep Zoom pyramid
    # -------------------------------------------------

    print("\n[4/4] Rendering map...")

    render_area(area)

    print("\n" + "=" * 55)
    print(f" PIPELINE COMPLETED: {area.upper()}")
    print("=" * 55)

    print(f"\nMap: data/rendered/{area}/base_map.png")
    print(f"Tiles: data/rendered/{area}/tiles/")


def main():
    parser = argparse.ArgumentParser(
        description="Run the complete Bengaluru Pixel pipeline"
    )

    parser.add_argument(
        "--area",
        required=True,
        help="Neighbourhood slug, e.g. jayanagar",
    )

    parser.add_argument(
        "--refresh-pbf",
        action="store_true",
        help="Re-extract the area's PBF, replacing the existing one",
    )

    args = parser.parse_args()

    run_pipeline(
        area=args.area,
        refresh_pbf=args.refresh_pbf,
    )


if __name__ == "__main__":
    main()
