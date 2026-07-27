"""gen_adapters: harness/profiles/ is the ONE source; vendor surfaces are GENERATED.

Profiles (harness-profile@v1: descriptor JSON + system-prompt body .md) describe every
agent and role once, vendor-neutrally.  This generator emits the adapter surfaces:

  surface=agent  ->  .claude/agents/<name>.md          (Claude Code subagent definition)
  all profiles   ->  harness/generated/<name>.system.md (plain system prompt + tool/verb
                                                         policy, loadable by ANY runner:
                                                         OpenAI-compatible APIs, local CLIs)

Edit profiles, never generated files.  `--check` regenerates into a temp dir and fails on
any drift vs the committed surfaces -- wired into `ops.py conformance`, so a hand-edited
adapter or a stale regeneration cannot ship.
"""
import json
import os
import sys
import tempfile

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
PROF = os.path.join(_HERE, "profiles")


def load_profiles():
    out = []
    for fn in sorted(os.listdir(PROF)):
        if not fn.endswith(".json"):
            continue
        doc = json.load(open(os.path.join(PROF, fn)))
        assert doc.get("schema") == "harness-profile@v1", fn
        assert doc["name"] == fn[:-5], "descriptor name != filename: %s" % fn
        doc["_body"] = open(os.path.join(PROF, doc["body"])).read()
        out.append(doc)
    return out


def render_claude_agent(p):
    tools = (" " + ", ".join(p["tools"])) if p["tools"] else ""
    return ("---\nname: %s\ndescription: %s\ntools:%s\n---\n\n%s"
            % (p["name"], p["description"], tools, p["_body"]))


def render_generic(p):
    lines = ["# %s -- autoTQFT harness profile (%s)" % (p["name"], p["surface"]),
             "",
             p["description"],
             "",
             "Allowed ops verbs: %s" % (", ".join(p["verbs"]) or "(none)"),
             "Writable repo trees: %s" % (", ".join(p["writable"]) or "(none)"),
             "Tool policy (agent adapters): %s" % (", ".join(p["tools"]) or "harness default"),
             "",
             p["_body"]]
    return "\n".join(lines)


def emit(root):
    files = {}
    for p in load_profiles():
        if p["surface"] == "agent":
            files[os.path.join(root, ".claude", "agents", p["name"] + ".md")] = \
                render_claude_agent(p)
        files[os.path.join(root, "harness", "generated", p["name"] + ".system.md")] = \
            render_generic(p)
    for path, content in files.items():
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w").write(content)
    return files


def main():
    if "--check" in sys.argv:
        with tempfile.TemporaryDirectory() as td:
            fresh = emit(td)
            drift = []
            for path, content in fresh.items():
                committed = os.path.join(REPO, os.path.relpath(path, td))
                if not os.path.exists(committed):
                    drift.append("MISSING " + os.path.relpath(committed, REPO))
                elif open(committed).read() != content:
                    drift.append("DRIFT   " + os.path.relpath(committed, REPO))
            if drift:
                print("adapter check: FAIL")
                for d in drift:
                    print(" ", d)
                sys.exit(1)
            print("adapter check: OK (%d surfaces match their profiles)" % len(fresh))
    else:
        files = emit(REPO)
        for path in sorted(files):
            print("wrote", os.path.relpath(path, REPO))


if __name__ == "__main__":
    main()
