# Bengaluru Pixel – Pipeline Setup & Onboarding

A guide to setting up and running the Bengaluru Pixel geographic data processing pipeline.

The pipeline converts OpenStreetMap (OSM) geographic data into stylized 2.5D neighbourhood maps and generates Deep Zoom tiles for visualization using OpenSeadragon.

For setting up the Development Environment Refer - <a href="/bengaluru-pixel-backend/Development Environment Setup.md">Development Environment Setup.md</a>

---

## 1. Pipeline Overview

The Bengaluru Pixel pipeline consists of the following stages:

1. **Boundary validation** – validates the neighbourhood's GeoJSON boundary.
2. **OSM extraction** – extracts the neighbourhood's geographic data from the India OSM PBF using Osmium.
3. **Geographic extraction** – extracts roads, buildings, parks, natural features and landuse using Pyrosm and GeoPandas.
4. **Projection** – converts geographic coordinates into UTM Zone 43N (EPSG:32643).
5. **Rasterization** – renders the geographic layers into a stylized 2.5D map.
6. **Deep Zoom generation** – generates image tiles for OpenSeadragon.

The complete workflow can be executed using a single command.

```bash
uv run python -m bengaluru_pixel.pipeline --area jayanagar
```

## 2. Prerequisites

### Required software

| Software | Purpose |
|---|---|
| Python | Backend runtime |
| uv | Python package and environment management |
| Osmium Tool | Extract neighbourhood data from OSM PBF |
| Git | Source code management |

The Python version should match the requirement declared in `pyproject.toml`.

### Install uv

If uv is not installed:

```bash
brew install uv
```

Alternatively, follow the installation instructions at https://docs.astral.sh/uv/

### Install <a href="https://osmcode.org/osmium-tool/">Osmium</a> Tool

Osmium Tool is required for extracting neighbourhood-level
OpenStreetMap data from the India PBF file.

Install it according to your operating system:

**macOS (Homebrew)**
```
brew install osmium-tool
```
**Ubuntu / Debian**
```
sudo apt update
sudo apt install osmium-tool
```
**Fedora**
```
sudo dnf install osmium-tool
```
**Arch Linux**
```
sudo pacman -S osmium-tool
```
**Windows**
Install Windows Subsystem for Linux (WSL) with Ubuntu,
then run:
```
sudo apt update
sudo apt install osmium-tool
```
Verify installation:
```
osmium --version
```
### Python dependencies

Navigate to the backend project directory:

```bash
cd bengaluru-pixel-backend
```

Install the project dependencies:

```bash
uv sync
```

This creates or updates the virtual environment and installs the dependencies declared in `pyproject.toml`.

Verify that the Python environment works:

```bash
uv run python --version
```

## 3. Required Geographic Data

The pipeline requires the India OSM PBF file.

Place it at:

```text
data/raw/india.osm.pbf
```

The file can be obtained from an OpenStreetMap data provider such as Geofabrik:

https://download.geofabrik.de/asia/india.html

The India PBF is the source dataset from which individual neighbourhood datasets are extracted.

**Note:** The India PBF can be large. Download it once and reuse it for all neighbourhoods.

## 4. Project Data Directory Structure

The pipeline uses the following directory structure:

```text
data/
├── raw/
│   ├── india.osm.pbf
│   └── areas/
│       ├── indiranagar/
│       │   └── indiranagar.osm.pbf
│       ├── koramangala/
│       │   └── koramangala.osm.pbf
│       └── jayanagar/
│           └── jayanagar.osm.pbf
│
├── areas/
│   └── jayanagar/
│       └── boundary.geojson
│
├── processed/
│   └── jayanagar/
│       ├── roads.geojson
│       ├── buildings.geojson
│       ├── parks.geojson
│       ├── natural.geojson
│       └── landuse.geojson
│
├── projected/
│   └── jayanagar/
│       ├── roads.gpkg
│       ├── buildings.gpkg
│       ├── parks.gpkg
│       ├── natural.gpkg
│       └── landuse.gpkg
│
└── rendered/
    └── jayanagar/
        ├── base_map.png
        └── tiles/
            ├── base_map.dzi
            └── base_map_files/
```

Each neighbourhood is processed independently using its own directory.

## 5. Adding a New Neighbourhood

Neighbourhood names should use lowercase letters and hyphens.

Examples:

- `jayanagar`
- `indiranagar`
- `koramangala`
- `whitefield`

### Step 1: Create the neighbourhood directory structure

Run:

```bash
uv run python scripts/create_area.py --area jayanagar
```

This creates the required directories under:

```text
data/areas/
data/raw/areas/
data/processed/
data/projected/
data/rendered/
```

The script is safe to rerun and does not delete existing files.

### Step 2: Prepare the boundary GeoJSON

Create or export the neighbourhood boundary as a GeoJSON polygon.

Save it at:

```text
data/areas/jayanagar/boundary.geojson
```

Boundary requirements:

- Must contain Polygon or MultiPolygon geometry.
- Must have a defined CRS.
- Should represent the intended neighbourhood extent.
- Should be valid and suitable for OSM extraction.

The boundary validator converts the input into EPSG:4326 before performing its checks.

### Step 3: Validate the boundary

Run:

