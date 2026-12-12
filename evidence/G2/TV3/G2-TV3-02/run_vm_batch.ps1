param(
    [Parameter(Mandatory = $true)][string]$BinaryRoot,
    [Parameter(Mandatory = $true)][string]$BuildManifest,
    [Parameter(Mandatory = $true)][string]$BatchDirectory,
    [ValidateRange(1, 86400)][int]$TimeoutSeconds = 30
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
$runnerLog = Join-Path $batch 'runner.jsonl'
$timeoutMilliseconds = $TimeoutSeconds * 1000
$cleanupTimeoutMilliseconds = 5000
$utf8 = [Text.UTF8Encoding]::new($false)

function Write-RunnerLog([System.Collections.IDictionary]$Entry) {
    $Entry['logged_at'] = [DateTimeOffset]::Now.ToString('o')
    $line = ConvertTo-Json -InputObject $Entry -Compress
    [IO.File]::AppendAllText($runnerLog, $line + [Environment]::NewLine, $utf8)
}

Write-RunnerLog ([ordered]@{
    event = 'batch_start'
    timeout_seconds = $TimeoutSeconds
    cleanup_timeout_ms = $cleanupTimeoutMilliseconds
    build_manifest_sha256 = (Get-FileHash -LiteralPath $BuildManifest -Algorithm SHA256).Hash
    runner_sha256 = (Get-FileHash -LiteralPath $PSCommandPath -Algorithm SHA256).Hash
})

foreach ($sample in $samples) {
    $runId = "$($sample)_$([DateTimeOffset]::Now.ToString('yyyyMMdd-HHmmss-fff'))"
    $runDirectory = (New-Item -ItemType Directory -Path (Join-Path $batch $runId)).FullName
    $stdout = Join-Path $runDirectory 'stdout.log'
    $stderr = Join-Path $runDirectory 'stderr.log'
    $process = $null
    $pidObserved = 'missing'
    $exitCode = 'missing'
    $markerCreated = 'missing'
    $runStatus = 'launch_error'
    $runError = ''
    $cleanupError = ''
    $cleanupStatus = 'not_needed'
    Write-RunnerLog ([ordered]@{ event = 'run_attempt'; run_id = $runId; sample_id = $sample })
    $started = [DateTimeOffset]::Now
    try {
        $process = Start-Process -FilePath $verified[$sample].Exe -WorkingDirectory $runDirectory `
            -RedirectStandardOutput $stdout -RedirectStandardError $stderr -WindowStyle Hidden -PassThru
        $runStatus = 'runner_error'
        $pidObserved = $process.Id
        $null = $process.Handle
        if ($process.WaitForExit($timeoutMilliseconds)) {
            $exitCode = $process.ExitCode
            $runStatus = if ($exitCode -eq 0) { 'exit_zero' } else { 'exit_nonzero' }
        } else {
            $runStatus = 'timeout'
        }
    } catch {
        $runError = $_.Exception.Message
    } finally {
        if ($null -ne $process) {
            try {
                if (-not $process.HasExited) {
                    try {
                        $process.Kill()
                    } catch {
                        if (-not $process.HasExited) { throw }
                    }
                    if (-not $process.WaitForExit($cleanupTimeoutMilliseconds)) {
                        throw 'Process did not exit before the cleanup deadline'
                    }
                    $cleanupStatus = 'terminated'
                }
                $markerCreated = Test-Path -LiteralPath (Join-Path $runDirectory 'marker.txt') -PathType Leaf
            } catch {
                $cleanupStatus = 'failed'
                $cleanupError = $_.Exception.Message
            } finally {
                $process.Dispose()
            }
        }
        $finished = [DateTimeOffset]::Now
        [pscustomobject]@{
            run_id = $runId
            sample_id = $sample
            sha256 = $verified[$sample].Sha256
            start_time = $started.ToString('o')
            end_time = $finished.ToString('o')
            pid = $pidObserved
            exit_code = $exitCode
            marker_created = $markerCreated
            run_status = $runStatus
            collector_status = 'pending_verification'
            trace_path = ''
            run_directory = $runDirectory
            cleanup_status = $cleanupStatus
        } | Export-Csv -LiteralPath $summary -Append -NoTypeInformation -Encoding UTF8
        Write-RunnerLog ([ordered]@{
            event = 'run_result'; run_id = $runId; sample_id = $sample; pid = $pidObserved
            run_status = $runStatus; exit_code = $exitCode; cleanup_status = $cleanupStatus
            error = $runError; cleanup_error = $cleanupError
        })
    }
    if ($cleanupStatus -eq 'failed') { throw "Cleanup failed for $runId. See $runnerLog." }
}

Write-RunnerLog ([ordered]@{ event = 'batch_end' })
Write-Output $summary
