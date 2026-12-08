#Requires -Version 7.0
[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [ValidateSet('B1', 'B2', 'P1')]
    [string]$SampleId,

    [Parameter(Mandatory)]
    [string]$Binary,

    [Parameter(Mandatory)]
    [ValidatePattern('^[0-9a-fA-F]{64}$')]
    [string]$Sha256,

    [ValidateRange(1, 300)]
    [int]$TimeoutSeconds = 10,

    [string]$OutputRoot = (Join-Path $PSScriptRoot '../artifacts/runs/tv4')
)

$ErrorActionPreference = 'Stop'
$executable = Get-Item -LiteralPath $Binary
if ($executable.PSIsContainer -or $executable.Extension -ne '.exe') {
    throw 'Binary phải là một tệp .exe của bộ mẫu marker.'
}
$hash = (Get-FileHash -LiteralPath $executable.FullName -Algorithm SHA256).Hash
if ($hash -ne $Sha256) {
    throw "SHA-256 không khớp manifest cho $SampleId."
}

$now = [DateTimeOffset]::UtcNow
$runId = $now.ToString('yyyyMMddTHHmmssfffZ') + '-' + [Guid]::NewGuid().ToString('N')
$null = New-Item -ItemType Directory -Path $OutputRoot -Force
$runDir = (New-Item -ItemType Directory -Path (Join-Path $OutputRoot $runId)).FullName
$stdoutPath = Join-Path $runDir 'stdout.log'
$stderrPath = Join-Path $runDir 'stderr.log'
$metadata = [ordered]@{
    schema = 'tv4-run/1.0'
    run_id = $runId
    sample_id = $SampleId
    sha256 = $hash
    started_at_utc = $now.ToString('o')
    timeout_seconds = $TimeoutSeconds
    status = 'launch_failed'
    exit_code = $null
    duration_ms = $null
    pid = $null
    marker_sha256 = $null
    stdout = 'stdout.log'
    stderr = 'stderr.log'
    error = $null
}

$process = $null
$stopwatch = [Diagnostics.Stopwatch]::StartNew()
try {
    $process = Start-Process -FilePath $executable.FullName -WorkingDirectory $runDir `
        -WindowStyle Hidden -RedirectStandardOutput $stdoutPath `
        -RedirectStandardError $stderrPath -PassThru
    $metadata.pid = $process.Id
    if ($process.WaitForExit($TimeoutSeconds * 1000)) {
        $metadata.status = 'exited'
        $metadata.exit_code = $process.ExitCode
    } else {
        $metadata.status = 'timed_out'
        try {
            $process.Kill($true)
        } catch [InvalidOperationException] {
            if (-not $process.HasExited) { throw }
        }
        if (-not $process.WaitForExit(5000)) {
            throw 'Tiến trình chưa xác nhận đã dừng sau timeout.'
        }
    }
} catch {
    if ($null -ne $metadata.pid) {
        $metadata.status = 'runner_failed'
    }
    $metadata.error = $_.Exception.Message
    throw
} finally {
    $stopwatch.Stop()
    $metadata.duration_ms = $stopwatch.ElapsedMilliseconds
    if ($null -ne $process) { $process.Dispose() }
    $markerPath = Join-Path $runDir 'marker.txt'
    if (Test-Path -LiteralPath $markerPath -PathType Leaf) {
        $metadata.marker_sha256 = (Get-FileHash -LiteralPath $markerPath -Algorithm SHA256).Hash
    }
    $metadata | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $runDir 'run.json') -Encoding utf8
}

Write-Output $runDir
