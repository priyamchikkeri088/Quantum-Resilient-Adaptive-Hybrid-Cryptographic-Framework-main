import time
try:
    import psutil
except Exception:
    psutil = None

def measure_function(func, *args, **kwargs):
    t0 = time.perf_counter()
    res = func(*args, **kwargs)
    t1 = time.perf_counter()
    return {
        'result': res,
        'time_seconds': t1 - t0
    }

def system_metrics():
    if psutil is None:
        return {'cpu_percent': None, 'memory_mb': None}
    proc = psutil.Process()
    return {
        'cpu_percent': psutil.cpu_percent(interval=0.1),
        'memory_mb': proc.memory_info().rss / (1024*1024)
    }
import time


def measure_execution(func, *args, **kwargs):
    """Measure execution time for a callable."""
    start = time.perf_counter()
    result = func(*args, **kwargs)
    end = time.perf_counter()
    return {
        "result": result,
        "duration_seconds": end - start,
    }


def sample_workload(iterations: int = 100000):
    """Perform a sample workload for benchmarking."""
    total = 0
    for i in range(iterations):
        total += i
    return total
