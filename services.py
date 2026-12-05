import re
import random
import string
from typing import Optional
from database import JSONDatabaseManager

class AuthService:
    """Modulul de autentificare și înregistrare a utilizatorilor"""
    def __init__(self, db: JSONDatabaseManager):
        self.db = db

    def login_user(self, username: str, password: str) -> Optional[dict]:
        """Verifică dacă credențialele introduse se potrivesc cu un utilizator din JSON."""
        utilizatori = self.db.citeste_date(self.db.utilizatori_file)
        for user in utilizatori:
            if user.get("username") == username and user.get("password_hash") == password:
                return user
        return None

    def register_user(self, username: str, email: str, password: str) -> tuple[bool, str]:
        """Înregistrează un utilizator nou în fișierul utilizatori.json."""
        utilizatori = self.db.citeste_date(self.db.utilizatori_file)
        for user in utilizatori:
            if user.get("username") == username or user.get("email") == email:
                return False, "Numele de utilizator sau emailul există deja!"
        
        noul_user = {
            "id": len(utilizatori) + 1,
            "username": username,
            "email": email,
            "password_hash": password
        }
        utilizatori.append(noul_user)
        self.db.salveaza_date(self.db.utilizatori_file, utilizatori)
        return True, "Utilizator înregistrat cu succes!"


class FlightService:
    """Motorul de căutare și filtrare a zborurilor."""
    def __init__(self, db: JSONDatabaseManager):
        self.db = db

    def cauta_zboruri(self, plecare: str, destinatie: str, data: str) -> list[dict]:
        """Filtrează zborurile din zboruri.json după plecare, destinație și dată."""
        zboruri = self.db.citeste_date(self.db.zboruri_file)
        rezultate = [
            zbor for zbor in zboruri
            if zbor.get("aeroport_plecare") == plecare 
            and zbor.get("aeroport_sosire") == destinatie 
            and zbor.get("data_plecare") == data 
            and zbor.get("locuri_disponibile", 0) > 0
        ]
        return rezultate


class BookingService:
    """Validarea datelor și prevenirea overbooking-ului."""
    def __init__(self, db: JSONDatabaseManager):
        self.db = db

    @staticmethod
    def valideaza_email(email: str) -> bool:
        """Validare format email folosind Expresii Regulate (Regex)."""
        regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(regex, email))

    def genereaza_cod_bilet(self) -> str:
        """Generează o serie unică de 16 caractere alfanumerice."""
        caractere = string.ascii_uppercase + string.digits
        return ''.join(random.choice(caractere) for _ in range(16))

    def efectueaza_rezervare(self, flight_id: int, nume: str, email: str, locuri: int = 1) -> tuple[bool, str, Optional[str]]:
        # 1. Validare date introduse (Ciuca Diana-Maria)
        if not nume or not nume.strip():
            return False, "Numele pasagerului este obligatoriu!", None
        
        if not email or not self.valideaza_email(email):
            return False, "Formatul adresei de e-mail este invalid!", None

        # 2. Verificare disponibilitate locuri / Prevenire Overbooking (Tudoran Cezar-Dan)
        zboruri = self.db.citeste_date(self.db.zboruri_file)
        zbor_selectat = None

        for zbor in zboruri:
            if zbor["id"] == flight_id:
                zbor_selectat = zbor
                break

        if not zbor_selectat:
            return False, "Zborul selectat nu există!", None

        if zbor_selectat["locuri_disponibile"] < locuri:
            return False, f"Overbooking prevenit! Mai sunt disponibile doar {zbor_selectat['locuri_disponibile']} locuri.", None

        # 3. Scăderea locurilor și actualizarea fișierului zboruri.json
        zbor_selectat["locuri_disponibile"] -= locuri
        self.db.salveaza_date(self.db.zboruri_file, zboruri)

        # 4. Generare bilet și salvare în rezervari.json
        cod_bilet = self.genereaza_cod_bilet()
        rezervari = self.db.citeste_date(self.db.rezervari_file)

        o_noua_rezervare = {
            "id": len(rezervari) + 1,
            "flight_id": flight_id,
            "nume_pasager": nume,
            "email_pasager": email,
            "numar_locuri": locuri,
            "cod_bilet": cod_bilet,
            "status_plata": "CONFIRMAT",
            "detalii_zbor": {
                "numar_zbor": zbor_selectat["numar_zbor"],
                "plecare": zbor_selectat["aeroport_plecare"],
                "sosire": zbor_selectat["aeroport_sosire"],
                "data": zbor_selectat["data_plecare"],
                "ora": zbor_selectat["ora_plecare"],
                "pret": zbor_selectat["pret"]
            }
        }

        rezervari.append(o_noua_rezervare)
        self.db.salveaza_date(self.db.rezervari_file, rezervari)

        return True, "Rezervare efectuată cu succes!", cod_bilet


class TicketService:
    """Preluarea detaliilor biletului generat"""
    def __init__(self, db: JSONDatabaseManager):
        self.db = db

    def obtine_detalii_bilet(self, cod_bilet: str) -> Optional[dict]:
        """Caută un bilet salvat după seria unică de 16 caractere."""
        rezervari = self.db.citeste_date(self.db.rezervari_file)
        for rez in rezervari:
            if rez.get("cod_bilet") == cod_bilet:
                return rez
        return None
