from dataclasses import dataclass
from typing import Optional

@dataclass
class User:
    """Structură utilizată în modulul Autentificare."""
    id: Optional[int]
    username: str
    email: str
    password_hash: str

@dataclass
class Flight:
    """Structură utilizată în modulul Motor de Căutare și Filtrare."""
    id: int
    numar_zbor: str
    aeroport_plecare: str
    aeroport_sosire: str
    data_plecare: str
    ora_plecare: str
    locuri_disponibile: int
    pret: float

@dataclass
class Booking:
    """Structură utilizată în modulul Formular Pasageri, Plată și Bilet."""
    id: Optional[int]
    flight_id: int
    nume_pasager: str
    email_pasager: str
    numar_locuri: int
    cod_bilet: str
  
    status_plata: str
