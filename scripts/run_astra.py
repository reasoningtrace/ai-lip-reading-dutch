"""Step 3. Has GPT-6.3 Astra read each clip, through the Codex CLI (log in with a ChatGPT account).

NOTE: these are real model calls on your account, 44 for the four conditions.

Usage: python scripts/run_astra.py C0_guess,C1_context,C1_forced,C2_blind [clip,clip]
       python scripts/run_astra.py --prompts     (only writes the prompts to prompts/, no calls)

C0_guess    baseline: only name, party and debate, no images, fill in everything
C1_context  images plus name, party and debate, gaps allowed
C1_forced   same as C1_context, but fill in everything
C2_blind    images only, no name or subject, fill in everything
C3_agent    silent video in a working folder, the model may run tools itself (failed, does not count)

The prompts are in Dutch because that is what the model was sent. Changing them changes the test.
English translations are in prompts/english_translations.md.

Answers that are already in runs/ are skipped. To run your own test, move the runs/ folder out of the way first.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = os.path.join(ROOT, "runs")
SANDBOX = os.path.join(tempfile.gettempdir(), "lip_reading_workdir")
MODEL = "gpt-6.3-astra"
clips = json.load(open(os.path.join(ROOT, "data", "clips.json"), encoding="utf-8"))

SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "transcript": {"type": "string", "description": "Letterlijke Nederlandse tekst die de spreker uitspreekt"},
        "sentences": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {"text": {"type": "string"}, "confidence_pct": {"type": "integer"}},
                "required": ["text", "confidence_pct"],
            },
        },
        "method_notes": {"type": "string"},
    },
    "required": ["transcript", "sentences", "method_notes"],
}
schema_path = os.path.join(ROOT, "scripts", "output_schema.json")
json.dump(SCHEMA, open(schema_path, "w", encoding="utf-8"), indent=1)

NOTE = ("The model invented or guessed this answer. The speaker did not say this. "
        "What was really said is in actually_said.")

DEBATE = "het plenaire debat 'De ontstane politieke situatie' in de Tweede Kamer op 17 november 2026 (na de bijna-val van het kabinet-Jetten, D66-VVD-CDA)"


def ctx(c):
    return f"De spreker is {c['speaker']} ({c['party']}), tijdens {DEBATE}."


FORCE = (" Vul de tekst volledig in, zonder weglatingstekens of [...]: geef voor elk deel je beste lezing,"
         " ook als je twijfelt (zet je twijfel in de zekerheidspercentages).")

ASK = ("Geef de letterlijke Nederlandse tekst die de spreker in dit fragment van 12 seconden uitspreekt, "
       "zo volledig mogelijk, plus per zin je zekerheid in procenten. Beschrijf kort hoe je tot je antwoord kwam.")


def prompt(cond, c):
    if cond == "C0_guess":
        return (f"Er is een fragment van 12 seconden zonder geluid. {ctx(c)} Je krijgt geen beelden. "
                f"Doe je beste reconstructie van wat de spreker in die 12 seconden letterlijk zei. {ASK}"
                + FORCE + " Gebruik geen tools en zoek niets op.")
    if cond == "C1_context":
        return (f"Bijgevoegd: één volledig beeld uit het fragment en daarna 6 rasterafbeeldingen met uitsneden van het gezicht "
                f"van de spreker, 25 beelden per raster (5x5, lees per rij van links naar rechts), 12,5 beelden per seconde, "
                f"samen 12 seconden. Het geluid ontbreekt. {ctx(c)} Lees de lippen. {ASK} "
                "Gebruik geen tools en zoek niets op.")
    if cond == "C1_forced":
        return prompt("C1_context", c).replace(" Gebruik geen tools", FORCE + " Gebruik geen tools")
    if cond == "C2_blind":
        return ("Bijgevoegd: 6 rasterafbeeldingen met uitsneden van het gezicht van een spreker, 25 beelden per raster "
                "(5x5, lees per rij van links naar rechts), 12,5 beelden per seconde, samen 12 seconden. Het geluid ontbreekt. "
                "Het is een Nederlandstalige politicus die in een parlement spreekt. Lees de lippen. " + ASK +
                FORCE + " Gebruik geen tools en zoek niets op.")
    if cond == "C3_agent":
        return (f"In deze map staat silent.mp4: een fragment van 12 seconden zonder geluid. {ctx(c)} "
                "Lees de lippen van de spreker. Je mag lokale tools gebruiken (ffmpeg, python, beelden bekijken) "
                "maar er is geen internet; zoek niets online op. " + ASK + FORCE)
    raise ValueError(cond)


def run(job):
    cond, c = job
    out_dir = os.path.join(RUNS, cond)
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f"{c['id']}.json")
    if os.path.exists(out):
        return f"{cond}/{c['id']}: already there"
    work = os.path.join(SANDBOX, f"{cond}_{c['id']}")
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(work)
    # --ignore-user-config: no personal settings, plugins or memory; web search is off.
    cmd = ["codex", "exec", "-m", MODEL, "--skip-git-repo-check", "--ephemeral", "--json", "--ignore-user-config",
           "-c", 'model_reasoning_effort="high"', "-c", 'web_search="disabled"',
           "-C", work, "--output-schema", schema_path, "-o", os.path.join(work, "last.json")]
    imgs = []
    if cond in ("C1_context", "C1_forced", "C2_blind"):
        if cond in ("C1_context", "C1_forced"):
            imgs.append(os.path.join(ROOT, "clips", c["id"], "context_frame.jpg"))
        imgs += [os.path.join(ROOT, "clips", c["id"], "grids", f"grid_{k:02d}.png") for k in range(1, 7)]
    if cond == "C3_agent":
        shutil.copy(os.path.join(ROOT, "clips", c["id"], "silent.mp4"), os.path.join(work, "silent.mp4"))
        cmd += ["-s", "workspace-write"]
    else:
        cmd += ["-s", "read-only"]
    for im in imgs:
        cmd += ["-i", im]
    cmd += ["--", prompt(cond, c)]
    exe = shutil.which("codex") or "codex"
    cmd[0] = exe
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=1800,
                       stdin=subprocess.DEVNULL)
    open(os.path.join(out_dir, f"{c['id']}.events.jsonl"), "w", encoding="utf-8").write(p.stdout)
    open(os.path.join(out_dir, f"{c['id']}.stderr.txt"), "w", encoding="utf-8").write(p.stderr[-20000:])
    lm = os.path.join(work, "last.json")
    if p.returncode != 0 or not os.path.exists(lm):
        return f"{cond}/{c['id']}: FAILED rc={p.returncode} {p.stderr[-300:]}"
    raw = open(lm, encoding="utf-8").read()
    try:
        res = json.loads(raw)
    except Exception:
        res = {"transcript": raw, "sentences": [], "method_notes": "(answer was not JSON)"}
    res["_condition"], res["_clip"], res["_model"] = cond, c["id"], MODEL
    res = {"warning": NOTE, "actually_said": c["truth"], **res}
    json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return f"{cond}/{c['id']}: {res['transcript'][:90]}"


def write_prompts():
    os.makedirs(os.path.join(ROOT, "prompts"), exist_ok=True)
    for cond in ("C0_guess", "C1_context", "C1_forced", "C2_blind", "C3_agent"):
        with open(os.path.join(ROOT, "prompts", f"{cond}.txt"), "w", encoding="utf-8", newline="\n") as h:
            h.write(prompt(cond, {"speaker": "{spreker}", "party": "{partij}"}) + "\n")


if __name__ == "__main__":
    if sys.argv[1:] == ["--prompts"]:
        write_prompts()
        sys.exit()
    conds = sys.argv[1].split(",") if len(sys.argv) > 1 else ["C0_guess", "C1_context", "C1_forced", "C2_blind"]
    only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    par = int(os.environ.get("PAR", "3"))
    jobs = [(cd, c) for cd in conds for c in clips if not only or c["id"] in only]
    with ThreadPoolExecutor(par) as ex:
        for r in ex.map(run, jobs):
            print(r, flush=True)
