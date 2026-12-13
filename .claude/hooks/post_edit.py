"""Hook PostToolUse : lint automatique de tout fichier Python modifié par Claude.

Code de sortie 2 => le message d'erreur est renvoyé à Claude, qui doit corriger.
"""

import json
import shutil
import subprocess
import sys

payload = json.load(sys.stdin)
path = (payload.get("tool_input") or {}).get("file_path", "")
if not path.endswith(".py") or shutil.which("ruff") is None:
    sys.exit(0)

subprocess.run(["ruff", "check", "--fix", "--quiet", path], capture_output=True)
res = subprocess.run(["ruff", "check", path], capture_output=True, text=True)
if res.returncode != 0:
    print(f"ruff signale des problèmes dans {path} :\n{res.stdout}", file=sys.stderr)
    sys.exit(2)
