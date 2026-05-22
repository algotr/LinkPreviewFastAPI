# Link Preview API

A small FastAPI service that fetches a webpage and returns a simple link-preview (title, description, image, site name) extracted from common metadata tags.

## Features

- Extracts metadata from Open Graph, Twitter Card and standard HTML tags.
- Resolves relative image URLs to absolute using the requested page URL.
- Uses an async HTTP client with a short timeout and browser-like `User-Agent` header.

## Files

- `main.py`: FastAPI application implementing the `/api/preview` endpoint.
- `requirements.txt`: Python dependencies used by the project.

See `main.py` for implementation details and behavior.

## Requirements

Install Python 3.8+ and create a virtual environment. The project depends on:

```
fastapi
httpx
beautifulsoup4
uvicorn
```

Or install directly from `requirements.txt`:

```bash
python -m venv .venv
source .venv/bin/activate   # PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run

Start the server locally with Uvicorn:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000` and FastAPI's interactive docs at `http://localhost:8000/docs`.

## API

GET `/api/preview?url=<target_url>`

Query parameters:
- `url` (required): full page URL to preview. Must start with `http://` or `https://`.

Response schema (JSON):

```
{
  "title": "...",
  "description": "...",
  "image_url": "...",
  "site_name": "..."
}
```

Example curl:

```bash
curl -s "http://localhost:8000/api/preview?url=https://example.com"
```

## Implementation notes

- The endpoint uses `httpx.AsyncClient` with `timeout=5.0` and `follow_redirects=True`.
- It sets a browser `User-Agent` header to reduce the chance of being blocked.
- Metadata extraction looks for `og:...`, `twitter:...` and standard `meta name="description"` tags.
- Title falls back to the page `<title>` when no OG/Twitter title is present.
- Relative image URLs are converted to absolute using `urllib.parse.urljoin`.
- Validation: requests that don't use `http`/`https` or that fail to fetch the page return HTTP 400 with a descriptive message.

## Caveats & next steps

- Consider adding stricter URL validation (e.g., `pydantic.HttpUrl`) and better error codes for different failure modes.
- Add caching and rate-limiting for production use to avoid repeated requests to the same URLs.
- Improve HTML parsing heuristics for sites that use unusual meta tags.

## License

Unlicensed — use or adapt freely, or add a license file if needed.
