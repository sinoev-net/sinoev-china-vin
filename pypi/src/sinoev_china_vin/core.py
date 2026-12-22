"""Pure Python offline China EV/NEV VIN decoding and ISO 3779 validation."""

from __future__ import annotations

import json
import re
import sys
import unicodedata
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlencode

from ._wmi_data import CHINA_WMI_CATALOG, H_PREFIX_WMIS, WMI_BY_CODE

SINOEV_PUBLIC_ORIGIN = "https://www.sinoev.net"
CHINA_L_VIN_PATTERN = re.compile(r"^L[A-HJ-NPR-Z0-9]{16}$")
STANDARD_VIN_PATTERN = re.compile(r"^[A-HJ-NPR-Z0-9]{17}$")

_CYRILLIC_TABLE = str.maketrans(
    {
        "А": "A",
        "В": "B",
        "С": "C",
        "Е": "E",
        "Н": "H",
        "К": "K",
        "М": "M",
        "О": "O",
        "Р": "P",
        "Т": "T",
        "Х": "X",
    }
)

_ALLOWED_VIN_CHARS = "0123456789ABCDEFGHJKLMNPRSTUVWXYZ"

_FORBIDDEN_MAP: Dict[str, Tuple[str, ...]] = {
    "O": ("0", "D"),
    "Q": ("0",),
    "I": ("1", "L", "7"),
}

_VIN_TRANSLITERATION: Dict[str, int] = {
    "A": 1, "B": 2, "C": 3, "D": 4, "E": 5, "F": 6, "G": 7, "H": 8,
    "J": 1, "K": 2, "L": 3, "M": 4, "N": 5, "P": 7, "R": 9,
    "S": 2, "T": 3, "U": 4, "V": 5, "W": 6, "X": 7, "Y": 8, "Z": 9,
}

_VIN_CHECK_WEIGHTS = (8, 7, 6, 5, 4, 3, 2, 10, 0, 9, 8, 7, 6, 5, 4, 3, 2)

_CONFUSION_PAIRS: Tuple[Tuple[str, str, int], ...] = (
    ("Z", "7", 10), ("Z", "2", 10), ("S", "5", 10), ("B", "8", 10), ("G", "6", 10), ("D", "0", 10),
    ("U", "V", 9), ("C", "G", 9), ("1", "7", 9),
    ("1", "L", 8), ("1", "J", 8), ("E", "F", 8), ("P", "R", 8), ("M", "N", 8), ("X", "Y", 8),
    ("V", "Y", 8), ("T", "7", 8), ("3", "8", 8), ("4", "A", 8),
    ("0", "8", 7), ("N", "H", 7), ("6", "8", 7), ("5", "6", 7),
)

_PAIR_SCORES: Dict[str, int] = {}
for _a, _b, _score in _CONFUSION_PAIRS:
    _PAIR_SCORES[_a + _b] = _score
    _PAIR_SCORES[_b + _a] = _score

_RECENT_YEARS = set("HJKLMNPRSTV")

_MODEL_YEAR_CODES: Dict[str, int] = {
    "A": 2010, "B": 2011, "C": 2012, "D": 2013, "E": 2014, "F": 2015, "G": 2016, "H": 2017,
    "J": 2018, "K": 2019, "L": 2020, "M": 2021, "N": 2022, "P": 2023, "R": 2024, "S": 2025,
    "T": 2026, "V": 2027, "W": 2028, "X": 2029, "Y": 2030,
    "1": 2001, "2": 2002, "3": 2003, "4": 2004, "5": 2005,
    "6": 2006, "7": 2007, "8": 2008, "9": 2009,
}

_STRIP_RE = re.compile(r"[\s\u200B-\u200D\uFEFF\-·•_:/]+")
_SAMPLE_TEST_RE = re.compile(r"^LTEST[A-HJ-NPR-Z0-9]{12}$")
_SAMPLE_NUM_RE = re.compile(r"^LSAMPLE08[LMS]0(?:XXXXXX|000001|000002|000003)$")
_L_BROAD_RE = re.compile(r"^L[A-Z0-9]{16}$")
_ALNUM_17_RE = re.compile(r"^[A-Z0-9]{17}$")
_EXTRACT_RE = re.compile(r"(?<![A-Z0-9])[LH][A-Z0-9]{16}(?![A-Z0-9])")


