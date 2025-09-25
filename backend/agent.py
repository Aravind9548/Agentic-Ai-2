import os
import json
from openai import OpenAI

from tools import mock_tool, browser_tool, email_tool
from tools.registry import TOOLS

# This will use the API key from your .env file
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))


def parse_intent_with_openai(prompt):
    """
    Ask OpenAI to parse intent into structured JSON:
    { action: "buy_book"|"book_movie"|"send_email"|"search"|..., params: {...} }
    """
    if not client.api_key:
        return None

    system = (
        "You are an assistant that MUST return a single JSON object describing user intent. "
        "Do NOT output any other text. The JSON must contain 'action' (one of: buy_book, book_movie, send_email, search, other) "
        "and 'params' dict with relevant fields."
    )
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": f"Parse this prompt: '''{prompt}'''. Return JSON only."}
            ],
            temperature=0
        )
        txt = response.choices[0].message.content.strip()
        return json.loads(txt)
    except Exception as e:
        print("OpenAI parse failed:", e)
        return None


def naive_parse(prompt):
    """Fallback parser for quick testing (very limited)."""
    p = prompt.lower()
    if "book" in p and "ticket" in p or "movie" in p:
        return {"action": "book_movie", "params": {"movie": prompt}}
    if "buy" in p and "book" in p or "order" in p and "book" in p:
        return {"action": "buy_book", "params": {"book": prompt}}
    if "email" in p or "mail" in p:
        return {"action": "send_email", "params": {"body": prompt}}
    return {"action": "search", "params": {"query": prompt}}


TOOL_REGISTRY = {
    "search": {
        "dry": lambda params, user: mock_tool.mock_search(params.get("query"), user),
        "live": lambda params, user: browser_tool.google_search(params.get("query"), headless=True)
    },
    "buy_book": {
        "dry": lambda params, user: mock_tool.mock_buy_book(params.get("book"), user),
        # --- THIS IS THE CORRECTED LINE ---
        "live": lambda params, user: browser_tool.add_book_to_cart_amazon(params.get("book"), user, headless=False)
    },
    "book_movie": {
        "dry": lambda params, user: mock_tool.mock_book_movie(params.get("movie"), params.get("time"), params.get("location"), user),
        "live": lambda params, user: {"status": "not_implemented", "note": "Implement booking flow"}
    },
    "send_email": {
        "dry": lambda params, user: {"status": "simulated_email", "to": params.get("to"), "subject": params.get("subject")},
        "live": lambda params, user: email_tool.send_email(params.get("to"), params.get("subject"), params.get("body"))
    }
}


def run_task(prompt, user_profile=None, dry_run=True):
    """
    Main entry: parse the prompt, pick a tool, execute (or dry-run), and return steps + result.
    """
    plan = parse_intent_with_openai(prompt) or naive_parse(prompt)
    if not plan:
        return {"error": "Intent parsing failed"}

    action = plan.get("action")
    params = plan.get("params", {})

    log = []
    result = {"status": "not_run"}

    if action in TOOL_REGISTRY:
        log.append(f"Executing action: {action} with {params}")
        tool = TOOL_REGISTRY[action]
        fn = tool["dry"] if dry_run else tool["live"]
        result = fn(params, user_profile)
    else:
        log.append("Unknown action — fallback to search")
        result = mock_tool.mock_search(prompt, user_profile)

    return {"plan": plan, "log": log, "result": result}

