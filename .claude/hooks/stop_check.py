"""Hook Stop : bloque la fin de tour si du code Python a changé et que les tests échouent.

Code de sortie 2 => Claude continue et reçoit le message d'erreur.
"""

import json
import subprocess
import sys

payload = json.load(sys.stdin)
if payload.get("stop_hook_active"):
    sys.exit(0)  # évite les boucles : on ne bloque qu'une fois d'affilée

status = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True)
if not any(line.endswith(".py") for line in status.stdout.splitlines()):
    sys.exit(0)

res = subprocess.run(
    [sys.executable, "-m", "pytest", "-q", "-x"], capture_output=True, text=True, timeout=120
)
if res.returncode != 0:
    tail = "\n".join(res.stdout.splitlines()[-15:])
    print(f"Des fichiers Python ont changé et les tests échouent :\n{tail}\n"
          "Corrige avant de rendre la main, ou explique pourquoi à l'utilisateur.", file=sys.stderr)
    sys.exit(2)
