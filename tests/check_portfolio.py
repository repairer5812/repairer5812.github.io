"""Check built portfolio locally; --release also checks approved external migration."""
import argparse
import hashlib
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
SITE = "https://repairer5812.github.io"
FORM = "https://docs.google.com/forms/d/e/1FAIpQLSfUPBREQQyVwoauQWz_iZjrmt7HWYfTQ-H3r6cyFnIx2NP4vQ/viewform"
PHOTO_HASH = "eb2bdf616a9c973d53d39aca102750149482104f3e7c3a0458ceca399fff2e14"
EXTERNAL_PROJECTS = {"ai-study-hub", "thesis-research", "linear-algebra-for-ai", "saessak-ai-agent-workshop"}
PROHIBITED = re.compile(r"forte" + r"labs|포르" + r"테", re.I)


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.text = path.read_text(encoding="utf-8")
        self.feed(self.text)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def attrs(self, tag, key):
        return [attrs[key] for name, attrs in self.tags if name == tag and key in attrs]


def check(condition, message, errors):
    if not condition:
        errors.append(message)


def resolve_file(path):
    target = DIST / unquote(path).lstrip("/")
    return target if target.is_file() else target / "index.html"


def status(url):
    return subprocess.run(["curl", "-L", "-sS", "--max-time", "20", "-o", "/dev/null",
                           "-w", "%{http_code} %{url_effective}", url],
                          capture_output=True, text=True).stdout


