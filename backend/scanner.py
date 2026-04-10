import re
from typing import Any, Dict, List
from backend.rules import CONTENT_RULES, FILENAME_RULES, URL_RULES, MIME_RULES, SEVERITY_ORDER


def _safe_lower(value: str | None) -> str:
    return (value or "").strip().lower()


def _max_severity(current: str, new: str) -> str:
    if SEVERITY_ORDER.get(new, 0) > SEVERITY_ORDER.get(current, 0):
        return new
    return current


def _cap_score(score: int) -> int:
    return max(0, min(score, 100))


def _score_to_level(score: int) -> str:
    if score >= 70:
        return "HIGH"
    if score >= 35:
        return "MEDIUM"
    return "LOW"


def scan_text_content(content: str) -> Dict[str, Any]:
    findings: List[Dict[str, Any]] = []
    total_score = 0
    overall = "LOW"

    for rule in CONTENT_RULES:
        matches = []
        for pattern in rule["patterns"]:
            found = re.findall(pattern, content, flags=re.IGNORECASE)
            matches.extend(found)

        if matches:
            finding = {
                "type": "content",
                "name": rule["name"],
                "severity": rule["severity"],
                "score": rule["score"],
                "match_count": len(matches)
            }
            findings.append(finding)
            total_score += rule["score"]
            overall = _max_severity(overall, rule["severity"])

    total_score = _cap_score(total_score)

    return {
        "score": total_score,
        "level": _score_to_level(total_score),
        "highest_severity": overall,
        "findings": findings
    }


def scan_filename(filename: str) -> Dict[str, Any]:
    findings: List[Dict[str, Any]] = []
    total_score = 0
    overall = "LOW"

    lower_name = _safe_lower(filename)

    for rule in FILENAME_RULES:
        for ext in rule["extensions"]:
            if lower_name.endswith(ext):
                finding = {
                    "type": "filename",
                    "name": rule["name"],
                    "severity": rule["severity"],
                    "score": rule["score"],
                    "match": ext
                }
                findings.append(finding)
                total_score += rule["score"]
                overall = _max_severity(overall, rule["severity"])
                break

    total_score = _cap_score(total_score)

    return {
        "score": total_score,
        "level": _score_to_level(total_score),
        "highest_severity": overall,
        "findings": findings
    }


def scan_url(source_url: str) -> Dict[str, Any]:
    findings: List[Dict[str, Any]] = []
    total_score = 0
    overall = "LOW"

    lower_url = _safe_lower(source_url)

    for rule in URL_RULES:
        matched_terms = []
        for pattern in rule["patterns"]:
            if re.search(pattern, lower_url, flags=re.IGNORECASE):
                matched_terms.append(pattern)

        if matched_terms:
            finding = {
                "type": "url",
                "name": rule["name"],
                "severity": rule["severity"],
                "score": rule["score"],
                "matched_terms": matched_terms
            }
            findings.append(finding)
            total_score += rule["score"]
            overall = _max_severity(overall, rule["severity"])

    total_score = _cap_score(total_score)

    return {
        "score": total_score,
        "level": _score_to_level(total_score),
        "highest_severity": overall,
        "findings": findings
    }


def scan_mime(mime: str) -> Dict[str, Any]:
    findings: List[Dict[str, Any]] = []
    total_score = 0
    overall = "LOW"

    lower_mime = _safe_lower(mime)

    for rule in MIME_RULES:
        matched_terms = []
        for pattern in rule["patterns"]:
            if re.search(pattern, lower_mime, flags=re.IGNORECASE):
                matched_terms.append(pattern)

        if matched_terms:
            finding = {
                "type": "mime",
                "name": rule["name"],
                "severity": rule["severity"],
                "score": rule["score"],
                "matched_terms": matched_terms
            }
            findings.append(finding)
            total_score += rule["score"]
            overall = _max_severity(overall, rule["severity"])

    total_score = _cap_score(total_score)

    return {
        "score": total_score,
        "level": _score_to_level(total_score),
        "highest_severity": overall,
        "findings": findings
    }


def scan_file_size(file_size: int) -> Dict[str, Any]:
    findings: List[Dict[str, Any]] = []
    total_score = 0
    overall = "LOW"

    if file_size > 100_000_000:
        findings.append({
            "type": "size",
            "name": "Very large file",
            "severity": "MEDIUM",
            "score": 15,
            "bytes": file_size
        })
        total_score += 15
        overall = "MEDIUM"
    elif file_size > 25_000_000:
        findings.append({
            "type": "size",
            "name": "Large file",
            "severity": "LOW",
            "score": 5,
            "bytes": file_size
        })
        total_score += 5
        overall = "LOW"

    total_score = _cap_score(total_score)

    return {
        "score": total_score,
        "level": _score_to_level(total_score),
        "highest_severity": overall,
        "findings": findings
    }


def merge_scan_results(*results: Dict[str, Any]) -> Dict[str, Any]:
    total_score = 0
    highest = "LOW"
    findings: List[Dict[str, Any]] = []

    for result in results:
        total_score += result.get("score", 0)
        findings.extend(result.get("findings", []))
        highest = _max_severity(highest, result.get("highest_severity", "LOW"))

    total_score = _cap_score(total_score)

    return {
        "risk_score": total_score,
        "risk_level": _score_to_level(total_score),
        "highest_severity": highest,
        "findings": findings
    }


def analyze_content_input(filename: str, content: str) -> Dict[str, Any]:
    filename_result = scan_filename(filename)
    content_result = scan_text_content(content)
    return merge_scan_results(filename_result, content_result)


def analyze_download_input(filename: str, source_url: str, mime: str, file_size: int) -> Dict[str, Any]:
    filename_result = scan_filename(filename)
    url_result = scan_url(source_url)
    mime_result = scan_mime(mime)
    size_result = scan_file_size(file_size)

    return merge_scan_results(filename_result, url_result, mime_result, size_result)