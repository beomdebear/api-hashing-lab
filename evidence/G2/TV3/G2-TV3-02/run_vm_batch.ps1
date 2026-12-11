param(
    [Parameter(Mandatory = $true)][string]$BinaryRoot,
    [Parameter(Mandatory = $true)][string]$BuildManifest,
    [Parameter(Mandatory = $true)][string]$BatchDirectory
)

$ErrorActionPreference = 'Stop'
$samples = @('B1', 'B2', 'P1', 'P2', 'P3', 'P4', 'P5', 'E1', 'E2')
$manifestRows = Import-Csv -LiteralPath $BuildManifest
$verified = @{}
foreach ($sample in $samples) {
    $entries = @($manifestRows | Where-Object { $_.sample_id -eq $sample })
    if ($entries.Count -ne 1) { throw "Expected one manifest row for $sample" }
    $exe = (Resolve-Path -LiteralPath (Join-Path $BinaryRoot "$sample\$sample.exe")).Path
    $sha256 = (Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash
    if ($sha256 -ne $entries[0].sha256) { throw "SHA-256 mismatch for $exe" }
    $verified[$sample] = @{ Exe = $exe; Sha256 = $sha256 }
}

$batch = (New-Item -ItemType Directory -Path $BatchDirectory).FullName
$summary = Join-Path $batch 'run-summary.csv'
foreach ($sample in $samples) {
    $runId = "$($sample)_$([DateTimeOffset]::Now.ToString('yyyyMMdd-HHmmss-fff'))"
    $runDirectory = (New-Item -ItemType Directory -Path (Join-Path $batch $runId)).FullName
    $info = [Diagnostics.ProcessStartInfo]::new()
    $info.FileName = $verified[$sample].Exe
    $info.WorkingDirectory = $runDirectory
    $info.UseShellExecute = $false
    $info.CreateNoWindow = $true
    $started = [DateTimeOffset]::Now
    $process = [Diagnostics.Process]::Start($info)
    try {
        $pidObserved = $process.Id
        $process.WaitForExit()
        $finished = [DateTimeOffset]::Now
        $exitCode = $process.ExitCode
    } finally {
        $process.Dispose()
    }
    $runStatus = if ($exitCode -eq 0) { 'exit_zero' } else { 'exit_nonzero' }
    [pscustomobject]@{
        run_id = $runId
        sample_id = $sample
        sha256 = $verified[$sample].Sha256
        start_time = $started.ToString('o')
        end_time = $finished.ToString('o')
        pid = $pidObserved
        exit_code = $exitCode
        marker_created = Test-Path -LiteralPath (Join-Path $runDirectory 'marker.txt') -PathType Leaf
        run_status = $runStatus
        collector_status = 'pending_verification'
        trace_path = ''
        run_directory = $runDirectory
    } | Export-Csv -LiteralPath $summary -Append -NoTypeInformation -Encoding UTF8
}
Write-Output $summary
