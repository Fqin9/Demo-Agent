import json
import re
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


USER_AGENT = "Demo-Agent/0.1 (student project)"
DEFAULT_LANGUAGE = "zh"

# HTTP Request
# GET/POST 

def _validate_language(language: str) -> str:
    if not isinstance(language, str) or not language.strip():
        return DEFAULT_LANGUAGE

    language = language.strip().lower()

    if not re.fullmatch(r"[a-z-]{2,12}", language):
        raise ValueError("language must look like 'zh', 'en', or 'zh-min-nan'")

    return language


def _request_json(language: str, params: dict[str, Any]) -> dict[str, Any]:
    language = _validate_language(language)
    url = f"https://{language}.wikipedia.org/w/api.php"

    query_string = urllib.parse.urlencode(params)
    request = urllib.request.Request(
        f"{url}?{query_string}",
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
        },
    )

    with urllib.request.urlopen(request, timeout=10) as response:
        data = response.read().decode("utf-8")

    return json.loads(data)

def _clean_text(text: str) -> str:
    text = re.sub(r"<.*?>", "", text)
    text = text.replace("&quot;", '"')
    text = text.replace("&amp;", "&")
    text = text.replace("&lt;", "<")
    text = text.replace("&gt;", ">")
    return " ".join(text.split())


def _get_page_extract(
    title: str,
    language: str = DEFAULT_LANGUAGE,
    sentences: int = 2,
) -> str:
    data = _request_json(
        language,
        {
            "action": "query",
            "format": "json",
            "prop": "extracts",
            "exintro": "1",
            "explaintext": "1",
            "exsentences": max(1, sentences),
            "titles": title,
            "redirects": "1",
            "formatversion": "2",
        },
    )

    pages = data.get("query", {}).get("pages", [])
    if not pages:
        return ""

    page = pages[0]
    return _clean_text(page.get("extract", ""))


def wiki_search(
    query: str,
    language: str = DEFAULT_LANGUAGE,
    limit: int = 3,
    sentences: int = 2,
) -> str:
    """Search Wikipedia and return short text results."""
    if not isinstance(query, str) or not query.strip():
        return "Error: query must be a non-empty string"

    try:
        language = _validate_language(language)
        limit = max(1, min(int(limit), 5))
        sentences = max(1, min(int(sentences), 5))

        data = _request_json(
            language,
            {
                "action": "query",
                "format": "json",
                "list": "search",
                "srsearch": query.strip(),
                "srlimit": limit,
                "utf8": "1",
            },
        )

        results = data.get("query", {}).get("search", [])
        if not results:
            return f"No Wikipedia results found for: {query}"

        lines = []
        for index, item in enumerate(results, start=1):
            title = item.get("title", "")
            snippet = _clean_text(item.get("snippet", ""))
            extract = _get_page_extract(title, language=language, sentences=sentences)

            if extract:
                summary = extract
            else:
                summary = snippet

            page_url = (
                f"https://{language}.wikipedia.org/wiki/"
                f"{urllib.parse.quote(title.replace(' ', '_'))}"
            )

            lines.append(
                f"{index}. {title}\n"
                f"Summary: {summary}\n"
                f"URL: {page_url}"
            )

        return "\n\n".join(lines)

    except urllib.error.HTTPError as exc:
        return f"Error: Wikipedia HTTP error {exc.code}"
    except urllib.error.URLError as exc:
        return f"Error: failed to connect to Wikipedia: {exc.reason}"
    except TimeoutError:
        return "Error: Wikipedia request timed out"
    except Exception as exc:
        return f"Error: {exc}"