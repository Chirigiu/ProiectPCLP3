from flask import Flask, request, jsonify, render_template, redirect, url_for, session
from database import JSONDatabaseManager
from services import AuthService, FlightService, BookingService, TicketService

# Inițializare aplicație Flask
app = Flask(__name__, template_folder='modul_plata', static_folder='modul_plata')
app.secret_key = "cheie_secreta_proiect_pclp3"
db = JSONDatabaseManager()
auth_service = AuthService(db)
flight_service = FlightService(db)
booking_service = BookingService(db)
ticket_service = TicketService(db)


@app.route('/')
def home():
    """Redirectionează pagina principală către formularul de rezervare."""
    return redirect(url_for('rezervare_page'))

@app.route('/rezervare')
def rezervare_page():
    """Afișează pagina de căutare și rezervare zbor (rezervare.html)."""
    return render_template('rezervare.html')

@app.route('/plata')
def plata_page():
    """Afișează pagina de confirmare și plată (plata.html)."""
    return render_template('plata.html')

@app.route('/bilet')
def bilet_page():
    """Afișează biletul final generat (bilet.html)."""
    return render_template('bilet.html')


@app.route('/api/login', methods=['POST'])
def api_login():
    """Autentificare"""
    data = request.json or {}
    username = data.get('username')
    password = data.get('password')

    user = auth_service.login_user(username, password)
    if user:
        session['user_id'] = user['id']
        session['username'] = user['username']
        return jsonify({"succes": True, "mesaj": "Autentificare reușită!"}), 200

    return jsonify({"succes": False, "mesaj": "Utilizator sau parolă incorectă!"}), 401


@app.route('/api/zboruri/cauta', methods=['GET'])
def api_cauta_zboruri():
    """Motor de căutare zboruri"""
    plecare = request.args.get('plecare')
    destinatie = request.args.get('destinatie')
    data = request.args.get('data')

    if plecare == destinatie:
        return jsonify({"succes": False, "mesaj": "Plecarea și destinația nu pot fi identice!"}), 400

    zboruri = flight_service.cauta_zboruri(plecare, destinatie, data)
    if not zboruri:
        return jsonify({"succes": True, "mesaj": "Niciun zbor găsit.", "zboruri": []}), 200

    return jsonify({"succes": True, "zboruri": zboruri}), 200


@app.route('/api/rezervare/creaza', methods=['POST'])
def api_creaza_rezervare():
    """Validare date & Prevenire Overbooking"""
    data = request.json or {}
    flight_id = int(data.get('flight_id', 1))
    nume = data.get('nume')
    email = data.get('email')
    locuri = int(data.get('locuri', 1))

    succes, mesaj, cod_bilet = booking_service.efectueaza_rezervare(flight_id, nume, email, locuri)

    if not succes:
        return jsonify({"succes": False, "mesaj": mesaj}), 400

    # Cerința 4: Simulare trimitere e-mail confirmare (Responsabil: Chirigiu Stefan Alexandru)
    print(f"[E-MAIL SIMULAT] Confirmare trimisă către: {email} | Cod Bilet: {cod_bilet}")

    return jsonify({"succes": True, "mesaj": mesaj, "cod_bilet": cod_bilet}), 200


@app.route('/api/bilet/<cod_bilet>', methods=['GET'])
def api_detalii_bilet(cod_bilet):
    """Vizualizare bilet generat"""
    bilet = ticket_service.obtine_detalii_bilet(cod_bilet)
    if not bilet:
        return jsonify({"succes": False, "mesaj": "Biletul nu a fost găsit!"}), 404

    return jsonify({"succes": True, "bilet": bilet}), 200


if __name__ == '__main__':
    app.run(debug=True, port=5000)
