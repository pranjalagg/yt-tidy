"""Deduplication logic for YouTube playlists."""

from dataclasses import dataclass
from typing import List

from .youtube_client import PlaylistItem


@dataclass
class DedupeResult:
    """Result of deduplication analysis."""
    
    total_items: int
    unique_items: int
    duplicates: List[PlaylistItem]  # Items to be removed (not the first occurrence)
    
    @property
    def duplicate_count(self) -> int:
        """Number of duplicate items to remove."""
        return len(self.duplicates)


def find_duplicates(items: List[PlaylistItem]) -> DedupeResult:
    """
    Identify duplicate videos in a playlist.
    
    This function scans through playlist items and identifies duplicates
    based on video ID. The first occurrence of each video is kept, and
    subsequent occurrences are marked as duplicates.
    
    Args:
        items: List of playlist items (should be in playlist order)
        
    Returns:
        DedupeResult containing the analysis results and duplicates to remove
    """
    seen_video_ids: set[str] = set()
    duplicates: List[PlaylistItem] = []
    
    # Items should already be sorted by position, but sort to be safe
    sorted_items = sorted(items, key=lambda x: x.position)
    
    for item in sorted_items:
        if item.video_id in seen_video_ids:
            # This is a duplicate - mark for removal
            duplicates.append(item)
        else:
            # First occurrence - keep it
            seen_video_ids.add(item.video_id)
    
    return DedupeResult(
        total_items=len(items),
        unique_items=len(seen_video_ids),
        duplicates=duplicates,
    )

