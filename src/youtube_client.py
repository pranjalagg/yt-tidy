"""YouTube API client wrapper for playlist operations."""

from dataclasses import dataclass
from typing import Generator

from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials


@dataclass
class PlaylistItem:
    """Represents a video item in a playlist."""
    
    item_id: str  # Playlist item ID (used for deletion)
    video_id: str  # YouTube video ID
    title: str
    position: int


class YouTubeClient:
    """Client for interacting with YouTube Data API v3."""
    
    def __init__(self, credentials: Credentials):
        """
        Initialize the YouTube client.
        
        Args:
            credentials: Authenticated OAuth credentials
        """
        self.youtube = build("youtube", "v3", credentials=credentials)
    
    def get_playlist_items(self, playlist_id: str) -> Generator[PlaylistItem, None, None]:
        """
        Fetch all items from a playlist.
        
        This method handles pagination automatically and yields items
        as they are fetched.
        
        Args:
            playlist_id: The YouTube playlist ID
            
        Yields:
            PlaylistItem objects for each video in the playlist
        """
        next_page_token = None
        
        while True:
            request = self.youtube.playlistItems().list(
                part="snippet",
                playlistId=playlist_id,
                maxResults=50,  # Maximum allowed by API
                pageToken=next_page_token,
            )
            response = request.execute()
            
            for item in response.get("items", []):
                snippet = item["snippet"]
                yield PlaylistItem(
                    item_id=item["id"],
                    video_id=snippet["resourceId"]["videoId"],
                    title=snippet.get("title", "Unknown"),
                    position=snippet["position"],
                )
            
            next_page_token = response.get("nextPageToken")
            if not next_page_token:
                break
    
    def remove_playlist_item(self, item_id: str) -> None:
        """
        Remove an item from a playlist.
        
        Args:
            item_id: The playlist item ID to remove (not the video ID)
        """
        self.youtube.playlistItems().delete(id=item_id).execute()

