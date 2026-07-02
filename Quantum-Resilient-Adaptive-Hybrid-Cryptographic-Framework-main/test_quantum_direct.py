from quantum.quantum_service import run_quantum_job
import time

print("Starting quantum job...")
start = time.time()
result = run_quantum_job()
end = time.time()
print(f"Completed in {end-start:.2f} seconds")
print(f"Result: {result}")
