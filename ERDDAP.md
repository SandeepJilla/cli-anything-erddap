# ERDDAP CLI Harness - Standard Operating Procedures

## Overview

This document defines the CLI architecture, command structure, and operational procedures for the ERDDAP CLI harness. It serves as the single source of truth for developers and users of the `cli-anything-erddap` command-line interface.

## Software Background

**ERDDAP** (Easier Distributed Access to Remote Data) is a free, open-source scientific data server developed by NOAA. It provides uniform access to diverse gridded and tabular scientific data sources (satellite data, model output, station observations, etc.) through standardized protocols and multiple output formats.

### Key Concepts

**Datasets:** Collections of scientific data (temperature, salinity, etc.) organized as grids (e.g., satellite images) or tables (e.g., station measurements).

**Variables:** Named data fields within datasets (e.g., "sea_surface_temperature") with associated metadata (units, long names, attributes).

**Constraints:** Subsetting specifications (date ranges, geographic bounds, variable selections) applied to data requests.

**Formats:** Output representations (NetCDF, CSV, JSON, KML, etc.) for delivering results.

## Architecture Overview

### Command Structure

The CLI is organized into command groups matching ERDDAP operational domains:

```
cli-anything-erddap
├── data         # Dataset operations (download, search, list)
├── server       # Server management (status, configuration)
├── dataset      # Dataset administration (create, validate, reload)
├── convert      # Format and metadata conversion
└── info         # Information/documentation
```

### Session State Model

Sessions maintain context across commands:

```python
Session {
    "server_url": "http://localhost:8080/erddap",
    "last_dataset": "erdMBsstd",
    "last_results": {...},
    "constraints": {...},
    "output_format": "nc"
}
```

**Persistence:** Session state saved to `.erddap_session.json` in project directory.

**Commands Affecting State:**
- `data download` - Updates `last_results`
- `data select` - Updates `last_dataset`, `constraints`

### Output Formats

All commands support two output modes:

**Human-Readable (default):**
```
Dataset: erdMBsstd
Title: NOAA/OceanWatch CW SST
Type: Grid
Variables: 1
  - sea_surface_temperature (degree_C)
```

**JSON (--json flag):**
```json
{
  "status": "success",
  "command": "data:info",
  "data": {...},
  "error": null,
  "timestamp": "2024-01-01T00:00:00Z"
}
```

## Command Reference

### `data` Group - Dataset Operations

#### `data list [options]`
List available datasets.

**Options:**
- `--server <url>` - Target ERDDAP server
- `--limit <N>` - Limit results to N datasets
- `--type <type>` - Filter by type (grid, table)
- `--json` - JSON output

**Examples:**
```bash
cli-anything-erddap data list
cli-anything-erddap data list --type grid --limit 10
cli-anything-erddap data list --json | jq '.data[] | .id'
```

#### `data info <dataset_id> [options]`
Display detailed information about a dataset.

**Options:**
- `--server <url>` - Target ERDDAP server
- `--json` - JSON output

**Output:**
- Dataset title and description
- Data type (grid or table)
- Available variables with units and dimensions
- Time range and geographic extent
- Access URLs

**Examples:**
```bash
cli-anything-erddap data info erdMBsstd
cli-anything-erddap data info --json erdMBsstd | jq '.data.variables'
```

#### `data search <query> [options]`
Search for datasets by keyword or metadata.

**Options:**
- `--server <url>` - Target ERDDAP server
- `--limit <N>` - Number of results (default: 10)
- `--json` - JSON output

**Examples:**
```bash
cli-anything-erddap data search "temperature"
cli-anything-erddap data search "salinity AND grid" --limit 5
```

#### `data download <dataset_id> <variables> [options]`
Download data from a dataset with optional subsetting.

**Arguments:**
- `dataset_id` - Target dataset
- `variables` - Comma-separated variable names

**Options:**
- `--server <url>` - Target ERDDAP server
- `--format <fmt>` - Output format (nc, csv, json, etc.)
- `--time <range>` - Time constraint (e.g., "2024-01-01 to 2024-01-31")
- `--lat <range>` - Latitude constraint (e.g., "45 to 50")
- `--lon <range>` - Longitude constraint (e.g., "-120 to -115")
- `--depth <range>` - Depth constraint (e.g., "0 to 100")
- `--output <path>` - Save to file (default: stdout or auto-named)
- `--json` - JSON output

**Examples:**
```bash
# Download all data as NetCDF
cli-anything-erddap data download erdMBsstd sea_surface_temperature --format nc

# Download subset with constraints
cli-anything-erddap data download erdMBsstd temperature,salinity \
  --time "2024-01-01 to 2024-01-31" \
  --lat "30 to 45" --lon "-120 to -100" \
  --output sst_jan_2024.nc

# Stream as JSON to stdout
cli-anything-erddap data download erdMBsstd sst --format json | jq '.data'
```

#### `data select <dataset_id> [options]`
Select a dataset for session operations (sets state).

**Options:**
- `--server <url>` - Target ERDDAP server

**Effect:** Updates session state with selected dataset.

### `dataset` Group - Administration

