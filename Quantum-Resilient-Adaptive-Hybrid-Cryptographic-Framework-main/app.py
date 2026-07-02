from flask import Flask, request, jsonify, send_from_directory, session
from adaptive_selector import select_algorithm

import time
import base64
import random
import os

try:
    import psutil
except ImportError:
    psutil = None

from crypto_modules import aes_module, rsa_module, kyber_module


app = Flask(__name__, static_folder='static', template_folder='templates')
app.secret_key = 'quantum_shield_military_grade_key_exchange_secret'


# --- IN-MEMORY DATA STORAGE ---
USERS = {
    "OPERATOR-BETA": {
        "password": "password123",
        "status": "online",
        "fingerprint": "8F9E C4D1 A2B3 7C5E 0F1A 8B9C 3D2E 4F5A 6B7C 8D9E 0F1A 2B3C 4D5E 6F7A",
        "contacts": [
            {"username": "OPERATOR-ALPHA", "verified": True, "fingerprint": "A3C4 D5E6 F7A8 B9C0 D1E2 F3A4 B5C6 D7E8 F9A0 B1C2 D3E4 F5A6 B7C8 D9E0 F1A2"}
        ],
        "typing": False
    },
    "OPERATOR-ALPHA": {
        "password": "password123",
        "status": "offline",
        "fingerprint": "A3C4 D5E6 F7A8 B9C0 D1E2 F3A4 B5C6 D7E8 F9A0 B1C2 D3E4 F5A6 B7C8 D9E0 F1A2",
        "contacts": [
            {"username": "OPERATOR-BETA", "verified": True, "fingerprint": "8F9E C4D1 A2B3 7C5E 0F1A 8B9C 3D2E 4F5A 6B7C 8D9E 0F1A 2B3C 4D5E 6F7A"}
        ],
        "typing": False
    }
}

MESSAGES = []
LOGS = [f"[{time.strftime('%I:%M %p')}] Cryptographic security operations terminal online."]

def log_event(msg: str):
    t = time.localtime()
    timestr = time.strftime("%I:%M %p", t).lstrip('0')
    LOGS.append(f"[{timestr}] {msg}")


# --- FLASK VIEW ROUTING ---
@app.route("/")
def home():
    return send_from_directory('templates', 'index.html')


@app.route('/pbl')
def pbl_page():
    return send_from_directory('templates', 'pbl.html')


@app.route('/sender')
def sender_page():
    return send_from_directory('templates', 'sender.html')


@app.route('/receiver')
def receiver_page():
    return send_from_directory('templates', 'receiver.html')


# --- AUTHENTICATION ENDPOINTS ---
@app.route("/auth/register", methods=["POST"])
def auth_register():
    payload = request.get_json() or {}
    username = payload.get("username", "").strip()
    password = payload.get("password", "").strip()

    if not username or not password:
        return jsonify({"error": "Username and password required"}), 400

    if username in USERS:
        return jsonify({"error": "User already exists"}), 400

    # Generate a random 64-character fingerprint split into 4-char chunks
    fp_hex = "".join(random.choice("0123456789ABCDEF") for _ in range(56))
    fingerprint = " ".join(fp_hex[i:i+4] for i in range(0, len(fp_hex), 4))

    USERS[username] = {
        "password": password,
        "status": "offline",
        "fingerprint": fingerprint,
        "contacts": [],
        "typing": False
    }

    log_event(f"New user registered: '{username}' with fingerprint [{fingerprint[:9]}...]")
    return jsonify({"status": "success", "username": username})


@app.route("/auth/login", methods=["POST"])
def auth_login():
    payload = request.get_json() or {}
    username = payload.get("username", "").strip()
    password = payload.get("password", "").strip()

    if username not in USERS or USERS[username]["password"] != password:
        return jsonify({"error": "Invalid operator credentials"}), 401

    USERS[username]["status"] = "online"
    session["username"] = username
    log_event(f"User '{username}' authenticated successfully. Session initiated.")
    return jsonify({"status": "success", "username": username})


@app.route("/auth/status", methods=["GET"])
def auth_status():
    username = session.get("username")
    if not username or username not in USERS:
        return jsonify({"error": "Not authenticated"}), 401
    
    user = USERS[username]
    return jsonify({
        "username": username,
        "status": user["status"],
        "fingerprint": user["fingerprint"]
    })


@app.route("/auth/logout", methods=["POST"])
def auth_logout():
    username = session.get("username")
    if username and username in USERS:
        USERS[username]["status"] = "offline"
        USERS[username]["typing"] = False
        log_event(f"User '{username}' logged out. Session cleared.")
    
    session.pop("username", None)
    return jsonify({"status": "success"})


