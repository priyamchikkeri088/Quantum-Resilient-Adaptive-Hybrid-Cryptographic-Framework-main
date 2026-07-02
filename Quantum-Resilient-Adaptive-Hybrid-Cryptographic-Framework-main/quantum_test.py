if __name__ == "__main__":
    from qiskit_ibm_runtime import QiskitRuntimeService

    # connect to IBM Quantum
    service = QiskitRuntimeService()

    # get list of backends
    backends = service.backends()

    print("Available Quantum Computers:")
    for backend in backends:
        print(backend)