#### `dataset create [options]`
Create a new dataset definition interactively or from template.

**Options:**
- `--interactive` - Guided configuration (default)
- `--type <type>` - Template type (grid-netcdf, table-ascii, etc.)
- `--source <path>` - Data source path
- `--output <file>` - Write to file (default: stdout)

**Process:**
1. Prompts for dataset type
2. Prompts for data source
3. Auto-detects variables and metadata
4. Generates XML definition
5. Offers validation

**Examples:**
```bash
cli-anything-erddap dataset create --type grid-netcdf --source /data/sst_*.nc
cli-anything-erddap dataset create --interactive
```

#### `dataset validate <file> [options]`
Validate a datasets.xml file or single dataset definition.

**Options:**
- `--server <url>` - Validate against running ERDDAP
- `--fix` - Attempt to fix validation errors

**Output:**
- List of validation issues
- Severity levels (error, warning, info)
- Suggestions for fixes

**Examples:**
```bash
cli-anything-erddap dataset validate /etc/erddap/datasets.xml
cli-anything-erddap dataset validate new_dataset.xml --server http://localhost:8080/erddap
```

#### `dataset reload [options]`
Reload dataset definitions on running ERDDAP server.

**Options:**
- `--server <url>` - Target ERDDAP server
- `--wait` - Wait for reload to complete
- `--timeout <sec>` - Timeout in seconds (default: 300)

**Examples:**
```bash
cli-anything-erddap dataset reload --server http://localhost:8080/erddap
cli-anything-erddap dataset reload --wait
```

### `server` Group - Server Operations

#### `server status [options]`
Display server status and statistics.

**Options:**
- `--server <url>` - Target ERDDAP server
- `--json` - JSON output
- `--watch` - Continuous update

**Output:**
- Version information
- Uptime
- Dataset counts
- Memory usage
- Recent operations

**Examples:**
```bash
cli-anything-erddap server status
cli-anything-erddap server status --json | jq '.data.uptime'
cli-anything-erddap server status --watch
```

#### `server config [options]`
Display or modify server configuration.

**Options:**
- `--server <url>` - Target ERDDAP server
- `--get <key>` - Get configuration value
- `--set <key> <value>` - Set configuration value (admin only)
- `--list` - List all configuration keys
- `--json` - JSON output

**Examples:**
```bash
cli-anything-erddap server config --list
cli-anything-erddap server config --get title
```

### `convert` Group - Format Conversion

#### `convert format <input> <output_format> [options]`
Convert data between formats.

**Formats Supported:**
- `nc`, `netcdf` - NetCDF
- `csv`, `tsv` - Comma/tab-separated values
- `json` - JSON
- `xml` - XML
- `geojson` - GeoJSON
- `kml` - Google Earth KML
- `html` - HTML table

**Options:**
- `--input-format <fmt>` - Input format (auto-detected if omitted)
- `--pretty` - Pretty-print output

**Examples:**
```bash
cli-anything-erddap convert format data.nc csv
cli-anything-erddap convert format data.json geojson --pretty
```

#### `convert metadata <file> [options]`
Convert between metadata formats (DAS, DDS, ISO, CF, etc.).

**Formats:**
- `das` - OPENDAP DAS
- `dds` - OPENDAP DDS
- `iso` - ISO 19115 XML
- `cf` - CF Conventions
- `json` - JSON metadata

**Examples:**
```bash
cli-anything-erddap convert metadata dataset.nc --output-format iso
```

### `info` Group - Documentation

#### `info commands [options]`
List available commands and options.

**Options:**
- `--verbose` - Detailed help
- `--group <group>` - Help for specific group

#### `info datasets [options]`
Show information about public ERDDAP datasets.

**Options:**
- `--server <url>` - Target ERDDAP server
- `--featured` - Show featured datasets only
- `--json` - JSON output

## Constraint Syntax

### Time Constraints

**Format:** `"YYYY-MM-DD[THH:MM:SSZ] to YYYY-MM-DD[THH:MM:SSZ]"`

**Examples:**
```
--time "2024-01-01 to 2024-12-31"
--time "2024-01-01T00:00:00Z to 2024-01-31T23:59:59Z"
```

### Geographic Constraints

**Latitude/Longitude:** `<min> to <max>` (decimal degrees)
**Depth/Altitude:** `<min> to <max>` (meters, with sign convention)

**Examples:**
```
--lat "30 to 45"
--lon "-120 to -100"
--depth "0 to 5000"     # 0 to 5000m deep
--altitude "-100 to 0"  # 100m below to sea level
```

### Variable Selection

**Format:** Comma-separated variable names

**Examples:**
```
--variables "temperature,salinity"
--variables "sea_surface_temperature"
```

## Session Management

### Configuration

Session state stored in: `~/.erddap_cli/session.json`

**Default Session:**
```json
{
  "server_url": "https://coastwatch.pfeg.noaa.gov/erddap",
  "last_dataset": null,
  "last_results": null,
  "output_format": "nc",
  "constraints": {}
}
```

### Commands

#### `session show`
Display current session state.

#### `session clear`
Clear session state.

