# Google Fonts Extractor

A Python script that automates the extraction of direct font file URLs (e.g., `.woff2`) from Google Fonts using Playwright.

## How it Works

The script performs the following steps for each font in the list:

1.  **Search**: Navigates to Google Fonts and searches for the specified font family.
2.  **Select**: Clicks on the font result to view its details.
3.  **Get Embed Code**: Simulates user interactions to generate the embed code (CSS link).
4.  **Extract CSS URL**: Parses the clipboard content to find the `fonts.googleapis.com` CSS URL.
5.  **Fetch Font URL**: Downloads the CSS content and extracts the direct URL to the font file (src).
6.  **Save**: Exports the font family name and the direct download URL to a JSON file.

## Requirements

- Python 3.13
- uv

## Setup

```bash
uv sync
playwright install
```

## Usage

1. Open `main.py` and update the `FONTS_TO_SEARCH` list with the fonts you want to extract.
2. Run the script:

```bash
uv run main.py
```

The results will be saved in `extracted_fonts.json`.
