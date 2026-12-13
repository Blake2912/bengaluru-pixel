
from pathlib import Path
import math

from PIL import Image


INPUT_PATH = Path("data/rendered/indiranagar/base_map.png")
OUTPUT_DIR = Path("data/rendered/indiranagar/tiles")

TILE_SIZE = 256
OVERLAP = 1
IMAGE_FORMAT = "png"


def generate_pyramid():
    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            f"Input image not found: {INPUT_PATH}"
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    image = Image.open(INPUT_PATH).convert("RGB")

    width, height = image.size

    print(f"Source image: {width} x {height}")

    # Deep Zoom maximum level.
    max_level = math.ceil(math.log2(max(width, height)))

    print(f"Maximum zoom level: {max_level}")

    tile_directory = OUTPUT_DIR / "base_map_files"
    tile_directory.mkdir(parents=True, exist_ok=True)

    # Generate every level from lowest resolution to highest.
    for level in range(max_level + 1):

        scale = 2 ** (max_level - level)

        level_width = math.ceil(width / scale)
        level_height = math.ceil(height / scale)

        resized = image.resize(
            (level_width, level_height),
            Image.Resampling.LANCZOS,
        )

        level_directory = tile_directory / str(level)
        level_directory.mkdir(parents=True, exist_ok=True)

        columns = math.ceil(level_width / TILE_SIZE)
        rows = math.ceil(level_height / TILE_SIZE)

        print(
            f"Level {level}: "
            f"{level_width} x {level_height}, "
            f"{columns * rows} tiles"
        )

        for row in range(rows):
            for column in range(columns):

                left = column * TILE_SIZE
                top = row * TILE_SIZE

                right = min(
                    left + TILE_SIZE,
                    level_width,
                )

                bottom = min(
                    top + TILE_SIZE,
                    level_height,
                )

                # Add overlap to avoid visible seams.
                crop_left = max(0, left - OVERLAP)
                crop_top = max(0, top - OVERLAP)

                crop_right = min(
                    level_width,
                    right + OVERLAP,
                )

                crop_bottom = min(
                    level_height,
                    bottom + OVERLAP,
                )

                tile = resized.crop(
                    (
                        crop_left,
                        crop_top,
                        crop_right,
                        crop_bottom,
                    )
                )

                tile.save(
                    level_directory / f"{column}_{row}.png",
                    format="PNG",
                )

    # Generate the DZI descriptor.
    dzi_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<Image TileSize="{TILE_SIZE}"
       Overlap="{OVERLAP}"
       Format="{IMAGE_FORMAT}"
       xmlns="http://schemas.microsoft.com/deepzoom/2008">
    <Size Width="{width}" Height="{height}"/>
</Image>
"""

    dzi_path = OUTPUT_DIR / "base_map.dzi"
    dzi_path.write_text(dzi_content, encoding="utf-8")

    print("\nDeep Zoom generation completed.")
    print(f"DZI file: {dzi_path}")
    print(f"Tiles: {tile_directory}")


if __name__ == "__main__":
    generate_pyramid()