```bash
uv run python scripts/validate_boundary.py --area jayanagar
```

Expected output includes:

```text
Area: jayanagar
Features: 1
CRS: EPSG:4326
Geometry types: {'Polygon': 1}
Bounds: [...]
Area: ... km²

Boundary validation passed!
```

Resolve any validation errors before proceeding.

## 6. Running the Complete Pipeline

Once the boundary and India PBF are available, run:

```bash
uv run python -m bengaluru_pixel.pipeline --area jayanagar
```

The orchestrator performs all processing stages.

### Stage 1: Boundary validation

Validates the neighbourhood boundary and checks that the India PBF exists.

### Stage 2: OSM extraction using Osmium

If the neighbourhood PBF does not already exist, Osmium extracts it from the India PBF.

Example:

```bash
osmium extract \
    -p data/areas/jayanagar/boundary.geojson \
    -s smart \
    data/raw/india.osm.pbf \
    -o data/raw/areas/jayanagar/jayanagar.osm.pbf
```

The pipeline performs this operation automatically.

If the neighbourhood PBF already exists, it is reused.

### Stage 3: Geographic feature extraction

Pyrosm extracts the following layers:

| Layer | Description |
|---|---|
| Roads | Road networks and paths |
| Buildings | Building footprints |
| Parks | Park boundaries and related features |
| Natural | Natural geographic features |
| Landuse | Residential, commercial and other landuse polygons |

GeoPandas processes the extracted layers and clips them to the neighbourhood boundary.

Output:

```text
data/processed/jayanagar/
```

### Stage 4: Projection

The extracted GeoJSON files are converted into GeoPackages.

Target CRS:

```text
EPSG:32643 – WGS 84 / UTM Zone 43N
```

Output:

```text
data/projected/jayanagar/
```

### Stage 5: Rasterization and rendering

The renderer:

- Creates the map canvas.
- Renders landuse and natural layers.
- Renders parks and roads.
- Renders trees.
- Extrudes building footprints into 2.5D structures.
- Composites the layers into the final image.

Output:

```text
data/rendered/jayanagar/base_map.png
```

### Stage 6: Deep Zoom generation

The generated PNG is converted into a Deep Zoom image pyramid.

Output:

```text
data/rendered/jayanagar/tiles/
├── base_map.dzi
└── base_map_files/
```

The `.dzi` file and tile directory are used by the OpenSeadragon frontend.

## 7. Refreshing Neighbourhood OSM Data

By default, the pipeline reuses an existing neighbourhood PBF.

To extract the latest available data from the local India PBF again, run:

```bash
uv run python -m bengaluru_pixel.pipeline \
    --area jayanagar \
    --refresh-pbf
```

The `--refresh-pbf` option replaces the existing neighbourhood PBF.

The subsequent extraction, projection and rendering stages are also executed again.

**Important:** This refreshes from the locally available India PBF. Download a newer source PBF separately if updated OSM data is required.

## 8. Running Individual Pipeline Stages

Individual modules can also be executed independently.

| Operation | Command |
|---|---|
| Validate boundary | `uv run python scripts/validate_boundary.py --area jayanagar` |
| Extract OSM PBF | `uv run python scripts/extract_area_pbf.py --area jayanagar` |
| Extract geographic layers | `uv run python -m bengaluru_pixel.geo.extract --area jayanagar` |
| Project geographic layers | `uv run python -m bengaluru_pixel.geo.projection --area jayanagar` |
| Render map | `uv run python -m bengaluru_pixel.renderer.rasterizer --area jayanagar` |

These commands are useful for debugging or rerunning a specific stage.

## 9. Troubleshooting

### Osmium command not found

Error:

```text
osmium: command not found
```

Install Osmium:

```bash
brew install osmium-tool
```

### India PBF not found

Ensure the source file exists at:

```text
data/raw/india.osm.pbf
```

### Boundary file not found

Ensure the GeoJSON is saved at:

```text
data/areas/<area>/boundary.geojson
```

Check that the area slug passed to the command matches its directory name.

### Projected data directory not found

Ensure geographic extraction completed successfully before running projection or rendering.

### Missing Python dependencies

Run:

```bash
uv sync
```

### Existing PBF is being reused

The pipeline reuses existing neighbourhood PBF files by default.

To regenerate:

```bash
uv run python -m bengaluru_pixel.pipeline --area jayanagar --refresh-pbf
```

## 10. Existing Processed Neighbourhoods

The following neighbourhoods have completed the pipeline:

| Neighbourhood | Status |
|---|---|
| Indiranagar | Completed |
| Koramangala | Completed |
| Jayanagar | Completed |

## 11. Important Notes

- The pipeline uses OpenStreetMap data.
- OSM coverage and tagging completeness vary between neighbourhoods.
- Building heights may be estimated where OSM height information is unavailable.
- Tree coverage depends on available OSM tree data.
- The projected layers use EPSG:32643.
- Keep raw source data separate from processed and rendered outputs.
- The renderer should remain independent of individual neighbourhood names.

### OpenStreetMap Attribution

Geographic data is © OpenStreetMap contributors and is available under the Open Database License (ODbL).

https://www.openstreetmap.org/copyright

---

**Bengaluru Pixel**  
*Turning Bengaluru's geography into a pixel-inspired map.*
