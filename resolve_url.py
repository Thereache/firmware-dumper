#!/usr/bin/env python3
"""Resolve xmfirmwareupdater.com/go/... or dl.xmfirmwareupdater.com/#... links
to a direct Xiaomi mirror URL that responds with HTTP 200.

Any other URL is returned unchanged.
"""

import base64
import json
import sys
import urllib.error
import urllib.request


def _no_redirect_opener():
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None

    return urllib.request.build_opener(NoRedirect)


def _check_url(url: str, timeout: int = 15) -> bool:
    req = urllib.request.Request(
        url,
        method="HEAD",
        headers={"User-Agent": "Mozilla/5.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return 200 <= resp.status < 400
    except urllib.error.HTTPError as err:
        if err.code == 405:
            req_get = urllib.request.Request(
                url,
                method="GET",
                headers={"User-Agent": "Mozilla/5.0", "Range": "bytes=0-0"},
            )
            try:
                with urllib.request.urlopen(req_get, timeout=timeout) as resp:
                    return 200 <= resp.status < 400
            except Exception:
                return False
        return False
    except Exception:
        return False


def _decode_dl_fragment(url: str) -> dict:
    fragment = url.split("#", 1)[1].split(".", 1)[0]
    fragment += "=" * (-len(fragment) % 4)
    raw = base64.urlsafe_b64decode(fragment)
    return json.loads(raw.decode("utf-8"))


def resolve_url(url: str) -> tuple[str, dict | None]:
    url = url.strip()

    if "xmfirmwareupdater.com/go/" in url:
        opener = _no_redirect_opener()
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        try:
            with opener.open(req, timeout=15) as resp:
                location = resp.headers.get("Location", "")
        except urllib.error.HTTPError as err:
            location = err.headers.get("Location", "") if err.headers else ""
        if location:
            url = location

    if "dl.xmfirmwareupdater.com/#" in url:
        meta = _decode_dl_fragment(url)
        mirrors = meta.get("u") or []
        for mirror in mirrors:
            if _check_url(mirror):
                return mirror, meta
        if mirrors:
            return mirrors[0], meta
        raise RuntimeError("No mirror URLs found in xmfirmwareupdater payload.")

    return url, None


def main() -> int:
    if len(sys.argv) < 2 or not sys.argv[1].strip():
        print("Usage: resolve_url.py <url>", file=sys.stderr)
        return 2

    resolved, meta = resolve_url(sys.argv[1])
    if meta:
        size_gb = meta.get("s", 0) / (1024 ** 3)
        print(
            f"[info] Resolved {meta.get('n', '')} ({meta.get('c', '')}) "
            f"{meta.get('v', '')} | {meta.get('f', '')} ({size_gb:.2f} GB) "
            f"| MD5: {meta.get('m', 'n/a')}",
            file=sys.stderr,
        )
    print(resolved)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
