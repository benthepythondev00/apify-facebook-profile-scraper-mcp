#!/usr/bin/env python3
"""Zero-dependency MIT-licensed Python MCP stdio server for Facebook Profile & Page Scraper on Apify.

Actor URL: https://apify.com/benthepythondev/facebook-profile-scraper
Hosted MCP: https://mcp.apify.com/?actors=benthepythondev/facebook-profile-scraper
Endpoint: POST https://api.apify.com/v2/acts/benthepythondev~facebook-profile-scraper/run-sync-get-dataset-items
"""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable

SERVER_NAME = "apify-facebook-profile-scraper-mcp"
SERVER_VERSION = "1.0.0"
PROTOCOL_VERSION = "2025-06-18"
ACTOR_SLUG = "benthepythondev~facebook-profile-scraper"
ACTOR_URL = "https://apify.com/benthepythondev/facebook-profile-scraper"
HOSTED_MCP_URL = "https://mcp.apify.com/?actors=benthepythondev/facebook-profile-scraper"
APIFY_SYNC_URL = f"https://api.apify.com/v2/acts/{ACTOR_SLUG}/run-sync-get-dataset-items"

MAX_PROFILES = 50
PROFILE_TYPES = ("all", "page", "profile")
SORT_FIELDS = ("followers", "talkingAbout", "latestPostAt")

TOOL_ANNOTATIONS = {
    "readOnlyHint": True,
    "destructiveHint": False,
    "idempotentHint": True,
    "openWorldHint": True,
}

