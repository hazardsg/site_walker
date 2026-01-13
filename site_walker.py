import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin
import time
import argparse
import sys
import os

def is_valid_url(url):
    """Checks if a URL is valid and contains a scheme (http/https)."""
    parsed = urlparse(url)
    return bool(parsed.netloc) and bool(parsed.scheme)

def get_all_website_links(url, domain_name, path_restriction=None):
    """
    Returns all URLs that are found on `url`.
    - Must belong to `domain_name`
    - If `path_restriction` is set, must start with that path.
    """
    urls = set()

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }

    try:
        response = requests.get(url, headers=headers, timeout=5)

        # Skip non-HTML content (PDFs, images, etc.)
        content_type = response.headers.get('Content-Type', '')
        if 'text/html' not in content_type:
            return urls

        soup = BeautifulSoup(response.content, "html.parser")

        for a_tag in soup.findAll("a"):
            href = a_tag.attrs.get("href")
            if href == "" or href is None:
                continue

            href = urljoin(url, href)

            # Clean URL (remove fragments like #header)
            parsed_href = urlparse(href)
            href = parsed_href.scheme + "://" + parsed_href.netloc + parsed_href.path

            if not is_valid_url(href):
                continue

            # 1. Domain Check
            if domain_name not in href:
                continue

            # 2. Path Restriction Check (if enabled)
            if path_restriction:
                if not parsed_href.path.startswith(path_restriction):
                    continue

            urls.add(href)

    except Exception as e:
        print(f"[!] Error fetching {url}: {e}", file=sys.stderr)

    return urls

def crawl(url, max_urls=100, restrict_path=False):
    parsed_url = urlparse(url)
    domain_name = parsed_url.netloc

    # Determine the path restriction string
    path_prefix = None
    if restrict_path:
        path = parsed_url.path

        # If it looks like a file (has an extension), strip the filename
        # e.g. /5.7/index.html -> /5.7/
        if os.path.splitext(path)[1]:
            path_prefix = os.path.dirname(path)
        else:
            path_prefix = path

        # Ensure consistency (restrictions should end in a slash to capture the folder)
        if not path_prefix.endswith('/'):
            path_prefix += '/'

    visited_urls = set()
    urls_to_visit = [url]

    print(f"[*] Starting crawl on: {url}")
    print(f"[*] Domain restricted to: {domain_name}")
    if path_prefix:
        print(f"[*] Path restricted to: {path_prefix} (and sub-paths)")
    print(f"[*] Max limit: {max_urls} pages")
    print("-------------------------------------")

    while urls_to_visit and len(visited_urls) < max_urls:
        current_url = urls_to_visit.pop(0)

        if current_url in visited_urls:
            continue

        print(f"Crawling: {current_url}")

        links = get_all_website_links(current_url, domain_name, path_restriction=path_prefix)

        visited_urls.add(current_url)

        for link in links:
            if link not in visited_urls and link not in urls_to_visit:
                urls_to_visit.append(link)

        time.sleep(0.5) # Politeness delay

    return visited_urls

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Walk a website and generate a list of unique URLs.")

    parser.add_argument("url", help="The starting URL to crawl")
    parser.add_argument("-o", "--output", default="site_urls.txt", help="Output file name")
    parser.add_argument("-m", "--max", type=int, default=50, help="Maximum number of URLs to crawl")
    parser.add_argument("-r", "--restrict", action="store_true", help="Restrict crawl to the starting URL path and its children only.")

    args = parser.parse_args()

    found_urls = crawl(args.url, max_urls=args.max, restrict_path=args.restrict)

    print("-------------------------------------")
    print(f"[*] Finished! Found {len(found_urls)} unique URLs.")

    try:
        with open(args.output, "w") as f:
            for url in sorted(found_urls):
                f.write(url + "\n")
        print(f"[*] Saved list to {args.output}")
    except IOError as e:
        print(f"[!] Error writing to file: {e}")