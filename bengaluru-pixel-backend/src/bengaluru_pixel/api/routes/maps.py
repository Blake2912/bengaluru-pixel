from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

router = APIRouter()

PROJECT_ROOT = Path(__file__).resolve().parents[4]

TILES_DIR = (
    PROJECT_ROOT
    / "data"
    / "rendered"
    / "indiranagar"
    / "tiles"
)

@router.get("/")
async def health():
    return {"status": "hello from maps"}


@router.get("/{area}/dzi")
def get_map_dzi(area: str):

    if area != "indiranagar":
        raise HTTPException(status_code=404, detail="Map not found")

    dzi_path = TILES_DIR / "base_map.dzi"

    if not dzi_path.exists():
        raise HTTPException(status_code=404, detail="DZI not found")

    return FileResponse(
        dzi_path,
        media_type="application/xml",
    )


@router.get("/{area}/dzi_files/{level}/{filename}")
def get_map_tile(area: str, level: int, filename: str):

    if area != "indiranagar":
        raise HTTPException(status_code=404, detail="Map not found")

    if level < 0 or "/" in filename or "\\" in filename:
        raise HTTPException(status_code=404, detail="Invalid tile")

    tile_path = TILES_DIR / "base_map_files" / str(level) / filename

    if not tile_path.is_file() or tile_path.suffix.lower() != ".png":
        raise HTTPException(status_code=404, detail="Tile not found")

    return FileResponse(
        tile_path,
        media_type="image/png",
    )