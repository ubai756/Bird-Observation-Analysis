"""
Downloads one photo per species in the cleaned bird dataset, using Wikipedia's
public REST API. Run this ONCE on a machine with internet access (this needs
real internet access, so run it on your own computer or as a setup step when
deploying the Streamlit app - it will not run inside Claude's sandbox).

Usage:
    pip install requests pandas
    python download_species_photos.py

Reads:  species_list.csv        (Common_Name, Scientific_Name)
Writes: images/<slug>.jpg       (one photo per species that has one)
        image_manifest.csv      (species -> local file path, or blank if none found)
"""

import pandas as pd
import requests
import re
import time
import os

OUTPUT_DIR = "images"
MANIFEST_FILE = "image_manifest.csv"
HEADERS = {
    "User-Agent": "BirdDashboardProject/1.0 (student project; contact: ubaisnip756@gmail.com) requests/2.x"
}


def slugify(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def fetch_thumbnail_url(query_name):
    """Try Wikipedia's summary API for a given name, return (thumbnail_url, reason)."""
    api_url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{query_name.replace(' ', '_')}"
    for attempt in range(3):
        try:
            resp = requests.get(api_url, headers=HEADERS, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                thumb = data.get("thumbnail", {}).get("source")
                if thumb:
                    thumb = re.sub(r"/\d+px-", "/500px-", thumb)
                    return thumb, "ok"
                return None, "no-thumbnail-in-summary"
            elif resp.status_code == 429:
                wait = 3 * (attempt + 1)
                time.sleep(wait)
                continue
            elif resp.status_code == 404:
                return None, "page-not-found"
            else:
                return None, f"http-{resp.status_code}"
        except requests.RequestException as e:
            return None, f"request-error:{type(e).__name__}"
    return None, "gave-up-after-retries"


IMAGE_HEADERS = {
    "User-Agent": HEADERS["User-Agent"],
    "Referer": "https://en.wikipedia.org/",
}


def download_image(url, dest_path):
    try:
        resp = requests.get(url, headers=IMAGE_HEADERS, timeout=15)
        if resp.status_code == 200 and len(resp.content) > 1000:
            with open(dest_path, "wb") as f:
                f.write(resp.content)
            return True, "ok"
        return False, f"http-{resp.status_code}-len-{len(resp.content)}"
    except requests.RequestException as e:
        return False, f"request-error:{type(e).__name__}"


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    species = pd.read_csv("species_list.csv")

    manifest_rows = []
    found_count = 0

    for i, row in species.iterrows():
        common = row["Common_Name"]
        sci = row["Scientific_Name"]
        slug = slugify(common)
        dest = os.path.join(OUTPUT_DIR, f"{slug}.jpg")

        print(f"[{i+1}/{len(species)}] {common} ({sci})...", end=" ")

        # Try scientific name first (more precise), fall back to common name
        thumb_url, reason = fetch_thumbnail_url(sci)
        if not thumb_url:
            thumb_url, reason2 = fetch_thumbnail_url(common)
            reason = f"{reason} / {reason2}"

        if thumb_url:
            ok, dl_reason = download_image(thumb_url, dest)
            if ok:
                print("found")
                manifest_rows.append({"Common_Name": common, "Scientific_Name": sci,
                                       "Slug": slug, "Image_Path": dest})
                found_count += 1
            else:
                print(f"lookup OK but download failed [{dl_reason}]")
                manifest_rows.append({"Common_Name": common, "Scientific_Name": sci,
                                       "Slug": slug, "Image_Path": ""})
        else:
            print(f"no photo found [{reason}]")
            manifest_rows.append({"Common_Name": common, "Scientific_Name": sci,
                                   "Slug": slug, "Image_Path": ""})

        time.sleep(1.0)  # be polite to Wikipedia's API and avoid rate limiting

    manifest = pd.DataFrame(manifest_rows)
    manifest.to_csv(MANIFEST_FILE, index=False)

    print()
    print(f"Done: {found_count}/{len(species)} species photos downloaded")
    print(f"Manifest saved to {MANIFEST_FILE}")
    missing = manifest[manifest["Image_Path"] == ""]
    if len(missing):
        print(f"\n{len(missing)} species with no photo found (will need a placeholder):")
        for name in missing["Common_Name"]:
            print(f"  - {name}")


if __name__ == "__main__":
    main()
