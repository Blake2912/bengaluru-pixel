# Bengaluru Pixel

**Exploring Bengaluru, one pixel at a time.**

Bengaluru Pixel is an open-source project that transforms real-world geographic data of Bengaluru into a stylized, top-down pixel-art map.

Inspired by [Pixel Chennai](https://pixelchennai.com/), the project aims to represent Bengaluru's neighbourhoods through a detailed visual map featuring roads, buildings, parks, trees, water bodies, and other geographic features.

Instead of manually drawing maps or relying on AI-generated imagery, Bengaluru Pixel uses OpenStreetMap data and a custom rendering engine to programmatically generate its maps.

---

## Project Goals

- Create a pixel-art-inspired representation of Greater Bengaluru.
- Use real-world geographic data instead of manually created illustrations.
- Render buildings with a 2.5D appearance using height-based extrusion.
- Visualize roads, parks, water bodies, land use, and natural features.
- Support individual neighbourhood maps with a consistent visual style.
- Provide an interactive, zoomable map exploration experience.
- Build a reproducible and extensible geographic rendering pipeline.

## Current Progress

The project currently has a working geographic data processing and rendering pipeline.

| Neighbourhood | Data extraction | Rendering |
|---|---|---|
| Indiranagar | Complete | Complete |
| Koramangala | Complete | Complete |
| Jayanagar | Complete | Complete |

The backend and frontend integration is also operational.

---

## Architecture

Bengaluru Pixel consists of three major components:

1. **Geospatial processing** – Extracts and prepares geographic data from OpenStreetMap.
2. **Rendering engine** – Converts geographic features into a stylized raster map.
3. **Map viewer** – Displays generated maps through an interactive, zoomable interface.

```text
       OpenStreetMap Data
                |
                v
       Geospatial Processing
                |
                v
        Custom Renderer
                |
                v
        Raster Map (PNG)
                |
                v
       Deep Zoom Tile Pyramid
                |
                v
             FastAPI
                |
                v
          React + Vite
                |
                v
          OpenSeadragon
```

## Technology Stack

### Backend

| Technology | Purpose |
|---|---|
| Python | Core processing language |
| uv | Dependency and environment management |
| FastAPI | Backend API |
| GeoPandas | Geospatial data processing |
| Pyrosm | OpenStreetMap feature extraction |
| Osmium Tool | PBF extraction |
| Shapely | Geometry operations |
| PyProj | Coordinate transformations |
| Rasterio | Raster operations |
| NumPy | Numerical and raster calculations |
| Pillow | Image generation and manipulation |

### Frontend

| Technology | Purpose |
|---|---|
| React | UI framework |
| Vite | Development and build tooling |
| OpenSeadragon | Deep Zoom image viewer |

---

## Repository Structure

The project is maintained as separate backend and frontend repositories.

### Backend

```text
bengaluru-pixel-backend/
├── data/
│   ├── raw/
│   ├── areas/
│   ├── processed/
│   ├── projected/
│   └── rendered/
├── scripts/
├── src/
│   └── bengaluru_pixel/
│       ├── api/
│       ├── geo/
│       ├── renderer/
│       └── pipeline.py
├── tests/
├── pyproject.toml
├── uv.lock
└── README.md
```

### Frontend

```text
bengaluru-pixel-ui/
├── public/
├── src/
│   ├── components/
│   ├── App.jsx
│   └── main.jsx
├── package.json
└── vite.config.js
```

---

## Documentation

Detailed setup and implementation guides are maintained separately to keep this README focused.

- **[Development Setup](bengaluru-pixel-backend/DEVELOPMENT.md)** – Prerequisites, installing dependencies, virtual environment creation, and running the application.
- **[Geospatial Pipeline](bengaluru-pixel-backend/README.md)** – Area creation, boundary validation, OpenStreetMap extraction, coordinate projection, rendering, and tile generation.

*Update these links if your documentation files use different names or locations.*

---

## Data Sources and Attribution

Geographic data is sourced from [OpenStreetMap](https://www.openstreetmap.org/).

OpenStreetMap data is available under the Open Database License (ODbL).

**Attribution:** © OpenStreetMap contributors

https://www.openstreetmap.org/copyright

Regional extracts are provided by [Geofabrik](https://download.geofabrik.de/).

---