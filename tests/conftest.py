"""Affichage des mesures des tests (T1-CA13).

Les tests enregistrent leurs valeurs mesurées avec la fixture ``record_property`` ; ce crochet les
relit dans ``user_properties`` et les imprime en fin de session, sans ``-s`` et sans avertissement
(``python -m pytest -q -W error tests/test_hier_data.py`` doit passer).
"""


def pytest_terminal_summary(terminalreporter):
    lines = []
    for outcome in ("passed", "failed"):
        for rep in terminalreporter.stats.get(outcome, []):
            for name, value in getattr(rep, "user_properties", []):
                lines.append(f"[{rep.nodeid.split('::')[-1]}] {name} = {value}")
    if lines:
        terminalreporter.section("mesures (user_properties)")
        for line in lines:
            terminalreporter.write_line(line)
