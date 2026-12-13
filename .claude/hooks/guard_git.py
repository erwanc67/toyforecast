"""Hook PreToolUse (Bash) : refuse les commandes git dangereuses, quelle que soit leur forme.

Bloque : tout push vers main (y compris HEAD:main, refs/heads/main), tout push forcé
(--force, -f, --force-with-lease, refspec +...), le push de --all / --mirror, la suppression
de branches distantes, et les merges/rebases exécutés sur main.
Code de sortie 2 => la commande n'est pas exécutée et le message est renvoyé à Claude.

Ce hook est une seconde barrière : la vraie protection reste une règle de protection de main
sur GitHub, qui ne dépend pas du comportement de l'agent.
"""

import json
import re
import shlex
import subprocess
import sys

payload = json.load(sys.stdin)
command = (payload.get("tool_input") or {}).get("command", "")
if "git" not in command:
    sys.exit(0)


def block(reason: str) -> None:
    print(f"Commande git refusée par .claude/hooks/guard_git.py : {reason}\n"
          "Le merge sur main se fait uniquement par une pull request validée par l'utilisateur.",
          file=sys.stderr)
    sys.exit(2)


def current_branch() -> str:
    res = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True)
    return res.stdout.strip()


# Découpe grossière en sous-commandes (&&, ||, ;, |, retours à la ligne).
for part in re.split(r"&&|\|\||;|\||\n", command):
    try:
        tokens = shlex.split(part)
    except ValueError:
        tokens = part.split()
    if "git" not in tokens:
        continue
    words = tokens[tokens.index("git") + 1:]
    # Ignore les options globales de git (-C dir, -c key=val, --git-dir=...).
    i = 0
    while i < len(words) and words[i].startswith("-"):
        i += 2 if words[i] in ("-C", "-c") else 1
    if i >= len(words):
        continue
    sub, args = words[i], words[i + 1:]

    if sub == "push":
        if any(a in ("--force", "-f", "--force-with-lease", "--force-if-includes")
               or a.startswith("--force") for a in args):
            block("push forcé interdit")
        if any(a in ("--all", "--mirror", "--delete", "-d") for a in args):
            block("push --all/--mirror/--delete interdit")
        refspecs = [a for a in args if not a.startswith("-")][1:]  # après le nom du remote
        for ref in refspecs:
            if ref.startswith("+"):
                block(f"refspec forcée interdite ({ref})")
            if ref.startswith(":"):
                block(f"suppression de branche distante interdite ({ref})")
            target = ref.split(":")[-1]
            if target in ("main", "refs/heads/main"):
                block(f"push vers main interdit ({ref})")
        if not refspecs and current_branch() == "main":
            block("push sans branche explicite depuis main interdit")
    elif sub in ("merge", "rebase", "cherry-pick", "reset") and current_branch() == "main":
        block(f"git {sub} sur main interdit")
    elif sub == "branch" and any(a in ("-D", "--delete", "-d") for a in args) and "main" in args:
        block("suppression de main interdite")
