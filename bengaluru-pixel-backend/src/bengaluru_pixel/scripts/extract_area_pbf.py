
import argparse
import re
import shutil
import subprocess
from pathlib import Path


def extract_area_pbf(area: str, overwrite: bool = False) -> None:
    area = area.strip().lower()

    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", area):
        raise ValueError("Invalid area name.")

    input_path = Path("data/raw/india.osm.pbf")
    boundary_path = Path("data/areas") / area / "boundary.geojson"
    output_path = (
        Path("data/raw/areas") / area / f"{area}.osm.pbf"
    )

    if shutil.which("osmium") is None:
        raise RuntimeError("Osmium Tool is not installed.")

    if not input_path.is_file():
        raise FileNotFoundError(input_path)

    if not boundary_path.is_file():
        raise FileNotFoundError(boundary_path)

    if output_path.exists() and not overwrite:
        raise FileExistsError(
            f"{output_path} already exists. "
            "Use --overwrite to replace it."
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)

    command = [
        "osmium",
        "extract",
        "-p", str(boundary_path),
        "-s", "smart",
        str(input_path),
        "-o", str(output_path),
    ]

    if overwrite:
        command.append("--overwrite")

    print(f"Extracting OSM data for {area}...")
    print(f"Boundary: {boundary_path}")
    print(f"Input: {input_path}")
    print(f"Output: {output_path}")

    subprocess.run(command, check=True)

    print("\nExtraction completed!")
    print(f"Output size: {output_path.stat().st_size / (1024**2):.2f} MB")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Extract a neighbourhood from the India OSM PBF"
    )
    parser.add_argument("--area", required=True)
    parser.add_argument("--overwrite", action="store_true")

    args = parser.parse_args()

    extract_area_pbf(args.area, args.overwrite)
