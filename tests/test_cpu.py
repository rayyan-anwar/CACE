# Copyright (c) 2026 Rayyan Anwar
import numpy as np
from cpu_engine.compute import matmul, vector_add, reduction, elementwise, timed_matmul

def test_cpu_operations():
    a=np.array([[1,2],[3,4]],dtype=np.float32)
    assert np.allclose(matmul(a,a), [[7,10],[15,22]])
    assert np.allclose(vector_add(a,a), a*2)
    assert reduction(a)==10
    assert elementwise(np.array([0.0])).shape==(1,)

def test_cpu_benchmark_real_measurement():
    r=timed_matmul(32,1)
    assert r["seconds"] > 0 and r["gflops"] > 0 and r["backend"]=="CPU"
