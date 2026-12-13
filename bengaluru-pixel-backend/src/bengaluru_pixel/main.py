from fastapi import FastAPI
from bengaluru_pixel.api.router import api_router

app = FastAPI(
    title="Bengaluru Pixel",
    description="Geospatial API for Bengaluru Pixel",
    version="0.1.0",
)

app.include_router(api_router, prefix="/api")


@app.get("/")
async def root():
    return {"message": "Bengaluru Pixel API"}
