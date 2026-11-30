from concurrent.futures import ThreadPoolExecutor
from flask import Flask, render_template, request, jsonify
import llm
from rag import retrieve
from agents import profiler, judge, verifier, planner

app = Flask(__name__)
FULL_CHECK = 3   # best 3 matches get the full 3-agent check; the rest get a quick check

def evaluate(profile, s, full):
    ja = judge(profile, s, "judge_a")
    jb = v = None
    if full:
        jb = judge(profile, s, "judge_b")
        v = verifier(profile, s, ja, jb)
        if ja.get("verdict") != jb.get("verdict"):
            final = "disagree"
        elif not v.get("agrees", False):
            final = "check"
        else:
            final = ja.get("verdict", "maybe")
    else:
        final = ja.get("verdict", "maybe")
    return {"name": s["name"], "type": s.get("type", "Scheme"),
            "portal": s.get("portal", ""), "apply_url": s.get("apply_url", ""),
            "details_url": s.get("details_url", ""), "text": s["text"],
            "final": final, "full": full, "ja": ja, "jb": jb, "v": v}

@app.get("/")
def home():
    return render_template("index.html")

@app.post("/api/search")
def search():
    d = request.get_json(silent=True) or {}
    g = lambda k, n=80: str(d.get(k, "")).strip()[:n]
    text = (f"{g('gender')} student, education level {g('level')}, course {g('course')}, "
            f"state {g('state')}, category {g('category')}, family income {g('income')} lakh per year, "
            f"marks {g('marks')} percent. {g('notes', 300)}")
    if len(g("state") + g("course") + g("level")) < 3:
        return jsonify(error="Please fill in your state, education level and course."), 400

    llm.reset_search()
    try:
        profile = profiler(text)
        schemes = retrieve(text, k=6)
        with ThreadPoolExecutor(max_workers=3) as ex:
            results = list(ex.map(lambda p: evaluate(profile, p[1], p[0] < FULL_CHECK),
                                  enumerate(schemes)))
        order = {"eligible": 0, "maybe": 1, "check": 2, "disagree": 3, "not_eligible": 4}
        results.sort(key=lambda r: order.get(r["final"], 5))
        plan, plan_model = planner(profile, results)
    except (RuntimeError, llm.LimitError) as err:
        return jsonify(error=str(err)), 500

    shown = {k: v for k, v in profile.items() if k != "_model"}
    return jsonify(profile=shown, profile_model=profile.get("_model"),
                   results=results, plan=plan, plan_model=plan_model)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)