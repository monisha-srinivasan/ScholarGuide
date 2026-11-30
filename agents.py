from llm import ask, ask_json

def profiler(raw_text):
    return ask_json(
        "You extract a student profile. Keys: state, course, level, gender, "
        "category, income_lakh (number or null), marks_percent (number or null), "
        "other (short string). Use null if unknown. Never invent values.",
        raw_text, "profiler", 200)

def judge(profile, scheme, role):
    return ask_json(
        "You decide scholarship eligibility using ONLY the scheme text. Keys: "
        "verdict (eligible/maybe/not_eligible), evidence (short quote from scheme text), "
        "missing_info (list of facts needed from the student).",
        f"PROFILE: {profile}\nSCHEME: {scheme['text']}", role, 250)

def verifier(profile, scheme, ja, jb):
    return ask_json(
        "You are a strict fact-checker. Two judges assessed eligibility. Check both "
        "against the scheme text only. Keys: agrees (true if the judges' reasoning is "
        "supported by the text), best_verdict (eligible/maybe/not_eligible), reason (one sentence).",
        f"PROFILE: {profile}\nSCHEME: {scheme['text']}\nJUDGE_A: {ja}\nJUDGE_B: {jb}",
        "verifier", 200)

def planner(profile, results):
    keep = [r for r in results if r["final"] != "not_eligible"]
    summary = "; ".join(f"{r['name']} on {r['portal']} ({r['final']})" for r in keep) or "none"
    return ask(
        "You are an application planner. Using ONLY the schemes listed, give up to 5 short "
        "numbered steps: first the documents to prepare, then which scheme and which portal "
        "to apply on first. Remind the student to check each deadline on the portal. "
        "Do not invent dates or amounts.",
        f"PROFILE: {profile}\nSCHEMES: {summary}", "planner", 300)