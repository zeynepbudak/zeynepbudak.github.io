"""Create the blog posts of the site from Medium.

    python scripts/medium_import.py            # build the posts from the saved data
    python scripts/medium_import.py FEED       # first add new posts from the Medium RSS feed

FEED is a URL (https://zeynepbudakyilmaz.medium.com/feed) or a saved feed file.
New posts are added to data/posts.json and their full text is saved in
data/medium/<id>.html, so a post stays on the site after it leaves the feed
(the feed only lists the 10 newest posts).
You can edit data/posts.json by hand, for example to change a summary or the categories.
"""
import html as htmllib, json, re, sys, unicodedata, urllib.request, xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data/posts.json"
FULL = ROOT / "data/medium"
CAT_TR = {"career": "kariyer", "statistics": "istatistik", "lesson notes": "ders notları",
          "finance": "finans", "time series": "zaman serisi", "personal growth": "kişisel gelişim",
          "machine learning": "makine öğrenmesi", "industry": "sektör", "data science": "veri bilimi",
          "analytics": "analitik"}
TEXT = {
    "en": {"note": "This post was first published on Medium.", "read": "Read on Medium",
           "lang": {"TR": "Written in Turkish.", "EN": ""}},
    "tr": {"note": "Bu yazı ilk olarak Medium'da yayımlandı.", "read": "Medium'da oku",
           "lang": {"TR": "", "EN": "Yazı İngilizcedir."}},
}


def slugify(title):
    s = title.lower().replace("ı", "i")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:70].strip("-")


def summary(content):
    """First paragraph of the post as plain text, at most about 160 characters."""
    for par in re.findall(r"<p>(.*?)</p>", content, flags=re.S):
        text = htmllib.unescape(re.sub(r"<[^>]+>", "", par)).strip()
        if len(text) > 40:
            return text if len(text) <= 160 else text[:157].rsplit(" ", 1)[0] + "…"
    return ""


def update_from_feed(src, posts):
    """Save the full text of every post in the feed and add new posts to the list."""
    if src.startswith("http"):
        req = urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0 (site build; +https://zeynepbudak.github.io)"})
        raw = urllib.request.urlopen(req, timeout=30).read()
    else:
        raw = Path(src).read_bytes()
    ns = {"content": "http://purl.org/rss/1.0/modules/content/"}
    known = {p["id"]: p for p in posts}
    FULL.mkdir(parents=True, exist_ok=True)
    added = 0
    for item in ET.fromstring(raw).iter("item"):
        pid = item.findtext("guid", "").rsplit("/", 1)[-1]
        content = item.findtext("content:encoded", "", ns)
        content = re.sub(r'<img src="https://medium.com/_/stat[^>]*>', "", content)  # tracking pixel
        content = re.sub(r"^\s*<h3>.*?</h3>", "", content, count=1)                 # title is in the page header
        (FULL / f"{pid}.html").write_text(content, encoding="utf-8")
        if pid in known:
            continue
        title = item.findtext("title", "").strip()
        text = summary(content)
        turkish = len(re.findall(r"[çğıöşüÇĞİÖŞÜ]", title + content)) > 20
        posts.append({
            "slug": slugify(title), "id": pid, "title": title,
            "date": parsedate_to_datetime(item.findtext("pubDate")).strftime("%Y-%m-%d"),
            "lang": "TR" if turkish else "EN",
            "categories": [c.text.strip().replace("-", " ") for c in item.findall("category")][:3],
            "url": f"https://medium.com/p/{pid}", "en": text, "tr": text,
        })
        added += 1
    posts.sort(key=lambda p: p["date"], reverse=True)
    DATA.write_text(json.dumps(posts, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Feed read: {added} new post(s)")


def yaml_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def write_posts(posts):
    full = 0
    for site, t in TEXT.items():
        folder = ROOT / site / "blog/posts"
        folder.mkdir(parents=True, exist_ok=True)
        for p in posts:
            cats = ", ".join(yaml_str(CAT_TR.get(c, c) if site == "tr" else c) for c in p["categories"])
            head = (f"---\ntitle: {yaml_str(p['title'])}\ndate: {p['date']}\n"
                    f"description: {yaml_str(p[site])}\ncategories: [{cats}]\n"
                    f"canonical-url: {p['url']}\n---\n\n")
            box = (f'<div class="callout-zb">\n\n{t["note"]} {t["lang"][p["lang"]]}\n\n'
                   f'<a href="{p["url"]}">{t["read"]} →</a>\n\n</div>\n\n')
            body = box
            saved = FULL / f"{p['id']}.html"
            if saved.exists():
                body = box + "```{=html}\n" + saved.read_text(encoding="utf-8") + "\n```\n"
                full += site == "en"
            (folder / f"{p['slug']}.qmd").write_text(head + body, encoding="utf-8")
    print(f"{len(posts)} posts written, {full} with full text")


if __name__ == "__main__":
    posts = json.loads(DATA.read_text(encoding="utf-8"))
    if len(sys.argv) > 1 and sys.argv[1]:
        update_from_feed(sys.argv[1], posts)
    write_posts(posts)
