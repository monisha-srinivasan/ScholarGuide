import html, os, webbrowser
from rag import retrieve
from agents import profiler, judge, verifier, planner

# Do NOT put your name, ID numbers or any sensitive data here
STUDENT_TEXT = ("Female, second-year B.E. computer science student in Tamil Nadu, "
                "got 80 percent last semester, family income about 5 lakh, BC category.")

print("1/5 Profiler agent...")
profile = profiler(STUDENT_TEXT)

print("2/5 Retrieval (RAG)...")
schemes = retrieve(STUDENT_TEXT, k=3)

results = []
for s in schemes:
    print(f"3/5 Model council on {s['id']}...")
    ja = judge(profile, s, "judge_a")
    jb = judge(profile, s, "judge_b")
    v = verifier(profile, s, ja, jb)

    if ja.get("verdict") != jb.get("verdict"):
        final = "models disagree"
    elif not v.get("agrees", False):
        final = "needs manual check"
    else:
        final = ja.get("verdict", "maybe")

    results.append({"name": s["name"], "source": s["source"], "final": final,
                    "ja": ja, "jb": jb, "v": v})

print("4/5 Planner agent...")
plan, plan_model = planner(profile, results)

colors = {"eligible": "#1a7f37", "maybe": "#b08800", "not_eligible": "#c62828",
          "models disagree": "#e65100", "needs manual check": "#6a1b9a"}
e = lambda x: html.escape(str(x))

cards = ""
for r in results:
    c = colors.get(r["final"], "#555")
    cards += f"""<div style='border-left:6px solid {c};padding:12px;margin:12px 0;background:#f7f7f7'>
    <h3>{e(r['name'])}</h3>
    <b style='color:{c}'>{e(r['final']).upper()}</b>
    <table border='1' cellpadding='6' style='border-collapse:collapse;margin-top:8px;width:100%'>
      <tr><th>Agent (model)</th><th>Verdict</th><th>Evidence / reason</th></tr>
      <tr><td>Judge A ({e(r['ja'].get('_model'))})</td><td>{e(r['ja'].get('verdict'))}</td><td>{e(r['ja'].get('evidence'))}</td></tr>
      <tr><td>Judge B ({e(r['jb'].get('_model'))})</td><td>{e(r['jb'].get('verdict'))}</td><td>{e(r['jb'].get('evidence'))}</td></tr>
      <tr><td>Verifier ({e(r['v'].get('_model'))})</td><td>{e(r['v'].get('best_verdict'))}</td><td>{e(r['v'].get('reason'))}</td></tr>
    </table>
    <p><b>Still to confirm:</b> {e(r['ja'].get('missing_info'))}</p>
    <p><small>Source: {e(r['source'])}</small></p></div>"""

shown = {k: v for k, v in profile.items() if k != "_model"}
page = f"""<html><body style='font-family:sans-serif;max-width:900px;margin:auto'>
<h1>ScholarGuide: Multi-Model Eligibility Passport</h1>
<p><b>Profile (by {e(profile.get('_model'))}):</b> {e(shown)}</p>
{cards}
<h2>Application roadmap (by {e(plan_model)})</h2>
<pre style='white-space:pre-wrap'>{e(plan)}</pre>
<p><small>AI-generated. Verify every detail on the official portal before applying.</small></p>
</body></html>"""

open("report.html", "w", encoding="utf-8").write(page)
print("Done. Opening report.html in your browser...")
webbrowser.open("file://" + os.path.abspath("report.html"))