"""Check the career library, list skills without proof, and export public facts."""
import argparse
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTACT = re.compile(r"[\w.%+-]+@[\w.-]+\.[a-zA-Z]{2,}|(?:\+?1[ .-]?)?\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}")
REQUIRED = {"text", "skills", "part", "tracks", "visibility", "evidence", "checked"}
TRACKS = {"gameplay", "technical-design", "software", "ai"}


def load(root=ROOT):
    return {p.stem: tomllib.loads(p.read_text(encoding="utf-8")) for p in sorted((root / "entries").glob("*.toml"))}


def problems(entries):
    found = []
    for slug, entry in entries.items():
        for key in ("kind", "name", "role", "date", "visibility", "facts"):
            if not entry.get(key):
                found.append(f"{slug}: {key} is missing")
        if entry.get("visibility") not in ("public", "private"):
            found.append(f"{slug}: visibility must be public or private")
        for fid, fact in entry.get("facts", {}).items():
            where = f"{slug}.{fid}"
            if REQUIRED - set(fact):
                found.append(f"{where}: missing {', '.join(sorted(REQUIRED - set(fact)))}")
                continue
            if fact["visibility"] not in ("public", "private"):
                found.append(f"{where}: visibility must be public or private")
            if fact["part"] not in ("mine", "shared", "team"):
                found.append(f"{where}: part must be mine, shared or team")
            if set(fact["tracks"]) - TRACKS:
                found.append(f"{where}: unknown track")
            if fact["checked"] and not fact["evidence"]:
                found.append(f"{where}: checked, but no evidence is named")
            if fact.get("verdict", "supported") not in ("supported", "confirmed", "partly", "not found", "contradicted"):
                found.append(f"{where}: unknown verdict")
            if fact["text"].count("**") % 2:
                found.append(f"{where}: unpaired bold marker")
    return found


def contact_problems(root=ROOT):
    files = [p for p in root.rglob("*") if p.suffix in (".toml", ".md") and ".git" not in p.parts]
    return [f"{p.relative_to(root)}: possible contact detail" for p in files if CONTACT.search(p.read_text(encoding="utf-8"))]


def public(entries):
    """Copy only named fields, so notes, evidence and private facts cannot leak."""
    out = {}
    for slug, entry in entries.items():
        if entry["visibility"] != "public":
            continue
        facts = {fid: f["text"] for fid, f in entry["facts"].items() if f["visibility"] == "public"}
        if facts or entry["kind"] == "job":  # a job may show only the company, title and dates
            out[slug] = {"name": entry["name"], "role": entry["role"], "date": entry["date"], "bullets": facts}
            if "link" in entry:
                out[slug]["link"] = {"label": entry["link"]["label"], "url": entry["link"]["url"]}
    return out


def bullets(data):
    return {f"{slug}.{fid}": text for slug, entry in data.items() for fid, text in entry["bullets"].items()}


def export(target, write):
    old, new = json.loads(target.read_text(encoding="utf-8")), public(load())
    before, after = bullets(old), bullets(new)
    for key in sorted(before.keys() | after.keys()):
        if before.get(key) != after.get(key):
            state = "add" if key not in before else "remove" if key not in after else "change"
            print(f"{state:6} {key}")
    for slug in old.keys() & new.keys():
        if {k: v for k, v in old[slug].items() if k != "bullets"} != {k: v for k, v in new[slug].items() if k != "bullets"}:
            print(f"change {slug} (name, role, date or link)")
    if old == new:
        print("The target already matches the library.")
    elif write:
        order = [s for s in old if s in new] + [s for s in new if s not in old]
        target.write_text(json.dumps({s: new[s] for s in order}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print("Written", target)
    else:
        print("Nothing written. Add --write to apply.")


def skills():
    proof = {}
    for slug, entry in load().items():
        for fid, fact in entry["facts"].items():
            for skill in fact["skills"]:
                proof.setdefault(skill, []).append(f"{slug}.{fid}")
    for skill in sorted(proof, key=lambda s: (-len(proof[s]), s)):
        print(f"{skill}: {', '.join(proof[skill])}")
    claimed = tomllib.loads((ROOT / "claimed-skills.toml").read_text(encoding="utf-8"))
    names = {s.lower() for s in proof}
    print("\nNamed on a resume, but no fact proves it yet:")
    for skill in sorted({s for values in claimed.values() for s in values if s.lower() not in names}):
        print(f"- {skill} ({', '.join(t for t, values in claimed.items() if skill in values)})")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="command", required=True)
    sub.add_parser("check")
    sub.add_parser("skills")
    out = sub.add_parser("export", help="Compare with a resume experience.json, or update it")
    out.add_argument("target", type=Path)
    out.add_argument("--write", action="store_true")
    args = cli.parse_args()
    entries = load()
    found = problems(entries) + contact_problems()
    if found:
        sys.exit("\n".join(found))
    if args.command == "check":
        facts = [f for e in entries.values() for f in e["facts"].values()]
        for slug, entry in entries.items():
            for fid, fact in entry["facts"].items():
                if fact["visibility"] == "public" and fact.get("verdict", "supported") not in ("supported", "confirmed"):
                    print(f"{fact['verdict']}: {slug}.{fid} is public" + (", a better text is ready" if fact.get("better") else ""))
        print(f"OK: {len(entries)} entries, {len(facts)} facts, {sum(bool(f['checked']) for f in facts)} checked against evidence")
    elif args.command == "skills":
        skills()
    else:
        export(args.target, args.write)


if __name__ == "__main__":
    main()