PROFILES_PROPERTY: dict[str, Any] = {
    "oneOf": [
        {"type": "string", "minLength": 1, "maxLength": 4000},
        {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": MAX_PROFILES},
    ],
    "default": ["https://www.facebook.com/zuck", "https://www.facebook.com/NASA"],
    "description": "Public Facebook profile or Page URLs, usernames, or numeric IDs (up to 50 per run).",
}

MAX_ITEMS_PROPERTY: dict[str, Any] = {
    "type": "integer",
    "minimum": 1,
    "maximum": MAX_PROFILES,
    "description": "Optional cap on saved profiles (1 to 50).",
}

MAX_CHARGE_PROPERTY: dict[str, Any] = {
    "type": "number",
    "minimum": 0.01,
    "maximum": 100,
    "description": "Optional Apify run spend cap in USD passed as query parameter maxTotalChargeUsd.",
}

TOOLS = [
    {
        "name": "get_facebook_profiles",
        "title": "Get Public Facebook Profiles & Pages (All 31 Fields)",
        "description": "Fetch full 31-field public Facebook profile and Page records via benthepythondev/facebook-profile-scraper on Apify without login or cookies.",
        "annotations": TOOL_ANNOTATIONS,
        "inputSchema": {
            "type": "object",
            "properties": {
                "profiles": PROFILES_PROPERTY,
                "maxItems": MAX_ITEMS_PROPERTY,
                "maxTotalChargeUsd": MAX_CHARGE_PROPERTY,
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "extract_facebook_page_contacts",
        "title": "Extract Published Facebook Page Contacts (Email, Phone, Address)",
        "description": "Extract published email, phone, address, external links, category, exact followers, verified status, and latest post date from public Facebook Pages and professional profiles.",
        "annotations": TOOL_ANNOTATIONS,
        "inputSchema": {
            "type": "object",
            "properties": {
                "profiles": PROFILES_PROPERTY,
                "requireEmail": {"type": "boolean", "default": False},
                "requirePhone": {"type": "boolean", "default": False},
                "requireAnyContact": {"type": "boolean", "default": False},
                "maxItems": MAX_ITEMS_PROPERTY,
                "maxTotalChargeUsd": MAX_CHARGE_PROPERTY,
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "analyze_facebook_audience",
        "title": "Analyze Facebook Audience & Posting Activity",
        "description": "Return flattened audience and activity metrics (exact followers, following, talkingAbout, wereHere, talkingAboutRatioPct, postsVisible, latestPostAt) sorted for benchmarking.",
        "annotations": TOOL_ANNOTATIONS,
        "inputSchema": {
            "type": "object",
            "properties": {
                "profiles": PROFILES_PROPERTY,
                "sortBy": {"type": "string", "enum": list(SORT_FIELDS), "default": "followers"},
                "maxItems": MAX_ITEMS_PROPERTY,
                "maxTotalChargeUsd": MAX_CHARGE_PROPERTY,
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "screen_facebook_leads",
        "title": "Screen & Rank Facebook Pages and Profiles",
        "description": "Filter public Facebook Pages and professional profiles by account type, minimum followers, verification badge, published email/phone, or category keyword.",
        "annotations": TOOL_ANNOTATIONS,
        "inputSchema": {
            "type": "object",
            "properties": {
                "profiles": PROFILES_PROPERTY,
                "profileType": {"type": "string", "enum": list(PROFILE_TYPES), "default": "all"},
                "minFollowers": {"type": "integer", "minimum": 0},
                "verifiedOnly": {"type": "boolean", "default": False},
                "hasEmail": {"type": "boolean", "default": False},
                "hasPhone": {"type": "boolean", "default": False},
                "categoryContains": {"type": "string", "default": ""},
                "sortBy": {"type": "string", "enum": list(SORT_FIELDS), "default": "followers"},
                "maxItems": MAX_ITEMS_PROPERTY,
                "maxTotalChargeUsd": MAX_CHARGE_PROPERTY,
            },
            "additionalProperties": False,
        },
    },
]


def normalize_profiles(raw: Any) -> list[str]:
    value = ["https://www.facebook.com/zuck", "https://www.facebook.com/NASA"] if raw is None else raw
    if isinstance(value, str):
        tokens = [t.strip() for t in re.split(r"[\r\n,;]+", value) if t.strip()]
    elif isinstance(value, list):
        tokens = [str(t).strip() for t in value if str(t).strip()]
    else:
        raise ValueError("profiles must be a string or a list of Facebook URLs, usernames, or numeric IDs")
    unique = list(dict.fromkeys(tokens))
    if not unique:
        raise ValueError("profiles must contain at least one Facebook URL, username, or numeric ID")
    if len(unique) > MAX_PROFILES:
        raise ValueError(f"profiles supports at most {MAX_PROFILES} entries per run")
    return unique


def build_actor_payload(args: dict[str, Any] | None = None) -> dict[str, Any]:
    args = args or {}
    payload: dict[str, Any] = {"profiles": normalize_profiles(args.get("profiles"))}
    max_items = args.get("maxItems")
    if max_items is not None and max_items != "":
        if isinstance(max_items, bool) or not isinstance(max_items, int) or max_items < 1 or max_items > MAX_PROFILES:
            raise ValueError(f"maxItems must be an integer between 1 and {MAX_PROFILES}")
        payload["maxItems"] = max_items
    return payload


def build_apify_url(max_total_charge_usd: Any = None) -> str:
    params = {"clean": "true", "format": "json"}
    if max_total_charge_usd is not None and max_total_charge_usd != "":
        cap = float(max_total_charge_usd)
        if cap < 0.01 or cap > 100:
            raise ValueError("maxTotalChargeUsd must be between 0.01 and 100")
        params["maxTotalChargeUsd"] = str(cap)
    return f"{APIFY_SYNC_URL}?{urllib.parse.urlencode(params)}"


def call_apify_actor(
    payload: dict[str, Any],
    *,
    token: str | None = None,
    max_total_charge_usd: Any = None,
    http_post: Callable[[str, dict[str, str], bytes], tuple[int, str]] | None = None,
) -> list[dict[str, Any]]:
    tok = (token if token is not None else os.environ.get("APIFY_TOKEN", "")).strip()
    if not tok:
        raise RuntimeError(
            "APIFY_TOKEN environment variable is required. Get a token at https://console.apify.com/settings/integrations"
        )
    url = build_apify_url(max_total_charge_usd)
    headers = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json", "Accept": "application/json"}
    body = json.dumps(payload).encode("utf-8")
    if http_post is not None:
        status, text = http_post(url, headers, body)
    else:
        req = urllib.request.Request(url, data=body, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                status, text = resp.status, resp.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            status, text = exc.code, exc.read().decode("utf-8", errors="replace")
    if status < 200 or status >= 300:
        raise RuntimeError(f"Apify API error HTTP {status}: {text[:300]}")
    parsed = json.loads(text)
    if not isinstance(parsed, list):
        raise RuntimeError("Unexpected Apify dataset response: expected JSON array")
    return [row for row in parsed if isinstance(row, dict) and (row.get("profileId") or row.get("url") or row.get("username"))]


def extract_contact_row(row: dict[str, Any]) -> dict[str, Any]:
    links = [x for x in (row.get("externalLinks") or []) if x]
    email = row.get("email") or None
    phone = row.get("phone") or None
    address = row.get("address") or None
    followers = row.get("followers") if isinstance(row.get("followers"), (int, float)) and not isinstance(row.get("followers"), bool) else None
    return {
        "profileId": row.get("profileId"),
        "pageId": row.get("pageId"),
        "username": row.get("username"),
        "name": row.get("name"),
        "url": row.get("url"),
        "profileType": row.get("profileType"),
        "category": row.get("category"),
        "verified": bool(row.get("verified")),
        "followers": int(followers) if followers is not None else None,
        "email": email,
        "phone": phone,
        "address": address,
        "primaryWebsite": links[0] if links else None,
        "externalLinks": links,
        "hasContact": bool(email or phone or links),
        "latestPostAt": row.get("latestPostAt"),
        "scrapedAt": row.get("scrapedAt"),
    }


def flatten_audience_row(row: dict[str, Any]) -> dict[str, Any]:
    followers = row.get("followers") if isinstance(row.get("followers"), (int, float)) and not isinstance(row.get("followers"), bool) else None
    following = row.get("following") if isinstance(row.get("following"), (int, float)) and not isinstance(row.get("following"), bool) else None
    talking = row.get("talkingAbout") if isinstance(row.get("talkingAbout"), (int, float)) and not isinstance(row.get("talkingAbout"), bool) else None
    were_here = row.get("wereHere") if isinstance(row.get("wereHere"), (int, float)) and not isinstance(row.get("wereHere"), bool) else None
    ratio = round((float(talking) / float(followers)) * 100, 2) if (followers and talking is not None) else None
    return {
        "profileId": row.get("profileId"),
        "username": row.get("username"),
        "name": row.get("name"),
        "url": row.get("url"),
        "profileType": row.get("profileType"),
        "category": row.get("category"),
        "verified": bool(row.get("verified")),
        "followers": int(followers) if followers is not None else None,
        "following": int(following) if following is not None else None,
        "talkingAbout": int(talking) if talking is not None else None,
        "talkingAboutRatioPct": ratio,
        "wereHere": int(were_here) if were_here is not None else None,
        "postsVisible": bool(row.get("postsVisible")),
        "latestPostAt": row.get("latestPostAt"),
        "latestPostUrl": row.get("latestPostUrl"),
        "scrapedAt": row.get("scrapedAt"),
    }


def _sort_rows(rows: list[dict[str, Any]], sort_by: str) -> list[dict[str, Any]]:
    if sort_by not in SORT_FIELDS:
        raise ValueError(f"sortBy must be one of: {', '.join(SORT_FIELDS)}")
    if sort_by == "latestPostAt":
        return sorted(rows, key=lambda item: (item.get("latestPostAt") is None, item.get("latestPostAt") or ""), reverse=False)
    return sorted(
        rows,
        key=lambda item: (1, 0.0) if item.get(sort_by) is None else (0, -float(item[sort_by])),
    )


def _sort_rows_desc(rows: list[dict[str, Any]], sort_by: str) -> list[dict[str, Any]]:
    if sort_by not in SORT_FIELDS:
        raise ValueError(f"sortBy must be one of: {', '.join(SORT_FIELDS)}")
    if sort_by == "latestPostAt":
        with_val = [r for r in rows if r.get("latestPostAt")]
        without_val = [r for r in rows if not r.get("latestPostAt")]
        with_val.sort(key=lambda r: str(r["latestPostAt"]), reverse=True)
        return with_val + without_val
    return _sort_rows(rows, sort_by)


def screen_leads(rows: list[dict[str, Any]], args: dict[str, Any] | None = None) -> dict[str, Any]:
    args = args or {}
    profile_type = str(args.get("profileType") or "all").strip().lower()
    if profile_type not in PROFILE_TYPES:
        raise ValueError(f"profileType must be one of: {', '.join(PROFILE_TYPES)}")
    min_followers = int(args["minFollowers"]) if args.get("minFollowers") is not None else None
    verified_only = bool(args.get("verifiedOnly"))
    has_email = bool(args.get("hasEmail"))
    has_phone = bool(args.get("hasPhone"))
    cat_query = str(args.get("categoryContains") or "").strip().lower()
    sort_by = str(args.get("sortBy") or "followers").strip()

    enriched = []
    for row in rows:
        item = extract_contact_row(row)
        item["talkingAbout"] = row.get("talkingAbout") if isinstance(row.get("talkingAbout"), (int, float)) else None
        item["bio"] = row.get("bio")
        item["currentCity"] = row.get("currentCity")
        item["accountType"] = row.get("accountType")
        enriched.append(item)

    matched = []
    for item in enriched:
        if profile_type != "all" and str(item.get("profileType") or "").lower() != profile_type:
            continue
        if min_followers is not None and (item["followers"] is None or item["followers"] < min_followers):
            continue
        if verified_only and not item["verified"]:
            continue
        if has_email and not item["email"]:
            continue
        if has_phone and not item["phone"]:
            continue
        if cat_query:
            hay = f"{item.get('category') or ''} {item.get('accountType') or ''}".lower()
            if cat_query not in hay:
                continue
        matched.append(item)

    sorted_leads = _sort_rows_desc(matched, sort_by)
    return {
        "actor": ACTOR_URL,
        "totalFetched": len(rows),
        "matchedCount": len(sorted_leads),
        "sortBy": sort_by,
        "leads": sorted_leads,
    }


def handle_tool_call(
    name: str,
    args: dict[str, Any] | None = None,
    *,
    token: str | None = None,
    http_post: Callable[[str, dict[str, str], bytes], tuple[int, str]] | None = None,
) -> dict[str, Any]:
    args = args or {}
    if name == "get_facebook_profiles":
        payload = build_actor_payload(args)
        profiles = call_apify_actor(payload, token=token, max_total_charge_usd=args.get("maxTotalChargeUsd"), http_post=http_post)
        return {"actor": ACTOR_URL, "query": payload, "count": len(profiles), "profiles": profiles}
    if name == "extract_facebook_page_contacts":
        payload = build_actor_payload(args)
        raw = call_apify_actor(payload, token=token, max_total_charge_usd=args.get("maxTotalChargeUsd"), http_post=http_post)
        req_email = bool(args.get("requireEmail"))
        req_phone = bool(args.get("requirePhone"))
        req_any = bool(args.get("requireAnyContact"))
        contacts = []
        for row in raw:
            c = extract_contact_row(row)
            if req_email and not c["email"]:
                continue
            if req_phone and not c["phone"]:
                continue
            if req_any and not c["hasContact"]:
                continue
            contacts.append(c)
        return {"actor": ACTOR_URL, "query": payload, "totalFetched": len(raw), "count": len(contacts), "contacts": contacts}
    if name == "analyze_facebook_audience":
        payload = build_actor_payload(args)
        sort_by = str(args.get("sortBy") or "followers").strip()
        raw = call_apify_actor(payload, token=token, max_total_charge_usd=args.get("maxTotalChargeUsd"), http_post=http_post)
        audience = _sort_rows_desc([flatten_audience_row(r) for r in raw], sort_by)
        return {"actor": ACTOR_URL, "query": payload, "sortBy": sort_by, "count": len(audience), "audience": audience}
    if name == "screen_facebook_leads":
        payload = build_actor_payload(args)
        raw = call_apify_actor(payload, token=token, max_total_charge_usd=args.get("maxTotalChargeUsd"), http_post=http_post)
        res = screen_leads(raw, args)
        res["query"] = payload
        return res
    raise ValueError(f"Unknown tool: {name}")


def handle_rpc_message(
    msg: dict[str, Any],
    *,
    token: str | None = None,
    http_post: Callable[[str, dict[str, str], bytes], tuple[int, str]] | None = None,
) -> dict[str, Any] | None:
    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" or not isinstance(msg.get("method"), str):
        return {
            "jsonrpc": "2.0",
            "id": msg.get("id") if isinstance(msg, dict) else None,
            "error": {"code": -32600, "message": "Invalid JSON-RPC 2.0 request"},
        }
    if "id" not in msg:
        return None
    req_id, method = msg["id"], msg["method"]
    try:
        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
                },
            }
        if method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": {}}
        if method == "tools/list":
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
        if method == "tools/call":
            params = msg.get("params") or {}
            data = handle_tool_call(params.get("name", ""), params.get("arguments") or {}, token=token, http_post=http_post)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(data, indent=2)}],
                    "structuredContent": data,
                    "isError": False,
                },
            }
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}
    except Exception as exc:
        if method == "tools/call":
            return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": f"Error: {exc}"}], "isError": True}}
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32603, "message": str(exc)}}


def main() -> int:
    for line in sys.stdin:
        trimmed = line.strip()
        if not trimmed:
            continue
        try:
            parsed = json.loads(trimmed)
        except json.JSONDecodeError:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}) + "\n")
            sys.stdout.flush()
            continue
        resp = handle_rpc_message(parsed)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
