from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime import QiskitRuntimeService, Sampler

# Connect to IBM Quantum
service = QiskitRuntimeService()

# Choose least busy quantum computer
backend = service.least_busy()

print("Using backend:", backend)

# Create quantum circuit
qc = QuantumCircuit(2)

qc.h(0)
qc.cx(0,1)

qc.measure_all()

# Convert circuit to backend supported instructions
qc_transpiled = transpile(qc, backend)

# Run circuit
sampler = Sampler(backend)

job = sampler.run([qc_transpiled])

result = job.result()

# Extract measurement results
counts = result[0].data.meas.get_counts()

print("Quantum Result Counts:")
print(counts)