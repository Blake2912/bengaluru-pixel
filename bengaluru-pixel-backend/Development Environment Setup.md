## Development Environment Setup

Follow these steps to set up the Bengaluru Pixel development environment.

### 1. Prerequisites

Make sure you have the following installed:

- Git
- Python 3.14+
- uv (Python package and project manager)
- Osmium Tool

### 2. Install uv

**macOS**
```bash
brew install uv
```

**Windows**
```powershell
winget install --id=astral-sh.uv -e
```

**Linux**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Verify installation:

```bash
uv --version
```

Installation guide: https://docs.astral.sh/uv/getting-started/installation/

### 3. Install Osmium Tool

Osmium Tool is required to extract neighbourhood-level OpenStreetMap data from the India PBF file.

**macOS (Homebrew)**
```bash
brew install osmium-tool
```

**Ubuntu / Debian**
```bash
sudo apt update
sudo apt install osmium-tool
```

**Fedora**
```bash
sudo dnf install osmium-tool
```

**Arch Linux**
```bash
sudo pacman -S osmium-tool
```

**Windows**

Install Windows Subsystem for Linux (WSL) with Ubuntu:

```powershell
wsl --install -d Ubuntu
```

Open the Ubuntu terminal and run:

```bash
sudo apt update
sudo apt install osmium-tool
```

Alternatively, Windows users with Conda can install it using:

```bash
conda install -c conda-forge osmium-tool
```

Verify installation:

```bash
osmium --version
```

### 4. Clone the repository

```bash
git clone <repository-url>
cd bengaluru-pixel-backend
```

### 5. Create the virtual environment and install dependencies

The project uses `uv` to manage Python dependencies and the virtual environment.

Run:

```bash
uv sync --locked
```

This command automatically:

- Creates a `.venv` virtual environment if one doesn't exist.
- Installs the Python version required by the project, if needed and available through uv.
- Installs all project dependencies specified in `pyproject.toml`.
- Installs development dependencies.
- Uses `uv.lock` to maintain consistent dependency versions.

**Note:** If the project does not have a `uv.lock` file yet, generate and commit one before asking contributors to use `uv sync --locked`.

### 6. Activate the virtual environment (optional)

You do not need to activate the environment when using `uv run`.

If you prefer activating it manually:

**macOS / Linux**
```bash
source .venv/bin/activate
```

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

To deactivate:

```bash
deactivate
```

### 7. Verify Python dependencies

Run:

```bash
uv run python -c "import geopandas, pyrosm, rasterio, shapely, PIL; print('Dependencies installed successfully')"
```

Verify Osmium separately:

```bash
osmium --version
```

### 8. Run the backend

```bash
uv run uvicorn bengaluru_pixel.main:app --reload --app-dir src
```

The FastAPI development server should be available at:

```text
http://127.0.0.1:8000
```

### 9. Run the map generation pipeline

For example, to generate the Jayanagar map:

```bash
uv run python -m bengaluru_pixel.pipeline --area jayanagar
```

To regenerate the neighbourhood's extracted OSM PBF:

```bash
uv run python -m bengaluru_pixel.pipeline --area jayanagar --refresh-pbf
```

---

### Troubleshooting

**Recreate the virtual environment**

If your `.venv` becomes corrupted or you want a clean environment:

```bash
rm -rf .venv
uv sync --locked
```

On Windows PowerShell:

```powershell
Remove-Item -Recurse -Force .venv
uv sync --locked
```

**Osmium command not found**

Make sure Osmium Tool is installed and available in your system PATH.

**Dependency installation issues**

Try:

```bash
uv lock
uv sync
```

If the issue persists, check that your Python version and operating system are compatible with the project's dependencies.