# Quantum-Resilient Adaptive Hybrid Cryptographic Framework

This project demonstrates a small web dashboard that selects cryptographic algorithms adaptively (AES-256, RSA-3072+AES-256, Kyber+AES simulated), performs encryption, and reports performance metrics including timing and system usage.

Quick start

1. Create a virtual environment and activate it.
2. Install requirements:

```bash
pip install -r requirements.txt
```

3. Run the Flask app:

```bash
python app.py
```

4. Open the dashboard in your browser at `http://127.0.0.1:5000/`.

Notes

- Kyber is simulated in `crypto_modules/kyber_module.py` for demonstration purposes.
- If `pycryptodome` or `cryptography` aren't installed, the code will fall back to simple placeholders (not secure). Install dependencies for realistic behavior.
- The `quantum_status` endpoint uses your IBM Quantum configuration if available.
