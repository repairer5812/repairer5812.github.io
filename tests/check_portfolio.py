"""Check built portfolio locally; --release also checks approved external migration."""
import argparse
import hashlib
import json
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
SITE = "https://repairer5812.github.io"
FORM = "https://docs.google.com/forms/d/e/1FAIpQLSfUPBREQQyVwoauQWz_iZjrmt7HWYfTQ-H3r6cyFnIx2NP4vQ/viewform"
PHOTO_HASH = "73ea1536419e367d8bc62dd0ee599bb37f2b4521c54656f915b89d0124ff054e"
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


def json_ld(page):
    return [json.loads(raw) for raw in
            re.findall(r'<script type="application/ld\+json">(.*?)</script>', page.text, re.S)]


def check_profile(pages, errors):
    """2026-12-25 경찬님이 알려 준 학력과 경력이 공개 화면에 있고, 빼라고 한 곳은 없다."""
    about = pages["/about/"].text
    for word in ("알파코", "AX혁신실", "뉴저지", "한영외국어고등학교", "정신여자고등학교", "헤이븐기독학교",
                 "광성드림학교", "정보교사", "수학교육과", "한양사이버대학교", "컴퓨터공학과", "석사과정"):
        check(word in about, f"8 /about/: missing {word}", errors)
    training = pages.get("/training/")
    check(training is not None, "8 missing /training/", errors)
    if training:
        for word in ("효청보건고등학교", "광주여자대학교", "디지털새싹"):
            check(word in training.text, f"8 /training/: missing {word}", errors)
        check("—" not in training.text and " · " not in training.text, "8 /training/: copy punctuation", errors)
    # 공개하지 않기로 한 표현은 저장소 밖 목록(tests/private_terms.txt, 한 줄에 정규식 하나)에서 읽는다.
    # 블로그 글은 쓴 날의 기록이라 고치지 않으므로 뺀다.
    terms_file = Path(__file__).with_name("private_terms.txt")
    terms = [t for t in terms_file.read_text(encoding="utf-8").splitlines() if t] if terms_file.is_file() else []
    if not terms:
        print("8 private terms: skipped (no local list)")
    texts = {route: page.text for route, page in pages.items() if not route.startswith("/blog/")}
    texts["llms.txt"] = (DIST / "llms.txt").read_text() if (DIST / "llms.txt").is_file() else ""
    for route, text in texts.items():
        for term in terms:
            check(not re.search(term, text, re.I), f"8 private term {route}", errors)
    for route, page in pages.items():
        for name, attrs in page.tags:
            if name == "img" and route in ("/", "/about/", "/training/"):
                check(bool(attrs.get("alt")) and "width" in attrs and "height" in attrs,
                      f"8 img alt/size {route} {attrs.get('src')}", errors)


def check_discovery(pages, errors):
    """검색 엔진(SEO)과 생성형 AI 검색(GEO)이 읽는 파일과 구조화 데이터."""
    for route in ("/", "/about/", "/training/"):
        if route not in pages:
            continue
        graph = [node for block in json_ld(pages[route]) for node in block.get("@graph", [block])]
        types = {node.get("@type") for node in graph}
        check("Person" in types and "WebSite" in types, f"9 {route}: Person/WebSite JSON-LD {types}", errors)
        metas = {a.get("name") or a.get("property"): a.get("content") for t, a in pages[route].tags if t == "meta"}
        check(metas.get("twitter:card") == "summary_large_image", f"9 {route}: twitter card", errors)
        image = metas.get("og:image", "")
        check(image.startswith(SITE) and resolve_file(urlsplit(image).path).is_file(), f"9 {route}: og:image", errors)
    files = {name: DIST / name for name in ("robots.txt", "sitemap.xml", "llms.txt")}
    for name, path in files.items():
        check(path.is_file(), f"9 absent {name}", errors)
    if not all(path.is_file() for path in files.values()):
        return
    check(f"Sitemap: {SITE}/sitemap.xml" in files["robots.txt"].read_text(), "9 robots sitemap", errors)
    listed = {unquote(urlsplit(u).path) for u in re.findall(r"<loc>([^<]+)</loc>", files["sitemap.xml"].read_text())}
    expected = {r for r in pages if not r.startswith("/수업/")}
    check(listed == expected, f"9 sitemap differs {listed ^ expected}", errors)
    llms = files["llms.txt"].read_text()
    check(llms.startswith("# ") and "\n> " in llms, "9 llms.txt format", errors)
    for word in ("알파코", "정보교사", "효청보건고등학교", "/training/"):
        check(word in llms, f"9 llms.txt missing {word}", errors)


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
    check_profile(pages, errors)
    check_discovery(pages, errors)
    for path in ("/blog/", "/공부/", "/about/", "/training/", "/자료/", "/수업/"):
        check(path in pages, f"3 missing route {path}", errors)
    for path in ("/blog", "/공부", "/about", "/자료"):
        check(any(h.rstrip("/") == path for h in home.attrs("a", "href")), f"3 integrated link {path}", errors)
    check(re.search(r'<nav[^>]*>.*?href="https://repairer5812.github.io/ai-study-hub/"[^>]*>공부</a>.*?</nav>', home.text, re.S), "3 study menu follows approved AI Study Hub destination", errors)
    for route, anchors in {"/": ("top", "about", "work"), "/about/": ("interests", "skills", "projects")}.items():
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
