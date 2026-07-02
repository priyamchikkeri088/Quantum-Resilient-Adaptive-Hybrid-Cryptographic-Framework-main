from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

# create quantum circuit
qc = QuantumCircuit(2,2)

# apply quantum gates
qc.h(0)        # Hadamard gate
qc.cx(0,1)     # CNOT gate

# measurement
qc.measure([0,1],[0,1])

# choose simulator
simulator = AerSimulator()

# compile circuit
compiled = transpile(qc, simulator)

# run simulation
job = simulator.run(compiled, shots=1024)

result = job.result()

counts = result.get_counts()

print("Simulation Result:")
print(counts)