def run(args):
    errors = []
    pages = {"/" + str(p.relative_to(DIST)).removesuffix("index.html"): Page(p)
             for p in DIST.rglob("index.html")}
    home = pages["/"]
    about = pages["/about/"]
    for route, page in [("/", home), ("/about/", about)]:
        for word in ("AX 컨설팅", "AI 교육", "AI 강의", "수학 교사", "PM"):
            check(word in page.text, f"1/4 {route}: missing {word}", errors)
        check(FORM in page.attrs("a", "href"), f"1 {route}: missing inquiry", errors)
        check("/images/portrait.jpg" in page.attrs("img", "src"), f"1 {route}: missing portrait", errors)
        check(not re.search(r"2,906건|192편|270문항|64편", page.text), f"4 {route}: unverified promotional counts", errors)
        check("—" not in page.text and " · " not in page.text, f"4 {route}: copy punctuation", errors)
    photo = DIST / "images/portrait.jpg"
    check(photo.exists() and hashlib.sha256(photo.read_bytes()).hexdigest() == PHOTO_HASH,
          "1 public photo hash", errors)
    for project in EXTERNAL_PROJECTS - {"saessak-ai-agent-workshop"}:
        check(SITE + "/" + project + "/" in home.attrs("a","href"), f"3 missing public project {project}", errors)
    for path in DIST.rglob("*"):
        if path.is_file() and path.suffix in {".html", ".js", ".css", ".json", ".xml", ".svg"}:
            text = path.read_text(encoding="utf-8", errors="replace")
            check(not PROHIBITED.search(text), f"2 prohibited brand: {path.relative_to(DIST)}", errors)
            check(not re.search(r"tel:\+?\d|010[- ]?\d{4}[- ]?\d{4}", text, re.I),
                  f"4 phone number exposed: {path.relative_to(DIST)}", errors)
            other = set(re.findall(r"[A-Z0-9._%+-]+@gmail\.com", text, re.I)) - {"repairer5812@gmail.com"}
            check(not other, f"4 unexpected email {other}: {path.relative_to(DIST)}", errors)
    for route in ("/", "/about/"):
        check("mailto:repairer5812@gmail.com" in pages[route].text, f"4 public email missing on {route}", errors)
    for path in ("/blog/", "/공부/", "/about/", "/자료/", "/수업/"):
        check(path in pages, f"3 missing route {path}", errors)
    for path in ("/blog", "/공부", "/about", "/자료"):
        check(any(h.rstrip("/") == path for h in home.attrs("a", "href")), f"3 integrated link {path}", errors)
    check(re.search(r'<nav[^>]*>.*?href="https://repairer5812.github.io/ai-study-hub/"[^>]*>공부</a>.*?</nav>', home.text, re.S), "3 study menu follows approved AI Study Hub destination", errors)
    for route, anchors in {"/": ("top", "about", "work"), "/about/": ("interests", "skills", "thesis", "projects")}.items():
        ids = {a.get("id") for _, a in pages[route].tags}
        for anchor in anchors:
            check(anchor in ids, f"3 legacy anchor {route}#{anchor}", errors)
    links = set()
    external = set()
    for route, page in pages.items():
        if route.startswith("/수업/"):
            check("http-equiv=\"refresh\"" in page.text, f"3 redirect {route}", errors)
        else:
            check(bool(re.search(r"<title>[^<]+</title>", page.text)), f"7 title {route}", errors)
            check(any(t == "meta" and a.get("name") == "description" and a.get("content") for t,a in page.tags), f"7 description {route}", errors)
            check(any(t == "link" and a.get("rel") == "canonical" and unquote(a.get("href","")).rstrip("/") == SITE + route.rstrip("/") for t,a in page.tags), f"7 canonical {route}", errors)
            check(set(("/favicon.svg", "/favicon.ico", "/apple-touch-icon.png")) <= set(page.attrs("link","href")), f"7 icons {route}", errors)
            check(any(t == "link" and a.get("rel") == "mask-icon" for t,a in page.tags), f"7 mask icon {route}", errors)
        for href in page.attrs("a", "href") + page.attrs("img", "src"):
            url = urlsplit(urljoin(SITE + route, href))
            if url.scheme not in ("http", "https"):
                continue
            if url.netloc != urlsplit(SITE).netloc or url.path.strip("/").split("/")[0] in EXTERNAL_PROJECTS:
                external.add(url._replace(fragment="").geturl())
                continue
            links.add((url.path, url.fragment))
    for path, fragment in sorted(links):
        target = resolve_file(path)
        check(target.is_file(), f"3 broken local link {path}", errors)
        if target.is_file() and target.suffix == ".html" and fragment:
            check(unquote(fragment) in Page(target).attrs("a","name") + [a["id"] for _,a in Page(target).tags if "id" in a], f"3 broken anchor {path}#{fragment}", errors)
    for icon in ("favicon.ico", "favicon.svg", "apple-touch-icon.png"):
        check((DIST / icon).is_file(), f"7 absent file {icon}", errors)
    print(f"Static check: {len(pages)} pages, {len(links)} local links, {len(external)} external URLs")
    if args.external:
        for url in sorted(external):
            result = status(url)
            check(result.startswith(("200 ", "204 ")), f"3 external {url}: {result}", errors)
    if args.release:
        for origin in ("https://kyungchan-choi.vercel.app", "https://kc-public-profile.pages.dev"):
            for route in pages:
                url = origin + quote(route)
                redirect = subprocess.run(["curl", "-sS", "-I", "--max-time", "20", "-o", "/dev/null",
                                           "-w", "%{http_code} %{redirect_url}", url],
                                          capture_output=True, text=True).stdout
                check(redirect.startswith("301 ") and unquote(redirect[4:]) == SITE + route,
                      f"6 exact 301 {origin}{route}: {redirect}", errors)
                result = status(url)
                # Astro's static legacy redirects serve a 200 meta-refresh document.
                # curl follows only HTTP redirects, so the old path is retained here.
                check(result.startswith("200 " + SITE) and unquote(urlsplit(result.split(" ", 1)[-1]).path).rstrip("/") == route.rstrip("/"),
                      f"6 destination {origin}{route}: {result}", errors)
        hub = subprocess.run(["curl", "-fsSL", "https://kc-vercel-hub.vercel.app/"], capture_output=True,text=True).stdout
        check(bool(re.search(r'<h3 class="card-title"><a href="https://repairer5812.github.io/"[^>]*>[^<]*최경찬[^<]*</a></h3>', hub)),
              "7 Hub representative card migration", errors)
    else:
        print("6 and 7 Hub: pending separate publication approval (--release)")
    for error in errors:
        print("FAIL", error)
    print(f"{len(errors)} failures")
    return bool(errors)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--external", action="store_true")
    parser.add_argument("--release", action="store_true")
    raise SystemExit(run(parser.parse_args()))
