"""Main CLI entry point for ERDDAP."""
import click
import json
import sys
from pathlib import Path
from typing import Any, Dict, Optional

from cli_anything.erddap.core.project import Project
from cli_anything.erddap.core.session import Session
from cli_anything.erddap.core.export import Exporter
from cli_anything.erddap.core.erddap_api import ERDDAPClient
from cli_anything.erddap.utils.validators import (
    validate_dataset_id,
    validate_output_format,
    parse_time_range,
    parse_geographic_range,
)
from cli_anything.erddap.utils.parsers import (
    parse_dataset_list,
    parse_dataset_info,
)


@click.group()
@click.option("--project", type=str, help="Project directory")
@click.option("--server", type=str, help="ERDDAP server URL")
@click.option("--json", "output_json", is_flag=True, help="JSON output")
@click.option("--debug", is_flag=True, help="Debug mode")
@click.pass_context
def cli(
    ctx: click.Context,
    project: Optional[str],
    server: Optional[str],
    output_json: bool,
    debug: bool,
) -> None:
    """ERDDAP CLI harness - Easier Distributed Access to Remote Data.

    Access ERDDAP data servers from the command line with powerful dataset
    search, download, and management capabilities.
    """
    ctx.ensure_object(dict)

    # Load or create project
    if project:
        try:
            ctx.obj["project"] = Project.load(project)
        except ValueError:
            ctx.obj["project"] = Project.create("default", project)
    else:
        ctx.obj["project"] = None

    # Initialize session
    ctx.obj["session"] = Session(ctx.obj["project"])

    # Use provided server or default from session
    server_url = server or ctx.obj["session"].get_state("server_url")
    ctx.obj["session"].set_state("server_url", server_url)

    # Initialize API client
    ctx.obj["client"] = ERDDAPClient(server_url)

    # Output format
    ctx.obj["output_json"] = output_json
    ctx.obj["debug"] = debug


@cli.group()
@click.pass_context
def data(ctx: click.Context) -> None:
    """Dataset operations."""
    pass


@data.command()
@click.option("--limit", type=int, default=None, help="Limit results")
@click.option("--type", type=str, help="Filter by type (grid, table)")
@click.pass_context
def list(
    ctx: click.Context,
    limit: Optional[int],
    type: Optional[str],
) -> None:
    """List available datasets."""
    try:
        client: ERDDAPClient = ctx.obj["client"]
        session: Session = ctx.obj["session"]
        output_json: bool = ctx.obj["output_json"]

        # Fetch dataset list
        raw_data = client.list_datasets(limit=limit)
        datasets = parse_dataset_list(raw_data)

        # Filter by type if specified
        if type:
            datasets = [d for d in datasets if d.get("type") == type]

        # Format output
        if output_json:
            exporter = Exporter("success", "data:list")
            click.echo(exporter.export_json({"datasets": datasets}))
        else:
            shown = min(20, len(datasets))
            click.echo(f"\nShowing {shown} of {len(datasets)} datasets:\n")

            for ds in datasets[:20]:  # Show first 20
                if not isinstance(ds, dict):
                    continue

                # Try all common column name variations
                dataset_id = (ds.get('datasetID') or
                             ds.get('Dataset ID') or
                             ds.get('dataset_id') or
                             ds.get('id') or
                             ds.get('ID') or '')

                title = (ds.get('title') or
                        ds.get('Title') or
                        ds.get('summary') or
                        ds.get('description') or '')

                if dataset_id:
                    click.echo(f"  - {dataset_id}")
                    if title:
                        click.echo(f"    {title}")

    except Exception as e:
        error_response(ctx, "data:list", str(e))


