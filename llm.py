import os, json, threading, requests

class LimitError(Exception):
    pass

def get_secret(name):
    try:  # Colab: use Colab Secrets
        from google.colab import userdata
        return userdata.get(name)
    except ImportError:  # VS Code: use .env
        from dotenv import load_dotenv
        load_dotenv()
        return os.getenv(name)
    except Exception:
        return None

API_KEY = get_secret("NEXUS_API_KEY")
BASE_URL = (get_secret("NEXUS_BASE_URL") or "").rstrip("/")
DEFAULT_MODEL = get_secret("NEXUS_MODEL")

MODELS = {role: (get_secret(f"MODEL_{role.upper()}") or None) for role in
          ["profiler", "judge_a", "judge_b", "verifier", "planner"]}

MAX_PER_SEARCH = 30   # safety cap for one student search
MAX_TOTAL = 300       # safety cap for the whole session     # safety cap for the whole session
_lock = threading.Lock()
_total = 0
_search_calls = 0

def reset_search():
    global _search_calls
    with _lock:
        _search_calls = 0

def _post(model, system, user, max_tokens):
    global _total, _search_calls
    if not (API_KEY and BASE_URL and model):
        raise RuntimeError("Missing NEXUS_API_KEY / NEXUS_BASE_URL / model name in .env")
    with _lock:
        _total += 1
        _search_calls += 1
        if _search_calls > MAX_PER_SEARCH or _total > MAX_TOTAL:
            raise LimitError("API call limit reached - stopped to protect your quota")
    r = requests.post(
        f"{BASE_URL}/chat/completions",
        headers={"Authorization": f"Bearer {API_KEY}"},
        json={"model": model,
              "messages": [{"role": "system", "content": system},
                           {"role": "user", "content": user}],
              "max_tokens": max_tokens, "temperature": 0.2},
        timeout=60)
    if r.status_code != 200:
        raise RuntimeError(f"Nexus error {r.status_code} for model '{model}': {r.text[:150]}")
    return r.json()["choices"][0]["message"]["content"]

def ask(system, user, role, max_tokens=300):
    model = MODELS.get(role) or DEFAULT_MODEL
    try:
        return _post(model, system, user, max_tokens), model
    except RuntimeError as e:
        if DEFAULT_MODEL and model != DEFAULT_MODEL:
            print(f"[warn] {role}: '{model}' failed ({str(e)[:80]}). Using default model.")
            return _post(DEFAULT_MODEL, system, user, max_tokens), DEFAULT_MODEL
        raise

def ask_json(system, user, role, max_tokens=300):
    text, model = ask(system + " Reply with valid JSON only, no extra text.",
                      user, role, max_tokens)
    try:
        data = json.loads(text[text.index("{"): text.rindex("}") + 1])
    except Exception:
        data = {"error": "bad_json", "raw": text[:200]}
    data["_model"] = model
    return data