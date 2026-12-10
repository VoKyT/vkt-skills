"""No-op stand-in for the RAM-peak registry of the author's machine.

The scripts call `inscrire()` so that, at home, a heavy tool waits for free memory before it runs.
Here it does nothing: the script runs at once."""
from pathlib import Path


def inscrire(codes_mesure=(0,)):
    return None


def nom_outil(chemin):
    """`<skill>/<script>` for a script under a `skills/` folder, otherwise `ailleurs/<script>`."""
    p = Path(chemin).resolve()
    parties = p.parts
    if "skills" in parties:
        i = len(parties) - 1 - parties[::-1].index("skills")
        if len(parties) > i + 2:
            return f"{parties[i + 1]}/{p.stem}"
    return f"ailleurs/{p.stem}"