@data.command()
@click.argument("dataset_id")
@click.pass_context
def info(ctx: click.Context, dataset_id: str) -> None:
    """Display dataset information."""
    try:
        if not validate_dataset_id(dataset_id):
            error_response(ctx, "data:info", "Invalid dataset ID format")
            return

        client: ERDDAPClient = ctx.obj["client"]
        output_json: bool = ctx.obj["output_json"]

        # Fetch dataset info - note: returns 'columns' not 'variables'
        dataset_info = client.get_dataset_info(dataset_id)

        # Format output
        if output_json:
            exporter = Exporter("success", "data:info")
            click.echo(exporter.export_json({"dataset": dataset_info}))
        else:
            click.echo(f"\nDataset: {dataset_info.get('id')}")
            if dataset_info.get('type'):
                click.echo(f"Type: {dataset_info.get('type')}")

            columns = dataset_info.get('columns', [])
            if columns:
                col_count = dataset_info.get('columnCount', len(columns))
                click.echo(f"\nAvailable Variables ({col_count}):")
                click.echo("-" * 80)

                # Display variables in columns
                cols_per_line = 2
                for i in range(0, len(columns), cols_per_line):
                    batch = columns[i:i+cols_per_line]
                    for col in batch:
                        col_name = col.get('name') if isinstance(col, dict) else str(col)
                        click.echo(f"  {col_name}")

                if len(columns) > 20:
                    click.echo(f"\n  (showing all {len(columns)} variables)")

            sample_rows = dataset_info.get('rows', [])
            if sample_rows and columns:
                click.echo(f"\nSample Data:")
                click.echo("-" * 60)
                row = sample_rows[0]
                for i, col in enumerate(columns[:8]):  # Show first 8
                    col_name = col.get('name', col) if isinstance(col, dict) else col
                    if i < len(row):
                        click.echo(f"  {col_name}: {row[i]}")
                if len(columns) > 8:
                    click.echo(f"  ... and {len(columns) - 8} more variables")

    except Exception as e:
        if ctx.obj["debug"]:
            import traceback
            click.echo(f"Debug: {traceback.format_exc()}", err=True)
        error_response(ctx, "data:info", str(e))


@data.command()
@click.argument("query")
@click.option("--limit", type=int, default=10, help="Result limit")
@click.pass_context
def search(ctx: click.Context, query: str, limit: int) -> None:
    """Search for datasets."""
    try:
        client: ERDDAPClient = ctx.obj["client"]
        output_json: bool = ctx.obj["output_json"]

        # Search datasets
        results = client.search_datasets(query, limit=limit)

        # Format output
        if output_json:
            exporter = Exporter("success", "data:search")
            click.echo(exporter.export_json({"results": results}))
        else:
            if not results:
                click.echo("No results found")
            else:
                click.echo(f"\nFound {len(results)} datasets:\n")
                for result in results:
                    # Handle different column name variations
                    dataset_id = result.get('Dataset ID') or result.get('id') or result.get('ID') or ''
                    title = result.get('Title') or result.get('title') or ''
                    click.echo(f"  - {dataset_id}")
                    if title:
                        click.echo(f"    {title}")

    except Exception as e:
        error_response(ctx, "data:search", str(e))


@data.command()
@click.argument("dataset_id")
@click.argument("variables")
@click.option("--format", default="nc", help="Output format")
@click.option("--time", help="Time range (e.g., '2024-01-01 to 2024-12-31')")
@click.option("--lat", help="Latitude range (e.g., '30 to 45')")
@click.option("--lon", help="Longitude range (e.g., '-120 to -100')")
@click.option("--output", type=click.Path(), help="Output file")
@click.pass_context
def download(
    ctx: click.Context,
    dataset_id: str,
    variables: str,
    format: str,
    time: Optional[str],
    lat: Optional[str],
    lon: Optional[str],
    output: Optional[str],
) -> None:
    """Download dataset with constraints."""
    try:
        if not validate_dataset_id(dataset_id):
            error_response(ctx, "data:download", "Invalid dataset ID")
            return

        if not validate_output_format(format):
            error_response(ctx, "data:download", "Invalid output format")
            return

        client: ERDDAPClient = ctx.obj["client"]
        output_json: bool = ctx.obj["output_json"]
        session: Session = ctx.obj["session"]

        # Build constraints (as tuples for range, API will format correctly)
        constraints: Dict[str, Any] = {}
        if time:
            start, end = parse_time_range(time)
            if start and end:
                constraints["time"] = (start, end)

        if lat:
            lat_min, lat_max = parse_geographic_range(lat)
            if lat_min is not None and lat_max is not None:
                constraints["lat"] = (lat_min, lat_max)

        if lon:
            lon_min, lon_max = parse_geographic_range(lon)
            if lon_min is not None and lon_max is not None:
                constraints["lon"] = (lon_min, lon_max)

        # Parse variable list
        var_list = [v.strip() for v in variables.split(",")]

        # Download data
        data_content = client.download_data(
            dataset_id,
            var_list,
            constraints,
            format,
        )

        # Save or output
        if output:
            Path(output).write_bytes(data_content)
            result = {"file": output, "size": len(data_content)}
        else:
            sys.stdout.buffer.write(data_content)
            result = {"size": len(data_content)}

        # Format JSON output
        if output_json:
            exporter = Exporter("success", "data:download")
            click.echo(exporter.export_json(result), err=True)

        # Update session
        session.set_state("last_dataset", dataset_id)
        session.set_state("last_results", result)

    except Exception as e:
        error_response(ctx, "data:download", str(e))


