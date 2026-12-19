from pathlib import Path
import re

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

router = APIRouter()

PROJECT_ROOT = Path(__file__).resolve().parents[4]
RENDERDED_DIR = PROJECT_ROOT / "data" / "rendered"

TILES_DIR = (
    PROJECT_ROOT
    / "data"
    / "rendered"
    / "indiranagar"
    / "tiles"
)


def _get_area_directory(area: str) -> Path:
    if not re.fullmatch(r"[a-z0-9-]+",area):
        raise HTTPException(status_code=404, detail="Map not found")

    area_dir = RENDERDED_DIR / area;

    if not area_dir.is_dir():
        raise HTTPException(status_code=404, detail="Map not found")

    return area_dir;
    
@router.get("")
async def health():
    maps = []

    if not RENDERDED_DIR.exists():
        return {"maps": maps}

    for area_dir in sorted(RENDERDED_DIR.iterdir()):
        dzi_path = area_dir / "tiles" / "base_map.dzi"

        if area_dir.is_dir() and dzi_path.is_file():
            maps.append({
                "id": area_dir.name,
                "name": area_dir.name.replace("-", " ").title()
            })
    
    return {"maps": maps}


@router.get("/{area}/dzi")
def get_map_dzi(area: str):

    area_dir = _get_area_directory(area)
    dzi_path = area_dir / "tiles" / "base_map.dzi"

    if not dzi_path.exists() or not dzi_path.is_file():
        raise HTTPException(status_code=404, detail="DZI not found")

    return FileResponse(
        dzi_path,
        media_type="application/xml",
    )


@router.get("/{area}/dzi_files/{level}/{filename}")
def get_map_tile(area: str, level: int, filename: str):

    area_dir = _get_area_directory(area)

    if level < 0 or "/" in filename or "\\" in filename:
        raise HTTPException(status_code=404, detail="Invalid tile")

    if Path(filename).suffix.lower() != ".png":
        raise HTTPException(status_code=404, detail="Invalid file format")

    tile_path = (area_dir / "tiles" / "base_map_files" / str(level) / filename)

    if not tile_path.is_file():
        raise HTTPException(status_code=404, detail="Tile not found")
    
    return FileResponse(
        tile_path,
        media_type="image/png",
    )