import httpx
from bs4 import BeautifulSoup
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, HttpUrl
from urllib.parse import urljoin

app = FastAPI(title="Linl Preview API")

# Define the response schema structure
class LinkPreviewResponse(BaseModel):
    title: str|None=None
    description: str|None=None
    image_url: str|None=None
    site_name: str|None=None
    

@app.get("/api/preview", response_model=LinkPreviewResponse)
async def get_link_preview(url: str = Query(..., description="The fill website URL to preview")):
    # 1. Clean and validate URL syntax basic behavior
    if not url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="Invalid URL scheme. Must use http or htttps.")
    
    # Configure headers to mimic a browser so websites don't block the request
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        # 2. Fetch the target website HTML safely with a timeout limit
        async with httpx.AsyncClient(timeout=5.0, follow_redirects=True) as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            html_content = response.text
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to reach or fetch target website: {str(e)}"
        )
    soup = BeautifulSoup(html_content, "html.parser")
    
    def get_meta_content(attributes: list[str]) -> str | None:
        for attr_value in attributes:
            # look for <meta property="...."> or <meta name="...">
            tag = soup.find("meta", {"property": attr_value}) or soup.find("meta", {"name": attr_value})
            if tag and tag.get("content"):
                return tag["content"].strip()
        return None
    
    site_name = get_meta_content(["og:site_name"])
    description = get_meta_content(["og:description", "twitter:description", "description"])
    image_url = get_meta_content(["og:image", "twitter:image"])
    
    # extract title (fallback chain: open graph -> twitter card -> standard html <title>)
    title = get_meta_content(["og:title", "twitter:title"])
    if not title:
        title_tag = soup.find("title")
        title = title_tag.get_text().strip() if title_tag else "No Title Available"
    
    # Fix relative image path
    if image_url and not image_url.startswith(("http://", "https://")):
        image_url = urljoin(url, image_url)
    
    return LinkPreviewResponse(
        title=title,
        description=description,
        image_url=image_url,
        site_name=site_name
    )