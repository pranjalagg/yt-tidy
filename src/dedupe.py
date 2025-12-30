"""Deduplication logic for YouTube playlists."""

from dataclasses import dataclass
from typing import List

from .youtube_client import PlaylistItem


@dataclass
class DuplicateInfo:
    """Information about a duplicate video."""
    
    duplicate: PlaylistItem  # The duplicate item to be removed
    first_occurrence: PlaylistItem  # The first occurrence that will be kept


@dataclass
class DedupeResult:
    """Result of deduplication analysis."""
    
    total_items: int
    unique_items: int
    duplicate_infos: List[DuplicateInfo]  # Detailed info about duplicates
    
    @property
    def duplicate_count(self) -> int:
        """Number of duplicate items to remove."""
        return len(self.duplicate_infos)
    
    @property
    def duplicates(self) -> List[PlaylistItem]:
        """List of duplicate items to remove (for backward compatibility)."""
        return [info.duplicate for info in self.duplicate_infos]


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
    first_occurrences: dict[str, PlaylistItem] = {}
    duplicate_infos: List[DuplicateInfo] = []
    
    # Items should already be sorted by position, but sort to be safe
    sorted_items = sorted(items, key=lambda x: x.position)
    
    for item in sorted_items:
        if item.video_id in first_occurrences:
            # This is a duplicate - mark for removal
            duplicate_infos.append(DuplicateInfo(
                duplicate=item,
                first_occurrence=first_occurrences[item.video_id],
            ))
        else:
            # First occurrence - keep it
            first_occurrences[item.video_id] = item
    
    return DedupeResult(
        total_items=len(items),
        unique_items=len(first_occurrences),
        duplicate_infos=duplicate_infos,
    )

