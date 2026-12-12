# Copyright (c) 2026 Rayyan Anwar
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$dist = Join-Path $root "dist"
$stage = Join-Path $env:TEMP ("CACE-portable-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Force -Path $dist, $stage | Out-Null

$items = @(
  "app.py", "cace_cli.py", "pyproject.toml", "README.md", "LICENSE", "AUTHORSHIP.md",
  "requirements-cpu.txt", "requirements-ai.txt", "requirements-directml.txt", "setup_cace.bat", "run_cace.bat", "start_cace.bat", "start_cace_directml.bat", "start_cace.sh",
  "ai_engine", "benchmark", "core", "cpu_engine", "cuda_engine",
  "dashboard", "directml_engine", "docs", "monitoring", "reports", "web"
)
foreach ($item in $items) {
  $source = Join-Path $root $item
  if (-not (Test-Path $source)) { throw "Required release file is missing: $item" }
  Copy-Item -Path $source -Destination $stage -Recurse -Force
}
@"
CACE
Project author: Rayyan Anwar
Copyright (c) 2026 Rayyan Anwar

Double-click start_cace.bat to create the CPU environment and launch the dashboard.
Double-click start_cace_directml.bat for optional DirectML GPU support (Python 3.11).
Alternatively run setup_cace.bat, then run_cace.bat.
CLI source is included in cace_cli.py and pyproject.toml; install it separately with pipx as documented in README.md.
This is a portable source bundle, not a signed native installer.
"@ | Set-Content -Path (Join-Path $stage "CACE-AUTHOR.txt") -Encoding UTF8

$zip = Join-Path $dist "CACE-portable-source.zip"
if (Test-Path $zip) { Remove-Item $zip -Force }
Compress-Archive -Path (Join-Path $stage "*") -DestinationPath $zip -CompressionLevel Optimal
$hash = (Get-FileHash -Path $zip -Algorithm SHA256).Hash.ToLowerInvariant()
"$hash  CACE-portable-source.zip" | Set-Content -Path (Join-Path $dist "CACE-portable-source.zip.sha256") -Encoding ASCII
Remove-Item $stage -Recurse -Force
Write-Host "Created $zip"
Write-Host "SHA256 $hash"
