import json
import os

class JSONDatabaseManager:
    """Clasă OOP responsabilă cu citirea și salvarea datelor în fișiere JSON."""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.zboruri_file = os.path.join(data_dir, "zboruri.json")
        self.rezervari_file = os.path.join(data_dir, "rezervari.json")
        self.utilizatori_file = os.path.join(data_dir, "utilizatori.json")
        self._init_files()

    def _init_files(self):
        """Creează folderul și fișierele JSON cu date inițiale dacă nu există."""
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

        # Populare inițială cu zboruri de test (dacă fișierul nu există)
        if not os.path.exists(self.zboruri_file):
            zboruri_demo = [
                {
                    "id": 1,
                    "numar_zbor": "RO101",
                    "aeroport_plecare": "București",
                    "aeroport_sosire": "Paris",
                    "data_plecare": "2026-06-15",
                    "ora_plecare": "08:30",
                    "locuri_disponibile": 50,
                    "pret": 450.0
                },
                {
                    "id": 2,
                    "numar_zbor": "RO102",
                    "aeroport_plecare": "București",
                    "aeroport_sosire": "Londra",
                    "data_plecare": "2026-06-15",
                    "ora_plecare": "14:15",
                    "locuri_disponibile": 30,
                    "pret": 520.0
                },
                {
                    "id": 3,
                    "numar_zbor": "RO103",
                    "aeroport_plecare": "Cluj-Napoca",
                    "aeroport_sosire": "Roma",
                    "data_plecare": "2026-06-16",
                    "ora_plecare": "10:00",
                    "locuri_disponibile": 2,
                    "pret": 380.0
                }
            ]
            self.salveaza_date(self.zboruri_file, zboruri_demo)

        # Creare fișiere goale pentru rezervări și utilizatori dacă nu există
        if not os.path.exists(self.rezervari_file):
            self.salveaza_date(self.rezervari_file, [])

        if not os.path.exists(self.utilizatori_file):
            self.salveaza_date(self.utilizatori_file, [])

    def citeste_date(self, cale_fisier: str) -> list:
        """Citește datele dintr-un fișier JSON și le returnează ca listă Python."""
        try:
            with open(cale_fisier, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []

    def salveaza_date(self, cale_fisier: str, date: list):
        """Scrie permanent datele actualizate în fișierul JSON de pe disc."""
        with open(cale_fisier, "w", encoding="utf-8") as f:
            json.dump(date, f, ensure_ascii=False, indent=4)
