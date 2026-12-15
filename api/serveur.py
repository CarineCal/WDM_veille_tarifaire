"""Démarrer et arrêter l'API depuis un notebook, sans terminal.

    demarrer()    lance l'API en arrière-plan, sur http://127.0.0.1:8000
    arreter()     l'arrête
Après chaque modification de main.py, relance demarrer() : l'API repart avec ton nouveau code.
"""
import os
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

import requests

DOSSIER_API = Path(__file__).resolve().parent
FICHIER_PID = DOSSIER_API / ".serveur.pid"          # le numéro du programme lancé, pour pouvoir l'arrêter
JOURNAL = DOSSIER_API.parent / "api.log"            # ce que l'API écrit : utile en cas d'erreur
PORT = 8000
ADRESSE = f"http://127.0.0.1:{PORT}"


def _port_occupe():
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", PORT)) == 0


def arreter(silencieux=False):
    """Arrête l'API lancée depuis ce dossier."""
    if not FICHIER_PID.exists():
        if not silencieux:
            print("Aucune API lancée depuis ce dossier.")
        return
    try:
        os.kill(int(FICHIER_PID.read_text()), signal.SIGTERM)
    except (OSError, ValueError):
        pass
    FICHIER_PID.unlink(missing_ok=True)
    for _ in range(50):
        if not _port_occupe():
            break
        time.sleep(0.1)
    if not silencieux:
        print("API arrêtée.")


def demarrer(module="main"):
    """Lance l'API (le fichier main.py par défaut) et attend qu'elle réponde."""
    arreter(silencieux=True)
    if _port_occupe():
        raise RuntimeError(
            f"Le port {PORT} est déjà pris par un autre programme. "
            "Ferme JupyterLab complètement, rouvre-le, puis relance la cellule."
        )
    with open(JOURNAL, "w", encoding="utf-8") as journal:
        programme = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", f"{module}:app", "--port", str(PORT)],
            cwd=DOSSIER_API, stdout=journal, stderr=subprocess.STDOUT,
        )
    FICHIER_PID.write_text(str(programme.pid))
    for _ in range(100):
        if programme.poll() is not None:
            break
        try:
            requests.get(ADRESSE + "/openapi.json", timeout=0.5)
            print(f"API démarrée : {ADRESSE}    documentation : {ADRESSE}/docs")
            return
        except requests.ConnectionError:
            time.sleep(0.2)
    arreter(silencieux=True)
    fin = JOURNAL.read_text(encoding="utf-8", errors="replace").strip().splitlines()[-12:]
    raise RuntimeError("L'API n'a pas démarré. Les dernières lignes du journal api.log :\n" + "\n".join(fin))
