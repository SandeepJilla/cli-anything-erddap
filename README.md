# ERDDAP CLI Harness

A command-line interface for ERDDAP (Easier Distributed Access to Remote Data), the NOAA scientific data server.

## Quick Start

### Installation

```bash
# Local development
pip install -e .

# Verify installation
cli-anything-erddap --help
```

### Basic Usage

**Note**: Set a working ERDDAP server first. The default server may have REST API disabled.

```bash
# Set ERDDAP server 
cli-anything-erddap session server https://erddap.gcoos.org/erddap

# List available datasets
cli-anything-erddap data list

# Search for datasets
cli-anything-erddap data search "temperature"

# Get dataset information
cli-anything-erddap data info CBI_042

# Download data with constraints (comma-separated variables)
cli-anything-erddap data download CBI_042 time,sea_surface_temperature_1 \
  --time "2026-03-06T00:00:00Z to 2026-03-13T14:30:00Z" \
  --format csv \
  --output sst_data.csv
```

## Features

- **Dataset Discovery**: Search and list available datasets
- **Data Download**: Download data with spatial and temporal constraints
- **Multiple Formats**: Support for 60+ output formats (NetCDF, CSV, JSON, GeoJSON, KML, etc.)
- **Session Management**: Persistent session state across commands
- **JSON Output**: Machine-readable output for scripting and automation
- **REPL Mode**: Interactive command shell for exploratory analysis

## Documentation

- [ERDDAP.md](ERDDAP.md) - Complete standard operating procedures and command reference

## Command Reference

### Data Operations

#### `data list`
List available datasets.

```bash
cli-anything-erddap data list --limit 10 --type grid
```

#### `data search`
Search for datasets by keyword.

```bash
cli-anything-erddap data search "temperature" --limit 5
```

#### `data info`
Display detailed information about a dataset, including all available variables.

```bash
cli-anything-erddap data info CBI_042
```

Output shows:
- Dataset type (tabledap/griddap)
- All available variables
- Variable metadata

#### `data download`
Download data from a dataset with optional constraints.

```bash
cli-anything-erddap data download CBI_042 time,sea_surface_temperature_1 \
  --time "2026-03-06T00:00:00Z to 2026-03-13T14:30:00Z" \
  --format csv \
  --output sst_data.csv
```

Note: Multiple variables should be comma-separated (e.g., `time,var1,var2`). Use `data info <dataset>` to see available variables.

### Server Operations

#### `server status`
Display server status and statistics.

```bash
cli-anything-erddap server status
```

### Session Management

#### `session show`
Display current session state.

```bash
cli-anything-erddap session show
```

#### `session clear`
Clear session state.

```bash
cli-anything-erddap session clear
```

#### `session server`
Set default ERDDAP server.

```bash
cli-anything-erddap session server https://custom.erddap.server/erddap
```

## Global Options

- `--project <dir>` - Project directory
- `--server <url>` - ERDDAP server URL
- `--json` - JSON output format
- `--debug` - Debug mode

## Configuration

Session configuration is stored in `~/.erddap_cli/session.json`.

**Set your ERDDAP server** with:
```bash
cli-anything-erddap session server https://erddap.gcoos.org/erddap
```

**Recommended public ERDDAP servers:**
- `https://erddap.gcoos.org/erddap` 
- `https://erddap.ioos.us` 

## Output Formats

Supported data formats include:

- **NetCDF**: `nc`, `netcdf`
- **Tabular**: `csv`, `tsv`, `json`
- **Geospatial**: `geojson`, `kml`
- **Scientific**: `grib`, `das`, `dds`
- **Other**: `xml`, `html`, `mat`

## Architecture

```
cli_anything/erddap/
├── __init__.py
├── erddap_cli.py          # Main Click CLI
├── core/
│   ├── project.py         # Project management
│   ├── session.py         # Session state
│   ├── export.py          # Output formatting
│   └── erddap_api.py      # REST API client
├── utils/
│   ├── validators.py      # Input validation
│   └── parsers.py         # Output parsing
└── tests/
    ├── test_core.py       # Unit tests
    └── test_full_e2e.py   # E2E tests
```

## Development

### Running Tests

```bash
# Unit tests
pytest cli_anything/erddap/tests/test_core.py -v

# All tests
pytest cli_anything/erddap/tests/ -v

# With coverage
pytest cli_anything/erddap/tests/ --cov=cli_anything.erddap -v
```

### Local Installation

```bash
pip install -e .
cli-anything-erddap --help
```

### Debug Mode

```bash
cli-anything-erddap --debug --verbose data list
```

## Common Workflows

### Discover and Download Station Data

```bash
# Configure ERDDAP server
cli-anything-erddap session server https://erddap.gcoos.org/erddap

# Search for datasets
cli-anything-erddap data search "temperature" --limit 5

# Get details on a dataset (shows all available variables)
cli-anything-erddap data info CBI_042

# Download temperature data with time constraints
cli-anything-erddap data download CBI_042 time,sea_surface_temperature_1 \
  --time "2026-03-06T00:00:00Z to 2026-03-13T14:30:00Z" \
  --format csv \
  --output sst_data.csv
```

### Download with Spatial Constraints

```bash
# Download data with time and geographic constraints
cli-anything-erddap data download CBI_042 time,sea_surface_temperature_1 \
  --time "2026-03-06T00:00:00Z to 2026-03-13T14:30:00Z" \
  --lat "25 to 30" \
  --lon "-95 to -90" \
  --format csv \
  --output sst_region.csv
```

## Error Handling

Error codes include:

- `INVALID_DATASET` - Dataset ID not found
- `INVALID_VARIABLE` - Variable not found
- `SERVER_UNAVAILABLE` - Cannot connect to server
- `INVALID_CONSTRAINT` - Malformed constraint syntax
- `INVALID_FORMAT` - Unsupported output format

## API Integration

Use the CLI programmatically:

```python
import subprocess
import json

result = subprocess.run(
    ["cli-anything-erddap", "data", "list", "--json"],
    capture_output=True,
    text=True
)

data = json.loads(result.stdout)
for dataset in data["data"]:
    print(f"{dataset['id']}: {dataset['title']}")
```

## Requirements

- Python 3.8+
- click >= 8.0
- requests >= 2.28
- pyyaml >= 6.0
- tabulate >= 0.9
- colorama >= 0.4.6

## License

Apache License 2.0

## Resources

- [ERDDAP Homepage](https://erddap.github.io/)
- [ERDDAP REST API](https://erddap.github.io/rest-api/)
- [CF Conventions](http://cfconventions.org/)
- [OPeNDAP Protocol](https://www.opendap.org/)

