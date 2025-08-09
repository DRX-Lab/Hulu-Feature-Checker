import argparse
import json
import re
import requests
from colorama import Fore, Style, init

init(autoreset=True)

parser = argparse.ArgumentParser(description="Hulu Feature Checker")
parser.add_argument("-i", "--input", required=True, help="URL of the Hulu movie or show page")
args = parser.parse_args()

url = args.input

print(f"\n{Fore.CYAN}{'='*60}")
print(f"{Fore.CYAN}{'Hulu Feature Checker'.center(60)}")
print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}\n")

print(f"{Fore.MAGENTA}{'Checking URL:':<20}{Fore.WHITE}{url}{Style.RESET_ALL}\n")

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"

try:
    response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=10)
    response.raise_for_status()
    html = response.text
except requests.RequestException as e:
    print(f"{Fore.RED}✗ Failed to fetch page: {e}{Style.RESET_ALL}")
    exit(1)

# Buscar JSON incrustado
pattern = (
    r'<div id="modal"></div>\s*'
    r'<script id="__NEXT_DATA__" type="application/json">\s*(\{.*?\})\s*</script>'
)
match = re.search(pattern, html, re.DOTALL)
if not match:
    print(f"{Fore.RED}✗ Could not locate embedded JSON data in HTML.{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}⚠ This content is possibly no longer available on Hulu.{Style.RESET_ALL}")
    exit(1)

json_text = match.group(1)
try:
    data = json.loads(json_text)
except json.JSONDecodeError as e:
    print(f"{Fore.RED}✗ Failed to parse JSON data: {e}{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}⚠ This content is possibly no longer available on Hulu.{Style.RESET_ALL}")
    exit(1)

components = data.get("props", {}).get("pageProps", {}).get("layout", {}).get("components", [])

found = False
for comp in components:
    if comp.get("type") == "detailentity_masthead":
        found = True
        title = comp.get("title", "Unknown Title")
        entity_id = comp.get("entityId", "N/A")
        av_features = comp.get("avFeatures", {})
        features = av_features.get("items", [])

        print(f"{Fore.BLUE}{'-'*60}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}{'Title:':<15}{Fore.WHITE}{title}")
        print(f"{Fore.YELLOW}{'Entity ID:':<15}{Fore.WHITE}{entity_id}")
        print(f"{Fore.BLUE}{'-'*60}{Style.RESET_ALL}")

        if not features:
            print(f"{Fore.YELLOW}⚠ No AV features detected.{Style.RESET_ALL}")
            break

        feature_list = [
            ("HDR", "hdr", "✓ Dolby Vision & HDR10+", "⚠ No HDR"),
            ("UHD", "uhd", "✓ UHD (SDR)", "⚠ No UHD (SDR)"),
            ("HD", "hd", "✓ HD", "⚠ No HD (SDR)"),
            ("5.1 Audio", "5.1", "✓ 5.1 Surround", "⚠ Stereo Only"),
            ("Audio Desc.", "da", "✓ Audio Description", ""),
        ]

        for label, key, msg_ok, msg_fail in feature_list:
            if key in features:
                print(f"{Fore.GREEN}{msg_ok}{Style.RESET_ALL}")
            else:
                if msg_fail:
                    print(f"{Fore.YELLOW}{msg_fail}{Style.RESET_ALL}")

        print(f"{Fore.BLUE}{'-'*60}{Style.RESET_ALL}")
        break

if not found:
    print(f"{Fore.RED}✗ This content is no longer available on Hulu.{Style.RESET_ALL}")