@cli.group()
def session() -> None:
    """Session management."""
    pass


@session.command()
@click.pass_context
def show(ctx: click.Context) -> None:
    """Display session state."""
    try:
        session: Session = ctx.obj["session"]
        output_json: bool = ctx.obj["output_json"]

        state = session.state

        if output_json:
            exporter = Exporter("success", "session:show")
            click.echo(exporter.export_json(state))
        else:
            click.echo("Session State:")
            for key, value in state.items():
                click.echo(f"  {key}: {value}")

    except Exception as e:
        error_response(ctx, "session:show", str(e))


@session.command()
@click.pass_context
def clear(ctx: click.Context) -> None:
    """Clear session state."""
    try:
        session: Session = ctx.obj["session"]
        output_json: bool = ctx.obj["output_json"]

        session.clear_state()

        if output_json:
            exporter = Exporter("success", "session:clear")
            click.echo(exporter.export_json({"status": "cleared"}))
        else:
            click.echo("Session cleared.")

    except Exception as e:
        error_response(ctx, "session:clear", str(e))


@session.command()
@click.argument("url")
@click.pass_context
def server(ctx: click.Context, url: str) -> None:
    """Set default ERDDAP server."""
    try:
        session: Session = ctx.obj["session"]
        output_json: bool = ctx.obj["output_json"]

        session.set_state("server_url", url)

        if output_json:
            exporter = Exporter("success", "session:server")
            click.echo(exporter.export_json({"server": url}))
        else:
            click.echo(f"Server set to: {url}")

    except Exception as e:
        error_response(ctx, "session:server", str(e))


@cli.group()
def server() -> None:
    """Server operations."""
    pass


@server.command()
@click.pass_context
def status(ctx: click.Context) -> None:
    """Display server status."""
    try:
        client: ERDDAPClient = ctx.obj["client"]
        session: Session = ctx.obj["session"]
        output_json: bool = ctx.obj["output_json"]

        # Check if server is accessible
        accessible = client.is_accessible()
        server_url = session.get_state("server_url", "unknown")

        status_data = {
            "server": server_url,
            "accessible": accessible,
            "status": "online" if accessible else "offline"
        }

        if output_json:
            exporter = Exporter("success", "server:status")
            click.echo(exporter.export_json(status_data))
        else:
            click.echo(f"\nServer Status:")
            click.echo(f"  URL: {server_url}")
            click.echo(f"  Status: {'Online' if accessible else 'Offline'}")

    except Exception as e:
        error_response(ctx, "server:status", str(e))


def error_response(
    ctx: click.Context,
    command: str,
    message: str,
) -> None:
    """Format and output error response.

    Args:
        ctx: Click context
        command: Command name
        message: Error message

    """
    output_json: bool = ctx.obj.get("output_json", False)

    if output_json:
        exporter = Exporter("error", command)
        error = Exporter.format_error("OPERATION_FAILED", message)
        click.echo(exporter.export_json(error=error))
    else:
        click.echo(f"Error: {message}", err=True)

    sys.exit(1)


if __name__ == "__main__":
    cli()
