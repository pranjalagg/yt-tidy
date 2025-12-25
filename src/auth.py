"""OAuth 2.0 authentication module for YouTube API."""

import os
from pathlib import Path

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

# YouTube API scope for managing playlists
SCOPES = ["https://www.googleapis.com/auth/youtube"]

# Default paths for credentials and token
DEFAULT_CREDENTIALS_PATH = Path("credentials.json")
DEFAULT_TOKEN_PATH = Path("token.json")


def get_authenticated_credentials(
    credentials_path: Path = DEFAULT_CREDENTIALS_PATH,
    token_path: Path = DEFAULT_TOKEN_PATH,
) -> Credentials:
    """
    Get authenticated credentials for YouTube API.
    
    This function handles the full OAuth 2.0 flow:
    1. If a valid token exists, load and return it
    2. If the token is expired but has a refresh token, refresh it
    3. Otherwise, initiate the browser-based OAuth flow
    
    Args:
        credentials_path: Path to the OAuth client secrets file (credentials.json)
        token_path: Path to store/load the user's access token
        
    Returns:
        Authenticated Credentials object
        
    Raises:
        FileNotFoundError: If credentials.json is not found
    """
    creds = None
    
    # Load existing token if available
    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
    
    # If no valid credentials, authenticate
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            # Refresh expired token
            creds.refresh(Request())
        else:
            # Run OAuth flow
            if not credentials_path.exists():
                raise FileNotFoundError(
                    f"OAuth credentials file not found at {credentials_path}. "
                    "Please download it from Google Cloud Console. "
                    "See README.md for instructions."
                )
            
            flow = InstalledAppFlow.from_client_secrets_file(
                str(credentials_path), SCOPES
            )
            creds = flow.run_local_server(port=0)
        
        # Save token for future use
        with open(token_path, "w") as token_file:
            token_file.write(creds.to_json())
    
    return creds

