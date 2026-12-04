#!/usr/bin/env python3
"""Download the photos listed in photos.json from Wikimedia Commons.

For each entry it asks the Commons API for an 800px thumbnail and the
author/license metadata, keeps only freely licensed files, saves the image to
img/<id>.jpg and writes img/credits.json, which the app uses for photo credits.
Runs in GitHub Actions (the build server has internet access).
"""
import html, json, os, re, sys, time, urllib.parse, urllib.request

API = "https://commons.wikimedia.org/w/api.php"
UA = "NetPlusStudy/1.0 (https://github.com/Slickhoz-bit/NetPlus; study app build)"
FREE = re.compile(r"(^cc|creative commons|public domain|^pd|cc0|gfdl|gnu free|free art|attribution|no restrictions)", re.I)

def get(url, binary=False):
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            return data if binary else json.loads(data)
        except Exception as e:  # retry politely
            if attempt == 3:
                raise
            time.sleep(2 + attempt * 3)

def plain(s):
    s = re.sub(r"<[^>]+>", "", s or "")
    return re.sub(r"\s+", " ", html.unescape(s)).strip()

def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    photos = json.load(open(os.path.join(root, "photos.json")))
    out_dir = os.path.join(root, "img")
    os.makedirs(out_dir, exist_ok=True)
    credits, problems = {}, []
    for p in photos:
        q = urllib.parse.urlencode({
            "action": "query", "format": "json", "formatversion": "2",
            "prop": "imageinfo", "iiprop": "url|extmetadata", "iiurlwidth": "800",
            "titles": "File:" + p["file"],
        })
        try:
            info = get(API + "?" + q)["query"]["pages"][0]
            ii = info["imageinfo"][0]
        except Exception as e:
            problems.append(f"{p['id']}: not found on Commons ({p['file']})")
            continue
        meta = ii.get("extmetadata", {})
        lic = plain(meta.get("LicenseShortName", {}).get("value", ""))
        if not lic or not FREE.search(lic) or meta.get("NonFree", {}).get("value") == "true":
            problems.append(f"{p['id']}: skipped, license '{lic}' is not clearly free")
            continue
        url = ii.get("thumburl") or ii["url"]
        dest = os.path.join(out_dir, p["id"] + ".jpg")
        with open(dest, "wb") as f:
            f.write(get(url, binary=True))
        credits[p["id"]] = {
            "caption": p["caption"],
            "author": plain(meta.get("Artist", {}).get("value", "")) or "Unknown author",
            "license": lic,
            "licenseUrl": plain(meta.get("LicenseUrl", {}).get("value", "")),
            "source": ii.get("descriptionurl", "https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(p["file"].replace(" ", "_"))),
            "w": ii.get("thumbwidth"), "h": ii.get("thumbheight"),
        }
        print(f"ok  {p['id']:10} {lic:20} {credits[p['id']]['author'][:50]}")
        time.sleep(0.5)
    with open(os.path.join(out_dir, "credits.json"), "w") as f:
        json.dump(credits, f, indent=1, ensure_ascii=False)
    for msg in problems:
        print("::warning::" + msg)
    print(f"{len(credits)} of {len(photos)} photos saved")
    if not credits:
        sys.exit("No photos could be fetched")

if __name__ == "__main__":
    main()
