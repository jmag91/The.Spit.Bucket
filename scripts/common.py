"""Shared helpers. Standard library only, so the workflows need no installs."""
import datetime as dt
import json
import os
import re
import time
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
UA = "Mozilla/5.0 (compatible; the-spit-bucket/1.0; +https://github.com/%s)" % os.environ.get("GITHUB_REPOSITORY", "local/run")


def now_utc():
    return dt.datetime.now(dt.timezone.utc)


def parse_iso(s):
    """ISO 8601 -> aware UTC datetime. Accepts a trailing Z and a missing seconds field."""
    if not s:
        return None
    s = s.strip().replace("Z", "+00:00")
    try:
        d = dt.datetime.fromisoformat(s)
    except ValueError:
        d = dt.datetime.strptime(s[:16], "%Y-%m-%dT%H:%M")
    if d.tzinfo is None:
        d = d.replace(tzinfo=dt.timezone.utc)
    return d.astimezone(dt.timezone.utc)


def iso(d):
    return d.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def get(url, timeout=25, tries=2, accept="application/json"):
    """GET -> (status, body_bytes). Network errors raise after the retries.
    For offline tests, SB_FIXTURE_DIR/<hostname>.json is returned instead of calling out."""
    fx = os.environ.get("SB_FIXTURE_DIR")
    if fx:
        host = re.sub(r"^https?://", "", url).split("/")[0]
        p = Path(fx) / (host + ".json")
        if p.exists():
            return 200, p.read_bytes()
        return 404, b""
    last = None
    for attempt in range(tries):
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < tries - 1:
                time.sleep(2 * (attempt + 1))
                last = e
                continue
            return e.code, (e.read() if hasattr(e, "read") else b"")
        except Exception as e:
            last = e
            time.sleep(2 * (attempt + 1))
    raise last


def get_json(url, **kw):
    st, body = get(url, **kw)
    if st != 200:
        raise RuntimeError("HTTP %s from %s" % (st, url.split("?")[0]))
    return json.loads(body)


def load_json(path, default=None):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return default


def save_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=1, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)


def norm(s):
    """Lower-case, accent-free, punctuation-free name used for matching across sources."""
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = re.sub(r"[^a-z0-9 ]+", " ", s.replace("-", " "))
    return re.sub(r"\s+", " ", s).strip()


def last_name(s):
    p = norm(s).split()
    return p[-1] if p else ""


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", norm(s)).strip("-")


def bout_id(red, blue):
    return slug(last_name(red) + " vs " + last_name(blue))


def pair_key(a, b):
    return frozenset((norm(a), norm(b)))


def to_ml(v):
    """Parse an American moneyline from int/float/'-185'/'+150'/'EVEN'. None if unusable."""
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, str):
        t = v.strip().upper().replace("−", "-")
        if t in ("EVEN", "EV", "PK"):
            return 100
        m = re.fullmatch(r"([+-]?\d{2,5})(?:\.0+)?", t)
        if not m:
            return None
        v = int(m.group(1))
    try:
        v = int(round(float(v)))
    except Exception:
        return None
    if -100 < v < 100:
        return None
    return v


def ml_to_prob(ml):
    return 100.0 / (ml + 100.0) if ml > 0 else -ml / (-ml + 100.0)


def prob_to_ml(p):
    p = min(max(p, 0.01), 0.99)
    return int(round(-100 * p / (1 - p))) if p >= 0.5 else int(round(100 * (1 - p) / p))
