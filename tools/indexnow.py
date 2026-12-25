"""라이브 사이트맵의 주소를 IndexNow(Bing, 네이버 등)에 알린다. 배포가 끝난 뒤 실행: python3 tools/indexnow.py [--send]

열쇠는 public/<32자리 16진수>.txt 이고, 규격상 공개되는 값이라 비밀이 아니다.
"""
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

HOST = "repairer5812.github.io"
SITE = f"https://{HOST}"
ENDPOINTS = ("https://api.indexnow.org/indexnow", "https://searchadvisor.naver.com/indexnow")


def fetch(url):
    with urllib.request.urlopen(url, timeout=15) as response:
        return response.read().decode()


def main(send):
    public = Path(__file__).resolve().parents[1] / "public"
    key = next(p.stem for p in public.glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}", p.stem))
    if fetch(f"{SITE}/{key}.txt").strip() != key:
        raise SystemExit("열쇠 파일이 아직 라이브에 없습니다")
    urls = re.findall(r"<loc>([^<]+)</loc>", fetch(f"{SITE}/sitemap.xml"))
    print(f"{len(urls)} urls")
    if not send:
        return
    body = json.dumps({"host": HOST, "key": key, "keyLocation": f"{SITE}/{key}.txt", "urlList": urls}).encode()
    for endpoint in ENDPOINTS:
        request = urllib.request.Request(endpoint, body, {"Content-Type": "application/json; charset=utf-8"})
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                print(endpoint, response.status)
        except urllib.error.HTTPError as error:
            print(endpoint, error.code, error.read()[:300].decode(errors="replace"))


if __name__ == "__main__":
    main("--send" in sys.argv[1:])
