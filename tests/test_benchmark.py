import pytest
from benchmark.runner import run_matmul, run_vector

def test_benchmark_cpu_path():
    r=run_matmul(32,1,try_cuda=False)
    assert len(r["results"])==1
    assert r["results"][0]["seconds"]>0

def test_vector_benchmark():
    r=run_vector(1000,1)
    assert r["seconds"]>0
    assert r["size"]==1000

def test_matrix_limit():
    with pytest.raises(ValueError): run_matmul(2)
