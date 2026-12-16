<#
.SYNOPSIS
  Runs the locked detectors on the chosen splits, evaluates them, and copies the
  raw features, predictions and result tables into evidence/.
.EXAMPLE
  pwsh -NoProfile -File scripts/tv2-evaluate-all.ps1 -Splits 'dev,test,probe'
.EXAMPLE
  # Official split and labels published by TV4 (E1, E2 in 'diagnostic')
  pwsh -NoProfile -File scripts/tv2-evaluate-all.ps1 -Splits 'dev,test,diagnostic' -Manifest configs/tv2/manifest-official-tv4.csv -Truth evaluation/ground-truth.csv -Tag tv4split
#>
param(
    [string[]]$Splits = @('dev', 'test', 'probe'),
    [string]$Lock = 'configs/tv2/locks/rule-lock-1.0.1.json',
    [string]$Manifest = 'configs/tv2/manifest-provisional.csv',
    [string]$Truth = 'configs/tv2/ground-truth-provisional.csv',
    [string]$Tag = ''
)
$ErrorActionPreference = 'Stop'
$Splits = @($Splits | ForEach-Object { $_ -split ',' } | Where-Object { $_ })
$root = Split-Path $PSScriptRoot -Parent
Set-Location $root
$python = Join-Path $root 'artifacts/tools/venv/Scripts/python.exe'
$targets = @{ dev = 'evidence/G2/TV2/G2-TV2-01/runs'; test = 'evidence/G3/TV2/G3-TV2-01/runs'; diagnostic = 'evidence/G3/TV2/G3-TV2-01/runs'; probe = 'evidence/G3/TV2/G3-TV2-01/runs' }
& $python detectors/tv2/tv2freeze.py verify $Lock
if ($LASTEXITCODE -ne 0) { throw 'The rule lock does not match the current files.' }
foreach ($split in $Splits) {
    $runArgs = @('detectors/tv2/tv2run.py', '--split', $split, '--lock', $Lock, '--manifest', $Manifest)
    if ($Tag) { $runArgs += @('--tag', $Tag) }
    $run = (& $python @runArgs | Select-Object -Last 1)
    if ($LASTEXITCODE -ne 0) { throw "Run failed for split $split" }
    & $python detectors/tv2/tv2evaluate.py $run --truth $Truth --manifest $Manifest | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Evaluation failed for split $split" }
    $target = Join-Path $targets[$split] (Split-Path $run -Leaf)
    New-Item -ItemType Directory -Force $target | Out-Null
    Copy-Item (Join-Path $run '*') $target -Recurse -Force
    Write-Host "$split -> $target"
}
