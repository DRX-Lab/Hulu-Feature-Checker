import argparse
import json
import re
import sys
import requests
from typing import Any, Dict, List
from colorama import Fore, Style, init

init(autoreset=True)

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
JSON_PATTERN = (
    r'<div id="modal"></div>\s*'
    r'<script id="__NEXT_DATA__" type="application/json">\s*(\{.*?\})\s*</script>'
)

FEATURE_CHECKS = [
    ("HDR", "hdr", "✓ Dolby Vision & HDR10+", "⚠ No HDR"),
    ("UHD", "uhd", "✓ UHD (SDR)", "⚠ No UHD (SDR)"),
    ("HD", "hd", "✓ HD", "⚠ No HD (SDR)"),
    ("5.1 Audio", "5.1", "✓ 5.1 Surround", "⚠ Stereo Only"),
    ("Audio Description", "da", "✓ Audio Description", ""),
]

def fetch_html(url: str) -> str:
    """Fetch HTML content from the given URL."""
    try:
        response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=10)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        print(f"{Fore.RED}✗ Failed to fetch page: {e}{Style.RESET_ALL}")
        sys.exit(1)


def extract_json(html: str) -> Dict[str, Any]:
    """Extract embedded JSON from Hulu page HTML."""
    match = re.search(JSON_PATTERN, html, re.DOTALL)
    if not match:
        print(f"{Fore.RED}✗ Could not locate embedded JSON data in HTML.{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}⚠ This content may no longer be available on Hulu.{Style.RESET_ALL}")
        sys.exit(1)

    try:
        return json.loads(match.group(1))
    except json.JSONDecodeError as e:
        print(f"{Fore.RED}✗ Failed to parse JSON data: {e}{Style.RESET_ALL}")
        sys.exit(1)

def get_av_features(data: Dict[str, Any]) -> Dict[str, Any]:
    """Locate AV features from parsed JSON data."""
    components = data.get("props", {}).get("pageProps", {}).get("layout", {}).get("components", [])
    for comp in components:
        if comp.get("type") == "detailentity_masthead":
            return {
                "title": comp.get("title", "Unknown Title"),
                "entity_id": comp.get("entityId", "N/A"),
                "features": comp.get("avFeatures", {}).get("items", []),
            }
    return {}

def display_features(info: Dict[str, Any]) -> None:
    """Print formatted AV feature information."""
    title = info.get("title", "Unknown")
    entity_id = info.get("entity_id", "N/A")
    features = info.get("features", [])

    print(f"{Fore.BLUE}{'-'*60}{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}{'Title:':<15}{Fore.WHITE}{title}")
    print(f"{Fore.YELLOW}{'Entity ID:':<15}{Fore.WHITE}{entity_id}")
    print(f"{Fore.BLUE}{'-'*60}{Style.RESET_ALL}")

    if not features:
        print(f"{Fore.YELLOW}⚠ No AV features detected.{Style.RESET_ALL}")
        return

    for label, key, msg_ok, msg_fail in FEATURE_CHECKS:
        if key in features:
            print(f"{Fore.GREEN}{msg_ok}{Style.RESET_ALL}")
        elif msg_fail:
            print(f"{Fore.YELLOW}{msg_fail}{Style.RESET_ALL}")

    print(f"{Fore.BLUE}{'-'*60}{Style.RESET_ALL}")

def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(description="Hulu Feature Checker")
    parser.add_argument("-i", "--input", required=True, help="URL of the Hulu movie or show page")
    args = parser.parse_args()
    url = args.input

    print(f"\n{Fore.CYAN}{'='*60}")
    print(f"{Fore.CYAN}{'Hulu Feature Checker'.center(60)}")
    print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}\n")
    print(f"{Fore.MAGENTA}{'Checking URL:':<20}{Fore.WHITE}{url}{Style.RESET_ALL}\n")

    html = fetch_html(url)
    data = extract_json(html)
    av_info = get_av_features(data)

    if av_info:
        display_features(av_info)
    else:
        print(f"{Fore.RED}✗ This content may no longer be available on Hulu.{Style.RESET_ALL}")
        
if __name__ == "__main__":
    main()
