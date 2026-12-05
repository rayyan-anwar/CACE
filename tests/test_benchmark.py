import pytest

from benchmark.runner import run_matmul, run_vector


def test_benchmark_cpu_path():
    result = run_matmul(32, 1, try_cuda=False)
    assert len(result["results"]) == 1
    assert result["results"][0]["seconds"] > 0
    assert result["results"][0]["repeats"] == 1


def test_vector_benchmark():
    result = run_vector(1000, 1)
    assert result["seconds"] > 0
    assert result["size"] == 1000
    assert result["best_seconds"] <= result["worst_seconds"]


def test_matrix_limit():
    with pytest.raises(ValueError):
        run_matmul(2)


@pytest.mark.parametrize("repeats", [0, -1])
def test_benchmarks_reject_nonpositive_repeats(repeats):
    with pytest.raises(ValueError, match="Repeats|repeats"):
        run_matmul(32, repeats, try_cuda=False)
    with pytest.raises(ValueError, match="Repeats|repeats"):
        run_vector(100, repeats)
