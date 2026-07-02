#!/usr/bin/env python
import sys

print("Python version:", sys.version)
print()

try:
    print("1. Importing flask...")
    from flask import Flask, request, jsonify, send_from_directory
    print("   OK")
except Exception as e:
    print(f"   FAILED: {e}")
    sys.exit(1)

try:
    print("2. Importing adaptive_selector...")
    from adaptive_selector import select_algorithm
    print("   OK")
except Exception as e:
    print(f"   FAILED: {e}")
    sys.exit(1)

try:
    print("3. Importing quantum.quantum_service...")
    from quantum.quantum_service import run_quantum_job
    print("   OK")
except Exception as e:
    print(f"   FAILED: {e}")
    sys.exit(1)

try:
    print("4. Importing crypto_modules...")
    from crypto_modules import aes_module, rsa_module, kyber_module
    print("   OK")
except Exception as e:
    print(f"   FAILED: {e}")
    sys.exit(1)

print("\nAll imports successful!")
print("Testing select_algorithm('high'):", select_algorithm('high'))
