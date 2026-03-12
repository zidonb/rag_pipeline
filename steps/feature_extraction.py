"""
Step 3 — Feature Extraction
Calls the on-prem LLM (OpenWebUI) to extract structured features
from the converted markdown text.

Supports two strategies (configured via config.yaml):
  single — one LLM call, full JSON, then split via json_splitter
  split  — two LLM calls, one for metadata and one for features
"""

import json
import logging
import requests
import os

from utils.json_splitter import split_features

logger = logging.getLogger(__name__)

PROMPT_SINGLE   = "prompts/features_metadata_extraction.md"
PROMPT_METADATA = "prompts/metadata_extraction.md"
PROMPT_FEATURES = "prompts/features_extraction.md"


# ─────────────────────────────────────────────
# AUTH
# ─────────────────────────────────────────────

def _get_token(config: dict) -> str:
    """Authenticates with OpenWebUI and returns bearer token."""
    llm     = config["llm"]
    url     = f"http://{llm['host']}:{llm['port']}/api/v1/auths/signin"
    payload = {
        "email":    llm["auth_email"],
        "password": llm["auth_password"]
    }
    response = requests.post(url, json=payload, timeout=30)
    response.raise_for_status()
    token = response.json().get("token")
    if not token:
        raise ValueError("Authentication failed — no token returned")
    logger.debug("LLM auth OK")
    return token


# ─────────────────────────────────────────────
# LLM CALL
# ─────────────────────────────────────────────

def _call_llm(prompt: str, config: dict, token: str) -> str:
    """Sends prompt to LLM and returns raw text response."""
    llm = config["llm"]
    url = f"http://{llm['host']}:{llm['port']}/api/chat/completions"

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type":  "application/json"
    }
    payload = {
        "model":    llm["model"],
        "messages": [{"role": "user", "content": prompt}],
        "stream":   llm.get("stream", False)
    }

    response = requests.post(url, json=payload, headers=headers, timeout=120)
    response.raise_for_status()

    content = response.json()["choices"][0]["message"]["content"]
    logger.debug("LLM call OK")
    return content


# ─────────────────────────────────────────────
# PROMPT BUILDER
# ─────────────────────────────────────────────

def _build_prompt(prompt_path: str, markdown: str) -> str:
    """Loads prompt template and injects document text."""
    with open(prompt_path, "r", encoding="utf-8") as f:
        template = f.read()
    return template.replace("{{document}}", markdown)


# ─────────────────────────────────────────────
# RESPONSE PARSER
# ─────────────────────────────────────────────

def _parse_response(raw: str) -> dict:
    """
    Parses LLM response into a dict.
    Strips markdown code fences if LLM wraps response in ```json ... ```
    Three attempts: clean parse, regex extract, trailing comma fix.
    """
    import re

    raw = raw.strip()

    # Strip code fences if present
    if raw.startswith("```"):
        lines = raw.split("\n")
        raw   = "\n".join(lines[1:-1]).strip()

    # First attempt — standard parse
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass

    # Second attempt — extract JSON object with regex
    match = re.search(r'\{.*\}', raw, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass

    # Third attempt — fix trailing commas
    try:
        cleaned = re.sub(r',\s*([}\]])', r'\1', raw)
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        raise ValueError(f"LLM returned invalid JSON: {e}\nRaw response:\n{raw}")


# ─────────────────────────────────────────────
# SAVE JSON
# ─────────────────────────────────────────────

def _save_json(data: dict, filename: str, suffix: str, config: dict) -> None:
    """Saves a dict as a JSON file with a suffix (_metadata or _features)."""
    if not config["paths"].get("save_features", False):
        return
    features_folder = config["paths"]["features_folder"]
    os.makedirs(features_folder, exist_ok=True)
    base         = os.path.splitext(filename)[0]
    json_path    = os.path.join(features_folder, f"{base}{suffix}.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    logger.debug(f"Saved: {json_path}")


# ─────────────────────────────────────────────
# STRATEGIES
# ─────────────────────────────────────────────

def _extract_single(markdown: str, config: dict, token: str, filename: str) -> tuple[dict, dict]:
    """
    Single strategy — one LLM call with full JSON prompt.
    Response is split into metadata and features via json_splitter.
    """
    logger.info("Strategy: single")

    prompt   = _build_prompt(PROMPT_SINGLE, markdown)
    raw      = _call_llm(prompt, config, token)
    full     = _parse_response(raw)

    metadata, features = split_features(full)

    _save_json(metadata, filename, "_metadata", config)
    _save_json(features, filename, "_features", config)

    logger.info(f"Single extraction OK — ruling_id: {metadata.get('ruling_id')}")
    return metadata, features


def _extract_split(markdown: str, config: dict, token: str, filename: str) -> tuple[dict, dict]:
    """
    Split strategy — two separate LLM calls, one for metadata and one for features.
    """
    logger.info("Strategy: split")

    # Call 1 — metadata
    metadata_prompt = _build_prompt(PROMPT_METADATA, markdown)
    metadata_raw    = _call_llm(metadata_prompt, config, token)
    metadata        = _parse_response(metadata_raw)
    logger.debug("Metadata call OK")

    # Call 2 — features
    features_prompt = _build_prompt(PROMPT_FEATURES, markdown)
    features_raw    = _call_llm(features_prompt, config, token)
    features        = _parse_response(features_raw)
    logger.debug("Features call OK")

    _save_json(metadata, filename, "_metadata", config)
    _save_json(features, filename, "_features", config)

    logger.info(f"Split extraction OK — ruling_id: {metadata.get('ruling_id')}")
    return metadata, features


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────

def extract_features(markdown: str, config: dict, filename: str = "unknown.pdf") -> tuple[dict, dict]:
    """
    Extracts metadata and features from markdown text using on-prem LLM.
    Returns (metadata, features) tuple.
    Strategy is controlled by config: feature_extraction.strategy (single | split)
    """
    logger.info("Starting feature extraction")

    strategy = config.get("feature_extraction", {}).get("strategy", "single")
    token    = _get_token(config)

    if strategy == "split":
        return _extract_split(markdown, config, token, filename)
    else:
        return _extract_single(markdown, config, token, filename)
