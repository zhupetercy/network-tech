import base64
import json
import os
import urllib.request

REPO = "zhupetercy/network-tech"
BRANCH = "main"
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "network-tech-pdfs")
HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "pdf-downloader",
}


def get_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    items = get_json(f"https://api.github.com/repos/{REPO}/contents?ref={BRANCH}")
    pdfs = [x for x in items if x.get("type") == "file" and x["name"].lower().endswith(".pdf")]
    print(f"Found {len(pdfs)} PDF files")

    for item in pdfs:
        name = item["name"]
        info = get_json(item["url"])
        content = info.get("content")
        if not content and info.get("git_url"):
            content = get_json(info["git_url"]).get("content")
        if not content:
            print(f"  [FAIL] {name}: no content returned")
            continue
        data = base64.b64decode(content)
        if data[:4] != b"%PDF":
            print(f"  [FAIL] {name}: content is not a PDF")
            continue
        path = os.path.join(OUT_DIR, name)
        with open(path, "wb") as f:
            f.write(data)
        print(f"  [OK] {name} ({len(data)} bytes)")

    print("Saved to:", OUT_DIR)


if __name__ == "__main__":
    main()