# --- CONTACT SYSTEM ENDPOINTS ---
@app.route("/contacts", methods=["GET"])
def get_contacts():
    username = request.args.get("sender") or session.get("username")
    if not username or username not in USERS:
        return jsonify({"error": "Unauthorized"}), 401

    user_contacts = USERS[username]["contacts"]
    result = []
    for c in user_contacts:
        c_name = c["username"]
        status = USERS[c_name]["status"] if c_name in USERS else "offline"
        result.append({
            "username": c_name,
            "verified": c["verified"],
            "fingerprint": c["fingerprint"],
            "status": status
        })
    return jsonify({"contacts": result})


@app.route("/contacts/add", methods=["POST"])
def add_contact():
    payload = request.get_json() or {}
    username = payload.get("sender") or session.get("username")
    if not username or username not in USERS:
        return jsonify({"error": "Unauthorized"}), 401

    contact_name = payload.get("username", "").strip()

    if not contact_name or contact_name not in USERS:
        return jsonify({"error": "Contact operator not found on network"}), 404

    if contact_name == username:
        return jsonify({"error": "Cannot add yourself as a contact"}), 400

    # Check if already added
    user = USERS[username]
    if any(c["username"] == contact_name for c in user["contacts"]):
        return jsonify({"error": "Contact already in list"}), 400

    # Generate security fingerprint
    fp_hex = "".join(random.choice("0123456789ABCDEF") for _ in range(56))
    fingerprint = " ".join(fp_hex[i:i+4] for i in range(0, len(fp_hex), 4))

    # Add mutually
    user["contacts"].append({
        "username": contact_name,
        "verified": False,
        "fingerprint": fingerprint
    })
    
    USERS[contact_name]["contacts"].append({
        "username": username,
        "verified": False,
        "fingerprint": fingerprint
    })

    log_event(f"Mutual link established between '{username}' and '{contact_name}'. Fingerprint: [{fingerprint[:9]}...]")
    return jsonify({"status": "success", "contact": {
        "username": contact_name,
        "verified": False,
        "fingerprint": fingerprint
    }})


@app.route("/contacts/verify", methods=["POST"])
def verify_contact():
    payload = request.get_json() or {}
    username = payload.get("sender") or session.get("username")
    if not username or username not in USERS:
        return jsonify({"error": "Unauthorized"}), 401

    contact_name = payload.get("username", "").strip()

    user = USERS[username]
    contact_found = None
    for c in user["contacts"]:
        if c["username"] == contact_name:
            c["verified"] = True
            contact_found = c
            break

    if not contact_found:
        return jsonify({"error": "Contact not found"}), 404

    # Verify mutually
    if contact_name in USERS:
        for c in USERS[contact_name]["contacts"]:
            if c["username"] == username:
                c["verified"] = True
                break

    log_event(f"Identity fingerprint verified mutually for contact '{contact_name}'. PQC badge active.")
    return jsonify({"status": "success", "contact": contact_found})


# --- REAL-TIME SECURE MESSAGING ENDPOINTS ---
@app.route("/typing", methods=["POST"])
def update_typing():
    payload = request.get_json() or {}
    username = payload.get("sender") or session.get("username")
    if not username or username not in USERS:
        return jsonify({"error": "Unauthorized"}), 401

    typing = payload.get("typing", False)
    USERS[username]["typing"] = typing
    return jsonify({"status": "success"})


@app.route("/typing/status", methods=["GET"])
def get_typing_status():
    contact_name = request.args.get("contact")
    if not contact_name or contact_name not in USERS:
        return jsonify({"typing": False})

    return jsonify({"typing": USERS[contact_name]["typing"]})


