#Requires -Version 5.1
[CmdletBinding()]
param(
    [string]$ConfigPath = '',

    [string]$ManifestPath,

    [string]$OutputRoot,

    [ValidateSet('B1', 'B2')]
    [string[]]$SampleIds,

    [int]$TimeoutSeconds = 0
)

$ErrorActionPreference = 'Stop'
if (-not $ConfigPath) {
    $ConfigPath = Join-Path $PSScriptRoot '../configs/tv4/week2-run.json'
}
$repoRoot = Split-Path -Parent $PSScriptRoot
$config = Get-Content -LiteralPath $ConfigPath -Raw | ConvertFrom-Json
if ($config.schema -ne 'tv4-week2-run-config/1.0') {
    throw 'Config schema không được hỗ trợ.'
}

if (-not $ManifestPath) { $ManifestPath = [string]$config.manifest_path }
if (-not $OutputRoot) { $OutputRoot = [string]$config.output_root }
if (-not $SampleIds) { $SampleIds = @($config.sample_ids) }
if ($TimeoutSeconds -eq 0) { $TimeoutSeconds = [int]$config.timeout_seconds }
if ($TimeoutSeconds -lt 1 -or $TimeoutSeconds -gt 300) {
    throw 'TimeoutSeconds phải nằm trong khoảng 1..300.'
}
if (-not $SampleIds -or @($SampleIds | Select-Object -Unique).Count -ne $SampleIds.Count) {
    throw 'Config phải chọn ít nhất một mẫu và không lặp sample ID.'
}

function Resolve-RepoPath([string]$Path) {
    if ([IO.Path]::IsPathRooted($Path)) { return [IO.Path]::GetFullPath($Path) }
    return [IO.Path]::GetFullPath((Join-Path $repoRoot $Path))
}

$ManifestPath = Resolve-RepoPath $ManifestPath
$OutputRoot = Resolve-RepoPath $OutputRoot
$manifest = Import-Csv -LiteralPath $ManifestPath
$runnerPath = Join-Path $PSScriptRoot 'run-experiment.ps1'

$selectedSamples = foreach ($sampleId in $SampleIds) {
    $sampleRows = @($manifest | Where-Object { $_.role -eq $sampleId })
    if ($sampleRows.Count -ne 1) {
        throw "Manifest phải có đúng một dòng cho $sampleId."
    }

    $sample = $sampleRows[0]
    if ($sample.sha256 -notmatch '^[0-9a-fA-F]{64}$' -or -not $sample.binary_path) {
        throw "Manifest thiếu SHA-256 hoặc binary_path hợp lệ cho $sampleId."
    }

    $binaryPath = Resolve-RepoPath $sample.binary_path
    if (-not (Test-Path -LiteralPath $binaryPath -PathType Leaf)) {
        throw "Không tìm thấy binary $sampleId tại $binaryPath."
    }

    $actualHash = (Get-FileHash -LiteralPath $binaryPath -Algorithm SHA256).Hash
    if ($actualHash -ne $sample.sha256) {
        throw "SHA-256 của $sampleId không khớp evaluation/manifest.csv."
    }

    [pscustomobject]@{
        SampleId = $sampleId
        BinaryPath = (Get-Item -LiteralPath $binaryPath).FullName
        Sha256 = $sample.sha256
    }
}

foreach ($sample in $selectedSamples) {
    Write-Output "Running $($sample.SampleId) ($($sample.Sha256))"
    $runArguments = @{
        SampleId = $sample.SampleId
        Binary = $sample.BinaryPath
        Sha256 = $sample.Sha256
        TimeoutSeconds = $TimeoutSeconds
        OutputRoot = $OutputRoot
    }
    & $runnerPath @runArguments
}
