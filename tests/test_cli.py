# Copyright (c) 2026 Rayyan Anwar
from cace_cli import main

def test_cli_help_runs(capsys):
    assert main([]) == 0
    assert "CACE Terminal Intelligence" in capsys.readouterr().out

def test_cli_workload_list(capsys):
    assert main(["workload", "list"]) == 0
    assert "Everyday productivity" in capsys.readouterr().out

def test_cli_json_scan(capsys):
    assert main(["--json", "scan"]) == 0
    import json
    payload=json.loads(capsys.readouterr().out)
    assert payload["compute_backend"] in ("CPU", "CUDA", "DirectML")
