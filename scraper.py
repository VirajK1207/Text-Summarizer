# scraper.py - URL Article Scraper
# Extracts clean readable text from any article URL

import requests
from bs4 import BeautifulSoup
import re

# Headers to mimic a real browser request
# Some websites block bots, so we pretend to be a real browser
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


def clean_text(text):
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove special unicode characters
    text = re.sub(r'[^\x00-\x7F]+', ' ', text)
    # Fix multiple spaces
    text = re.sub(r' +', ' ', text)
    return text.strip()


def scrape_url(url):
    try:
        # Validate URL format
        if not url.startswith(("http://", "https://")):
            return {
                "success": False,
                "error": "Invalid URL. Please include http:// or https://"
            }

        # Fetch the webpage
        response = requests.get(url, headers=HEADERS, timeout=10)

        if response.status_code != 200:
            return {
                "success": False,
                "error": f"Could not access URL. Status code: {response.status_code}"
            }

        # Parse the HTML
        soup = BeautifulSoup(response.text, "html.parser")

        # Remove unwanted tags (ads, menus, scripts)
        for tag in soup(["script", "style", "nav", "footer",
                          "header", "aside", "form", "button",
                          "iframe", "img", "figure", "figcaption"]):
            tag.decompose()

        # Extract article title
        title = ""
        if soup.find("h1"):
            title = soup.find("h1").get_text(strip=True)

        # Common content class names used by news/blog sites
        article_classes = [
            "article", "article-body", "article-content",
            "post-content", "entry-content", "story-body",
            "content", "main-content", "article__body"
        ]

        text = ""

        # Strategy 1 - find article tag
        article = soup.find("article")
        if article:
            text = article.get_text(separator=" ", strip=True)

        # Strategy 2 - find common content divs
        if not text:
            for class_name in article_classes:
                div = soup.find("div", class_=class_name)
                if div:
                    text = div.get_text(separator=" ", strip=True)
                    break

        # Strategy 3 - grab all paragraph tags
        if not text:
            paragraphs = soup.find_all("p")
            text = " ".join([p.get_text(strip=True) for p in paragraphs])

        # Clean the extracted text
        text = clean_text(text)

        if len(text.split()) < 50:
            return {
                "success": False,
                "error": "Could not extract enough text from this URL. Try pasting the text directly."
            }

        return {
            "success": True,
            "text": text,
            "title": title,
            "word_count": len(text.split())
        }

    except requests.exceptions.Timeout:
        return {
            "success": False,
            "error": "Request timed out. The website took too long to respond."
        }

    except requests.exceptions.ConnectionError:
        return {
            "success": False,
            "error": "Could not connect to the URL. Please check your internet connection."
        }

    except Exception as e:
        return {
            "success": False,
            "error": f"An unexpected error occurred: {str(e)}"
        }