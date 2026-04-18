"""
server.py — Serveur local pour Mon Hostel
Lit et écrit les données dans data.xlsx (même dossier)
Lancer avec : python server.py
Puis ouvrir : http://localhost:5000
"""

import os
import sys
import json
import webbrowser
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler

# ── Vérification et installation automatique de openpyxl ──
try:
    import openpyxl
except ImportError:
    print("Installation de openpyxl...")
    os.system(f"{sys.executable} -m pip install openpyxl")
    import openpyxl

# Chemin vers le fichier Excel (même dossier que server.py)
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
EXCEL_FILE = os.path.join(BASE_DIR, "data.xlsx")
HTML_FILE  = os.path.join(BASE_DIR, "index.html")

COLUMNS = ["ID", "Appartement", "Nom", "Telephone", "Arrivee", "Depart", "Annule", "Nuits"]


# ── Créer data.xlsx s'il n'existe pas ──
def init_excel():
    if not os.path.exists(EXCEL_FILE):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Reservations"
        ws.append(COLUMNS)
        # Largeurs des colonnes
        widths = [6, 14, 24, 18, 12, 12, 8, 7]
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w
        wb.save(EXCEL_FILE)
        print(f"[OK] Fichier créé : {EXCEL_FILE}")
    else:
        print(f"[OK] Fichier existant : {EXCEL_FILE}")


# ── Lire toutes les réservations depuis Excel ──
def read_excel():
    wb   = openpyxl.load_workbook(EXCEL_FILE)
    ws   = wb.active
    rows = list(ws.iter_rows(values_only=True))
    if len(rows) < 2:
        return [], 1

    headers = [str(c).strip() if c else "" for c in rows[0]]
    reservations = []
    max_id = 0

    for row in rows[1:]:
        if not any(row):
            continue
        d = dict(zip(headers, row))
        try:
            rid       = int(d.get("ID") or 0)
            apt       = int(d.get("Appartement") or 0)
            name      = str(d.get("Nom")       or "").strip()
            phone     = str(d.get("Telephone") or "").strip()
            frm       = str(d.get("Arrivee")   or "").strip()
            to        = str(d.get("Depart")    or "").strip()
            cancelled = str(d.get("Annule")    or "").strip().lower() == "oui"

            if apt and name and frm and to:
                reservations.append({
                    "id": rid, "apt": apt, "name": name,
                    "phone": phone, "from": frm, "to": to,
                    "cancelled": cancelled
                })
                if rid > max_id:
                    max_id = rid
        except Exception:
            continue

    return reservations, max_id + 1


# ── Écrire toutes les réservations dans Excel ──
def write_excel(reservations):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Reservations"
    ws.append(COLUMNS)

    widths = [6, 14, 24, 18, 12, 12, 8, 7]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w

    for r in reservations:
        try:
            d1 = r.get("from", "")
            d2 = r.get("to",   "")
            nuits = 0
            if d1 and d2:
                from datetime import date
                a = date.fromisoformat(d1)
                b = date.fromisoformat(d2)
                nuits = (b - a).days
        except Exception:
            nuits = 0

        ws.append([
            r.get("id"),
            r.get("apt"),
            r.get("name"),
            r.get("phone"),
            r.get("from"),
            r.get("to"),
            "Oui" if r.get("cancelled") else "Non",
            nuits
        ])

    wb.save(EXCEL_FILE)


# ── Gestionnaire HTTP ──
class Handler(BaseHTTPRequestHandler):

    def log_message(self, fmt, *args):
        pass  # silence les logs par défaut

    def send_json(self, code, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def send_file(self, path, mime):
        with open(path, "rb") as f:
            content = f.read()
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        # Servir index.html
        if self.path in ("/", "/index.html"):
            self.send_file(HTML_FILE, "text/html; charset=utf-8")

        # API — lire les données
        elif self.path == "/api/data":
            try:
                reservations, next_id = read_excel()
                self.send_json(200, {"reservations": reservations, "nextId": next_id})
            except Exception as e:
                self.send_json(500, {"error": str(e)})

        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        # API — sauvegarder les données
        if self.path == "/api/save":
            try:
                length = int(self.headers.get("Content-Length", 0))
                body   = self.rfile.read(length)
                data   = json.loads(body.decode("utf-8"))
                write_excel(data.get("reservations", []))
                self.send_json(200, {"ok": True})
            except Exception as e:
                self.send_json(500, {"error": str(e)})
        else:
            self.send_response(404)
            self.end_headers()


# ── Main ──
def main():
    init_excel()

    port   = 5000
    server = HTTPServer(("localhost", port), Handler)

    url = f"http://localhost:{port}"
    print("=" * 45)
    print("   Mon Hostel — Serveur local")
    print("=" * 45)
    print(f"   Site    : {url}")
    print(f"   Excel   : {EXCEL_FILE}")
    print("   Laissez cette fenêtre ouverte.")
    print("   Pour arrêter : Ctrl + C")
    print("=" * 45)

    # Ouvre le navigateur après 1 seconde
    threading.Timer(1.0, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[Arrêt] Serveur fermé.")


if __name__ == "__main__":
    main()