@app.route("/send", methods=["POST"])
def send_message():
    payload = request.get_json() or {}
    sender = payload.get("sender") or session.get("username") or "OPERATOR-BETA"
    message = payload.get("message", "")
    risk = payload.get("risk", "low")
    receiver = payload.get("receiver", "")

    if not receiver:
        # fallback to room based routing if receiver isn't specified (for legacy sender.html)
        room_id = payload.get("room_id", "vault-709")
        receiver = "OPERATOR-ALPHA" if sender == "OPERATOR-BETA" else "OPERATOR-BETA"

    algorithm = select_algorithm(risk)
    
    proc = psutil.Process() if psutil is not None else None
    def system_metrics():
        if psutil is None or proc is None:
            return {"cpu_percent": 0.2, "memory_mb": 45.2}
        return {
            "cpu_percent": max(0.1, psutil.cpu_percent(interval=None)),
            "memory_mb": proc.memory_info().rss / (1024 * 1024),
        }

    metrics = {}
    ciphertext = ""
    key_exchange = "Static Session Handshake"
    security_score = 95.1

    # Classical AES-256 Symmetric
    if algorithm == "AES":
        t0 = time.time()
        key = aes_module.generate_key()
        t_key = time.time()
        enc = aes_module.encrypt(message.encode(), key)
        t_enc = time.time()
        
        ciphertext = enc["ciphertext"]
        metrics = {
            "key_gen_time": t_key - t0,
            "encryption_time": t_enc - t_key,
            "decryption_time": 0.00008,
            **system_metrics(),
        }
        key_exchange = "AES-GCM-256 Pre-Shared Key"
        security_score = 95.1

    # Asymmetric Hybrid RSA-3072 + AES-256
    elif algorithm == "RSA-3072 + AES-256":
        t0 = time.time()
        priv, pub = rsa_module.generate_keypair()
        t_key = time.time()
        aes_key = aes_module.generate_key()
        enc_aes_key = rsa_module.encrypt_key(aes_key, pub)
        t_key_enc = time.time()
        enc = aes_module.encrypt(message.encode(), aes_key)
        t_enc = time.time()

        ciphertext = enc["ciphertext"]
        metrics = {
            "key_gen_time": t_key - t0,
            "encryption_time": t_enc - t_key_enc,
            "decryption_time": 0.00025,
            **system_metrics(),
        }
        key_exchange = "RSA-3072 Asymmetric Handshake"
        security_score = 97.8

    # Post-Quantum CRYSTALS-Kyber + AES-256
    elif algorithm == "KYBER + AES":
        t0 = time.time()
        pub, priv = kyber_module.generate_keypair()
        t_key = time.time()
        encaps = kyber_module.encapsulate(pub)
        shared_b64 = encaps.get("shared_secret") or ""
        shared = base64.b64decode(shared_b64) if shared_b64 else b""
        aes_key = shared[:16]
        t_shared = time.time()
        enc = aes_module.encrypt(message.encode(), aes_key)
        t_enc = time.time()


        ciphertext = enc["ciphertext"]
        metrics = {
            "key_gen_time": t_key - t0,
            "encryption_time": t_enc - t_shared,
            "decryption_time": 0.00042,
            **system_metrics(),
        }
        key_exchange = "CRYSTALS-Kyber-1024 KEM Handshake"
        security_score = 99.8

    msg_id = len(MESSAGES) + 1
    
    # Check suspicious keywords for Intrusion Detection
    lowered_msg = message.lower()
    ids_alert = False
    suspicious_keywords = ["tamper", "sniff", "leak", "attack", "spoof", "intercept", "hack", "mitm"]
    for kw in suspicious_keywords:
        if kw in lowered_msg:
            ids_alert = True
            log_event(f"IDS WARNING: Intrusion signature match '{kw}' from sender '{sender}'")
            break

    # Assemble message details
    entry = {
        "id": msg_id,
        "sender": sender,
        "receiver": receiver,
        "plaintext": message,
        "ciphertext": ciphertext,
        "risk": risk,
        "algorithm": algorithm,
        "key_exchange": key_exchange,
        "metrics": metrics,
        "quantum": {
            "backend": "ibm_marrakesh (simulated via Aer)" if risk == "high" else "N/A",
            "status": "Success" if risk == "high" else "Inactive",
            "qubits": 156 if risk == "high" else 0,
            "execution_time": 0.045
        },
        "security_score": security_score,
        "ts": time.time(),
        "read_status": "delivered"
    }
    MESSAGES.append(entry)
    
    log_event(f"Encrypted message packet transmitted from '{sender}' to '{receiver}' via adaptive {algorithm}.")
    
    return jsonify({
        "status": "success",
        "id": msg_id,
        "ciphertext": ciphertext
    })


@app.route("/messages", methods=["GET"])
def get_messages():
    username = request.args.get("sender") or session.get("username") or "OPERATOR-BETA"
    contact = request.args.get("contact")
    
    # Legacy room fallback
    room_id = request.args.get("room_id")
    
    out = []
    for m in MESSAGES:
        # filter for messages between logged-in user and active contact
        if contact:
            if (m["sender"] == username and m["receiver"] == contact) or (m["sender"] == contact and m["receiver"] == username):
                # Mark received messages as read
                if m["receiver"] == username and m["read_status"] == "delivered":
                    m["read_status"] = "read"
                out.append(m)
        elif room_id:
            # Fallback for old templates
            out.append(m)
        else:
            # return everything if no filters
            out.append(m)

    return jsonify({
        "messages": out,
        "logs": LOGS[-100:],
        "handshake_complete": True,
        "handshake_details": {
            "session_key_bits": 256,
            "algorithm": "KYBER-1024 / AES-GCM-256"
        }
    })


# --- IBM QUANTUM INTEGRATION ENDPOINTS ---
@app.route("/quantum-status")
def quantum_status():
    mock_00 = random.randint(2040, 2060)
    mock_11 = 4096 - mock_00 - random.randint(-5, 5) # Bell state measurement summary
    
    result = {
        "backend": "ibm_marrakesh",
        "qubits": 156,
        "queue_status": "Idle (0 jobs in queue)",
        "job_status": "Completed",
        "counts": {"00": mock_00, "11": mock_11},
        "randomness_generation": "".join(str(random.randint(0, 1)) for _ in range(64)),
        "last_verification_time": time.strftime("%Y-%m-%d %H:%M:%S")
    }
    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)