def normalize_vin(raw: str) -> str:
    """Normalize whitespace, separators, casing, and Cyrillic homoglyphs."""
    text = unicodedata.normalize("NFKC", str(raw or ""))
    stripped = _STRIP_RE.sub("", text).upper()
    return stripped.translate(_CYRILLIC_TABLE)


def is_sample_vin(vin: str) -> bool:
    """Return True if the VIN matches a test or sample placeholder pattern."""
    n = normalize_vin(vin)
    return bool(
        n.startswith("MOCK:") or _SAMPLE_TEST_RE.match(n) or _SAMPLE_NUM_RE.match(n)
    )


def vin_check_digit(vin: str) -> Optional[str]:
    """Compute ISO 3779 check digit (position 9) for a 17-character VIN."""
    n = normalize_vin(vin)
    if not STANDARD_VIN_PATTERN.match(n):
        return None
    total = 0
    for i, ch in enumerate(n):
        if "0" <= ch <= "9":
            val = ord(ch) - 48
        else:
            val_opt = _VIN_TRANSLITERATION.get(ch)
            if val_opt is None:
                return None
            val = val_opt
        total += val * _VIN_CHECK_WEIGHTS[i]
    rem = total % 11
    return "X" if rem == 10 else str(rem)


def is_valid_vin_check_digit(vin: str) -> bool:
    """Check whether position 9 matches the ISO 3779 expected check digit."""
    expected = vin_check_digit(vin)
    return expected is not None and normalize_vin(vin)[8] == expected


def decode_model_year(char: Optional[str]) -> Optional[int]:
    """Decode standard VIN model year character (position 10)."""
    if not char:
        return None
    return _MODEL_YEAR_CODES.get(char.upper())


def _sanitize_utm(value: Optional[str], fallback: str) -> str:
    cleaned = re.sub(r"[^a-z0-9_-]", "_", (value or "").strip().lower())
    return cleaned or fallback


def build_sinoev_vin_url(
    vin: Optional[str] = None,
    path: str = "/vin",
    utm_source: str = "pypi_sdk",
    utm_medium: str = "sdk",
    utm_campaign: str = "sinoev_china_vin",
    utm_content: Optional[str] = None,
) -> str:
    """Build a canonical locale-free SinoEV VIN lookup URL with UTM attribution."""
    clean_path = path.strip() or "/vin"
    if not clean_path.startswith("/"):
        clean_path = f"/{clean_path}"
    params: List[Tuple[str, str]] = []
    if vin:
        clean_vin = normalize_vin(vin)
        if clean_vin:
            params.append(("vin", clean_vin))
    params.append(("utm_source", _sanitize_utm(utm_source, "pypi_sdk")))
    params.append(("utm_medium", _sanitize_utm(utm_medium, "sdk")))
    params.append(("utm_campaign", _sanitize_utm(utm_campaign, "sinoev_china_vin")))
    if utm_content:
        params.append(("utm_content", _sanitize_utm(utm_content, "lookup")))
    return f"{SINOEV_PUBLIC_ORIGIN}{clean_path}?{urlencode(params)}"


