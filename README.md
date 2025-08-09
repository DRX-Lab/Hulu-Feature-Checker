# Hulu Feature Checker

Simple script to check video and audio features on Hulu content pages.  
It verifies if a Hulu movie or show supports:

- HDR (Dolby Vision & HDR10+)  
- UHD (SDR)  
- HD (SDR)  
- 5.1 Surround Audio  
- Audio Description

---

## Requirements

- Python 3.x  
- `requests` library  
- `colorama` library

Install dependencies with:

```bash
pip install requests colorama
````

---

## Usage

Run the script with the URL of the Hulu movie or show page:

```bash
python main.py -i https://www.hulu.com/movie/happiest-season-8bd1884d-b39d-4dc7-9c44-29f07de2f1ef
```

or

```bash
python main.py -i https://www.hulu.com/series/dopesick-227de06a-d3d4-42e0-9df1-bb5495e1738d
```

Example output:

```
============================================================
                   Hulu Feature Checker                    
============================================================

Checking URL: https://www.hulu.com/movie/happiest-season-8bd1884d-b39d-4dc7-9c44-29f07de2f1ef

------------------------------------------------------------
Title:         Dopesick
Entity ID:     xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
------------------------------------------------------------
✓ Dolby Vision & HDR10+
✓ UHD (SDR)
✓ HD
✓ 5.1 Surround
✓ Audio Description
------------------------------------------------------------
```

---

## Notes

* If the script cannot find the content or its features, it will notify you accordingly.
* This script depends on Hulu’s current page structure and JSON data; changes on Hulu’s side might break the script.

---
