# YouTube Playlist Deduper

A CLI tool to remove duplicate videos from your YouTube playlists. It scans a playlist, identifies duplicates by video ID, and removes all occurrences except the first one.

## Prerequisites

- Python 3.9+
- A Google Cloud project with YouTube Data API v3 enabled

## Google Cloud Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select an existing one)
3. Navigate to **APIs & Services > Library**
4. Search for "YouTube Data API v3" and enable it
5. Go to **APIs & Services > OAuth consent screen**
   - Choose "External" user type
   - Fill in the required fields (App name, User support email, Developer email)
   - Add the scope: `https://www.googleapis.com/auth/youtube`
   - Add your email as a test user
6. Go to **APIs & Services > Credentials**
   - Click "Create Credentials" > "OAuth client ID"
   - Choose "Desktop app" as application type
   - Download the JSON file and save it as `credentials.json` in the project root

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd ytpl-dedupe

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
# Run with a playlist ID
python -m src <playlist-id>

# Run with a full playlist URL
python -m src "https://www.youtube.com/playlist?list=<playlist-id>"
```

On first run, a browser window will open for OAuth authentication. After granting permission, your token will be saved locally for future use.

### CLI Options

| Option | Short | Description |
|--------|-------|-------------|
| `--dry-run` | | Preview duplicates without removing them |
| `--yes` | `-y` | Skip confirmation prompt and remove immediately |
| `--verbose` | `-v` | Show detailed info (URLs, first occurrence positions) |
| `--interactive` | `-i` | Confirm each duplicate removal individually |
| `--json-output` | | Output results as JSON (for scripting) |

### Examples

```bash
# Preview duplicates without removing
python -m src <playlist-id> --dry-run

# Show detailed info about duplicates
python -m src <playlist-id> --dry-run --verbose

# Remove duplicates without confirmation
python -m src <playlist-id> --yes

# Interactively choose which duplicates to remove
python -m src <playlist-id> --interactive

# Get JSON output for scripting
python -m src <playlist-id> --json-output

# Combine options
python -m src <playlist-id> -v -y
```

## How It Works

1. Authenticates with YouTube using OAuth 2.0
2. Fetches all videos in the specified playlist
3. Identifies videos that appear more than once (by video ID)
4. Keeps the first occurrence and removes subsequent duplicates
5. Reports the number of duplicates removed

## Security Notes

- Never commit `credentials.json` or `token.json` to version control
- The `.gitignore` file is configured to exclude these files
- Keep your OAuth credentials secure