def suggest_vin_fixes(raw: str, max_items: int = 2) -> List[Dict[str, Any]]:
    """Suggest high-probability single-edit or swap repairs validated by ISO 3779."""
    vin = normalize_vin(raw)
    if len(vin) != 17 or is_sample_vin(vin):
        return []

    if any(c in "IOQ" for c in vin) and _L_BROAD_RE.match(vin):
        positions = [i for i, c in enumerate(vin) if c in ("I", "O", "Q")]
        if not positions or len(positions) > 4:
            return []
        base = list(vin)
        for idx in positions:
            base[idx] = _FORBIDDEN_MAP[vin[idx]][0]

        candidates: Dict[str, Dict[str, Any]] = {}

        def add_cand(candidate: str, base_score: int) -> None:
            if not CHINA_L_VIN_PATTERN.match(candidate):
                return
            edits = [
                {"index": i, "from": vin[i], "to": candidate[i], "kind": "replace"}
                for i in range(17)
                if candidate[i] != vin[i]
            ]
            if not edits:
                return
            score = base_score + 10 if is_valid_vin_check_digit(candidate) else base_score
            prev = candidates.get(candidate)
            if prev is None or prev["score"] < score:
                candidates[candidate] = {"vin": candidate, "edits": edits, "score": score}

        add_cand("".join(base), 6)
        for idx in positions:
            for alt in _FORBIDDEN_MAP.get(vin[idx], ()):
                if idx >= 11 and not alt.isdigit():
                    continue
                if idx == 8 and alt not in "0123456789X":
                    continue
                copy = list(base)
                copy[idx] = alt
                cand = "".join(copy)
                if is_valid_vin_check_digit(cand):
                    add_cand(cand, 9)
        return sorted(candidates.values(), key=lambda x: x["score"], reverse=True)[:max_items]

    if not CHINA_L_VIN_PATTERN.match(vin) or is_valid_vin_check_digit(vin):
        return []

    wmi_known = vin[:3] in WMI_BY_CODE
    candidates = {}

    def record(candidate: str, edits: List[Dict[str, Any]], score: int) -> None:
        if not CHINA_L_VIN_PATTERN.match(candidate) or not is_valid_vin_check_digit(candidate):
            return
        prev = candidates.get(candidate)
        if prev is None or prev["score"] < score:
            candidates[candidate] = {"vin": candidate, "edits": edits, "score": score}

    for i in range(1, 17):
        if i in (1, 2) and wmi_known:
            continue
        src = vin[i]
        for dst in _ALLOWED_VIN_CHARS:
            if dst == src:
                continue
            if i == 8 and dst not in "0123456789X":
                continue
            if i >= 11 and not dst.isdigit():
                continue
            ps = _PAIR_SCORES.get(src + dst, 0)
            if not ps:
                continue
            score = ps
            if i == 9:
                if src in _RECENT_YEARS and dst not in _RECENT_YEARS:
                    continue
                if src not in _RECENT_YEARS and dst in _RECENT_YEARS:
                    score += 3
            cand = vin[:i] + dst + vin[i + 1 :]
            if i in (1, 2) and cand[:3] in WMI_BY_CODE:
                score += 5
            if i == 8:
                score -= 2
            if score >= 8:
                record(cand, [{"index": i, "from": src, "to": dst, "kind": "replace"}], score)

    for i in range(1, 16):
        a, b = vin[i], vin[i + 1]
        if a == b or (wmi_known and i <= 2):
            continue
        if i >= 11 and not b.isdigit():
            continue
        if i + 1 >= 11 and not a.isdigit():
            continue
        cand = vin[:i] + b + a + vin[i + 2 :]
        if (i == 9 or i + 1 == 9) and vin[9] in _RECENT_YEARS and cand[9] not in _RECENT_YEARS:
            continue
        record(
            cand,
            [
                {"index": i, "from": a, "to": b, "kind": "swap"},
                {"index": i + 1, "from": b, "to": a, "kind": "swap"},
            ],
            8,
        )

    return sorted(candidates.values(), key=lambda x: x["score"], reverse=True)[:max_items]