#### `session server <url>`
Set default server URL.

## Error Handling

### Error Codes

- `INVALID_DATASET` - Dataset ID not found
- `INVALID_VARIABLE` - Variable not found in dataset
- `SERVER_UNAVAILABLE` - Cannot connect to ERDDAP server
- `INVALID_CONSTRAINT` - Malformed constraint syntax
- `INVALID_FORMAT` - Unsupported output format
- `PERMISSION_DENIED` - Administrative operation without auth
- `FILE_NOT_FOUND` - Data file path does not exist
- `TIMEOUT` - Operation exceeded time limit

### Error Response Format

```json
{
  "status": "error",
  "command": "data:download",
  "data": null,
  "error": {
    "code": "INVALID_DATASET",
    "message": "Dataset 'badid' not found. Did you mean 'erdMBsstd'?",
    "suggestion": "Use 'data list' to see available datasets"
  },
  "timestamp": "2024-01-01T00:00:00Z"
}
```

## Configuration File Format

### Setup Configuration (`~/.erddap_cli/config.yaml`)

```yaml
# Default ERDDAP server
server:
  url: "https://coastwatch.pfeg.noaa.gov/erddap"
  timeout: 30
  max_retries: 3

# Output preferences
output:
  format: "nc"
  pretty_json: true
  colors: true

# Session
session:
  directory: "~/.erddap_cli"
  persist_history: true

# Advanced
logging:
  level: "INFO"
  file: "~/.erddap_cli/cli.log"
```

## Workflow Examples

### Example 1: Discover and Download SST Data

```bash
# List available SST datasets
$ cli-anything-erddap data search "sea surface temperature" --limit 5

# Get details on top result
$ cli-anything-erddap data info erdMBsstd

# Download January 2024 data for region
$ cli-anything-erddap data download erdMBsstd sea_surface_temperature \
  --time "2024-01-01 to 2024-01-31" \
  --lat "30 to 45" --lon "-120 to -100" \
  --format nc --output sst_jan_2024.nc

# Verify download
$ ls -lh sst_jan_2024.nc
```

### Example 2: Create and Deploy Custom Dataset

```bash
# Create dataset from local NetCDF files
$ cli-anything-erddap dataset create \
  --type grid-netcdf \
  --source /data/mydata_*.nc

# Dataset definition appears on stdout - save to file
$ cli-anything-erddap dataset create \
  --type grid-netcdf \
  --source /data/mydata_*.nc \
  --output my_dataset.xml

# Validate the definition
$ cli-anything-erddap dataset validate my_dataset.xml

# If running own ERDDAP instance, validate against it
$ cli-anything-erddap dataset validate my_dataset.xml \
  --server http://localhost:8080/erddap

# After deployment, reload datasets
$ cli-anything-erddap dataset reload \
  --server http://localhost:8080/erddap
```

### Example 3: Batch Download Multiple Datasets

```bash
# Download data from multiple datasets
for dataset in erdMBsstd erdSSSv5 erdHBSSS3day; do
  echo "Downloading $dataset..."
  cli-anything-erddap data download "$dataset" "*" \
    --time "2024-01-01 to 2024-01-31" \
    --format csv \
    --output "output/${dataset}_jan2024.csv"
done

# Convert to JSON for processing
for file in output/*.csv; do
  cli-anything-erddap convert format "$file" json > "${file%.csv}.json"
done
```

## Performance Considerations

### Caching

- Session caches dataset metadata (TTL: 1 hour)
- Download results cached in `~/.erddap_cli/cache/`
- Clear with `session clear` or manual deletion

### Large Downloads

- Supports streaming for large files
- Use `--output -` to pipe to stdout
- Specify `--format csv` for smaller file sizes

### Server Load

- Implement exponential backoff for retries
- Respect server rate limits
- Batch operations where possible

## Troubleshooting

### Common Issues

**"Cannot connect to ERDDAP server"**
- Verify server URL is correct and accessible
- Check network connectivity
- Try `server status` to test connection

**"Dataset not found"**
- Use `data list` to verify dataset ID
- Check dataset ID is case-sensitive
- May be dataset-specific access restrictions

**"Invalid constraint syntax"**
- Verify constraint format matches documentation
- Check date/time format (YYYY-MM-DD)
- Ensure numeric ranges are valid

### Debug Mode

```bash
cli-anything-erddap --debug --verbose data download erdMBsstd sst
```

Enables:
- Verbose logging
- Full HTTP request/response display
- Stack traces on errors
- Cache statistics

## API Integration

The CLI can be used programmatically via subprocess:

```python
import subprocess
import json

result = subprocess.run(
    ["cli-anything-erddap", "data", "list", "--json"],
    capture_output=True,
    text=True
)

data = json.loads(result.stdout)
for dataset in data["data"][:5]:
    print(f"{dataset['id']}: {dataset['title']}")
```

## References

- ERDDAP Documentation: https://erddap.github.io/
- REST API Docs: https://erddap.github.io/rest-api/
- CF Conventions: http://cfconventions.org/
- OPeNDAP Protocol: https://www.opendap.org/
