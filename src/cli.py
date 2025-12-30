"""CLI interface for YouTube Playlist Deduper."""

import json
import re
import sys

import click

from .auth import get_authenticated_credentials
from .youtube_client import YouTubeClient
from .dedupe import find_duplicates


def extract_playlist_id(playlist_input: str) -> str:
    """
    Extract playlist ID from a URL or return the input if it's already an ID.
    
    Args:
        playlist_input: Either a playlist ID or a YouTube playlist URL
        
    Returns:
        The extracted playlist ID
    """
    # Pattern to match YouTube playlist URLs
    url_pattern = r"[?&]list=([a-zA-Z0-9_-]+)"
    match = re.search(url_pattern, playlist_input)
    
    if match:
        return match.group(1)
    
    # Assume it's already a playlist ID
    return playlist_input


@click.command()
@click.argument("playlist")
@click.option(
    "--dry-run",
    is_flag=True,
    help="Preview duplicates without removing them",
)
@click.option(
    "--yes", "-y",
    is_flag=True,
    help="Skip confirmation prompt and remove duplicates immediately",
)
@click.option(
    "--verbose", "-v",
    is_flag=True,
    help="Show detailed info including video URLs and first occurrence positions",
)
@click.option(
    "--interactive", "-i",
    is_flag=True,
    help="Interactively confirm each duplicate removal",
)
@click.option(
    "--json-output",
    is_flag=True,
    help="Output results as JSON (useful for scripting)",
)
def main(playlist: str, dry_run: bool, yes: bool, verbose: bool, interactive: bool, json_output: bool) -> None:
    """
    Remove duplicate videos from a YouTube playlist.
    
    PLAYLIST can be a playlist ID or a full YouTube playlist URL.
    
    Example:
        python -m src PLxxxxxxxxxxxxxxxx
        python -m src "https://www.youtube.com/playlist?list=PLxxxxxxxxxxxxxxxx"
    """
    playlist_id = extract_playlist_id(playlist)
    
    click.echo(f"Playlist ID: {playlist_id}")
    click.echo()
    
    # Authenticate
    click.echo("Authenticating with YouTube...")
    try:
        credentials = get_authenticated_credentials()
    except FileNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    
    client = YouTubeClient(credentials)
    
    # Fetch playlist items
    click.echo("Fetching playlist items...")
    try:
        items = list(client.get_playlist_items(playlist_id))
    except Exception as e:
        click.echo(f"Error fetching playlist: {e}", err=True)
        sys.exit(1)
    
    click.echo(f"Found {len(items)} items in playlist")
    click.echo()
    
    # Find duplicates
    result = find_duplicates(items)
    
    # JSON output mode
    if json_output:
        output = {
            "playlist_id": playlist_id,
            "total_items": result.total_items,
            "unique_items": result.unique_items,
            "duplicate_count": result.duplicate_count,
            "duplicates": [
                {
                    "title": info.duplicate.title,
                    "video_id": info.duplicate.video_id,
                    "position": info.duplicate.position,
                    "url": f"https://youtube.com/watch?v={info.duplicate.video_id}",
                    "first_occurrence_position": info.first_occurrence.position,
                }
                for info in result.duplicate_infos
            ],
        }
        click.echo(json.dumps(output, indent=2))
        return
    
    if result.duplicate_count == 0:
        click.echo("No duplicates found. Playlist is clean!")
        return
    
    click.echo(f"Found {result.duplicate_count} duplicate(s) to remove:")
    click.echo()
    
    for info in result.duplicate_infos:
        dup = info.duplicate
        first = info.first_occurrence
        
        if verbose:
            click.echo(f"  Duplicate at position {dup.position}:")
            click.echo(f"    Title: {dup.title}")
            click.echo(f"    URL:   https://youtube.com/watch?v={dup.video_id}")
            click.echo(f"    First occurrence at position {first.position}")
            click.echo()
        else:
            click.echo(f"  - [{dup.position}] {dup.title} (first at #{first.position})")
    
    if not verbose:
        click.echo()
    
    if dry_run:
        click.echo("Dry run mode - no changes made.")
        return
    
    # Interactive mode - confirm each removal individually
    if interactive:
        click.echo()
        removed = 0
        skipped = 0
        
        for info in result.duplicate_infos:
            dup = info.duplicate
            first = info.first_occurrence
            
            click.echo(f"Duplicate: {dup.title}")
            click.echo(f"  Position: {dup.position} (first at #{first.position})")
            click.echo(f"  URL: https://youtube.com/watch?v={dup.video_id}")
            
            if click.confirm("  Remove this duplicate?", default=True):
                try:
                    client.remove_playlist_item(dup.item_id)
                    removed += 1
                    click.echo("  ✓ Removed")
                except Exception as e:
                    click.echo(f"  ✗ Failed: {e}", err=True)
            else:
                skipped += 1
                click.echo("  Skipped")
            click.echo()
        
        click.echo(f"Done! Removed {removed}, skipped {skipped} duplicate(s).")
        return
    
    # Confirm before deletion unless --yes flag is provided
    if not yes:
        if not click.confirm("Do you want to remove these duplicates?"):
            click.echo("Operation cancelled.")
            return
    
    # Remove duplicates
    click.echo()
    click.echo("Removing duplicates...")
    
    removed = 0
    for item in result.duplicates:
        try:
            client.remove_playlist_item(item.item_id)
            removed += 1
            click.echo(f"  ✓ Removed: {item.title}")
        except Exception as e:
            click.echo(f"  ✗ Failed to remove '{item.title}': {e}", err=True)
    
    click.echo()
    click.echo(f"Done! Removed {removed} duplicate(s).")
    click.echo(f"Playlist now has {result.unique_items} unique videos.")


if __name__ == "__main__":
    main()