def analyze_china_vin(raw: str) -> Dict[str, Any]:
    """Decode and validate a China-built EV or NEV VIN offline."""
    normalized = normalize_vin(raw)
    wmi_code = normalized[:3] if len(normalized) >= 3 else ""
    wmi_entry = WMI_BY_CODE.get(wmi_code) if wmi_code else None
    model_year = decode_model_year(normalized[9]) if len(normalized) >= 10 else None
    lookup_url = build_sinoev_vin_url(vin=normalized if len(normalized) == 17 else None)

    if not normalized:
        return {
            "normalized": normalized, "status": "empty", "wmi_code": wmi_code,
            "wmi_entry": None, "model_year": None, "check_digit_valid": False,
            "expected_check_digit": None, "actual_check_digit": None,
            "forbidden_chars": [], "suggestions": [], "can_run_live_check": False,
            "lookup_url": lookup_url,
        }

    forbidden_chars = list(dict.fromkeys(c for c in normalized if c in ("I", "O", "Q")))
    if len(normalized) == 17 and forbidden_chars:
        return {
            "normalized": normalized, "status": "forbidden_chars", "wmi_code": wmi_code,
            "wmi_entry": wmi_entry, "model_year": model_year, "check_digit_valid": False,
            "expected_check_digit": None, "actual_check_digit": normalized[8],
            "forbidden_chars": forbidden_chars, "suggestions": suggest_vin_fixes(normalized),
            "can_run_live_check": False, "lookup_url": lookup_url,
        }

    if len(normalized) != 17 or not _ALNUM_17_RE.match(normalized):
        return {
            "normalized": normalized, "status": "incomplete", "wmi_code": wmi_code,
            "wmi_entry": wmi_entry, "model_year": model_year, "check_digit_valid": False,
            "expected_check_digit": None, "actual_check_digit": None,
            "forbidden_chars": forbidden_chars, "suggestions": [],
            "can_run_live_check": False, "lookup_url": lookup_url,
        }

    if wmi_code in H_PREFIX_WMIS and STANDARD_VIN_PATTERN.match(normalized):
        return {
            "normalized": normalized, "status": "h_prefix", "wmi_code": wmi_code,
            "wmi_entry": wmi_entry, "model_year": model_year,
            "check_digit_valid": is_valid_vin_check_digit(normalized),
            "expected_check_digit": vin_check_digit(normalized),
            "actual_check_digit": normalized[8],
            "forbidden_chars": [], "suggestions": [], "can_run_live_check": False,
            "lookup_url": lookup_url,
        }

    if not CHINA_L_VIN_PATTERN.match(normalized) or is_sample_vin(normalized):
        return {
            "normalized": normalized, "status": "non_china", "wmi_code": wmi_code,
            "wmi_entry": wmi_entry, "model_year": model_year,
            "check_digit_valid": is_valid_vin_check_digit(normalized),
            "expected_check_digit": vin_check_digit(normalized),
            "actual_check_digit": normalized[8],
            "forbidden_chars": [], "suggestions": [], "can_run_live_check": False,
            "lookup_url": lookup_url,
        }

    expected = vin_check_digit(normalized)
    actual = normalized[8]
    valid_cd = expected is not None and actual == expected
    return {
        "normalized": normalized,
        "status": "valid_l" if valid_cd else "check_digit_warn_l",
        "wmi_code": wmi_code,
        "wmi_entry": wmi_entry,
        "model_year": model_year,
        "check_digit_valid": valid_cd,
        "expected_check_digit": expected,
        "actual_check_digit": actual,
        "forbidden_chars": [],
        "suggestions": [] if valid_cd else suggest_vin_fixes(normalized),
        "can_run_live_check": True,
        "lookup_url": lookup_url,
    }


def extract_china_vins_from_text(text: str, max_items: int = 8) -> List[Dict[str, Any]]:
    """Extract ranked China EV/NEV VIN candidates from free text."""
    if not text:
        return []
    pre_normalized = unicodedata.normalize("NFKC", text).translate(_CYRILLIC_TABLE).upper()
    seen = set()
    scored: List[Tuple[int, Dict[str, Any]]] = []

    for cand in _EXTRACT_RE.findall(pre_normalized):
        if cand in seen or is_sample_vin(cand):
            continue
        if cand.isdigit() or cand.isalpha():
            continue
        wmi = cand[:3]
        entry = WMI_BY_CODE.get(wmi)
        if cand[0] == "H":
            if wmi not in H_PREFIX_WMIS or not STANDARD_VIN_PATTERN.match(cand):
                continue
            seen.add(cand)
            scored.append(
                (
                    2,
                    {
                        "vin": cand,
                        "brand": entry["brand"] if entry else None,
                        "prefix_family": "H",
                        "model_year": decode_model_year(cand[9]),
                        "check_digit_valid": is_valid_vin_check_digit(cand),
                        "known_wmi": True,
                    },
                )
            )
            continue

        if not CHINA_L_VIN_PATTERN.match(cand):
            continue
        valid_cd = is_valid_vin_check_digit(cand)
        has_digit_serial = bool(re.search(r"\d{4}", cand[11:]))
        if not entry and not valid_cd and not has_digit_serial:
            continue
        seen.add(cand)
        rank = (4 if entry else 0) + (3 if valid_cd else 0) + (1 if has_digit_serial else 0)
        scored.append(
            (
                rank,
                {
                    "vin": cand,
                    "brand": entry["brand"] if entry else None,
                    "prefix_family": "L",
                    "model_year": decode_model_year(cand[9]),
                    "check_digit_valid": valid_cd,
                    "known_wmi": bool(entry),
                },
            )
        )

    scored.sort(key=lambda item: item[0], reverse=True)
    return [item[1] for item in scored[:max_items]]


def cli_main(argv: Optional[List[str]] = None) -> int:
    """CLI entrypoint for quick offline China VIN decoding."""
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or "--help" in args or "-h" in args:
        print("Usage: sinoev-vin <VIN> | --wmi-count")
        return 0
    if "--wmi-count" in args:
        print(json.dumps({"wmi_count": len(CHINA_WMI_CATALOG)}))
        return 0
    print(json.dumps(analyze_china_vin(args[0]), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(cli_main())
