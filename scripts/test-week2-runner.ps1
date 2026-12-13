#Requires -Version 5.1
[CmdletBinding()]
param(
    [switch]$SaveEvidence,

    [string]$EvidenceDir = ''
)

$ErrorActionPreference = 'Stop'
if (-not $EvidenceDir) {
    $EvidenceDir = Join-Path $PSScriptRoot '../evidence/G1/TV4/G1-TV4-02'
}
$repoRoot = Split-Path -Parent $PSScriptRoot
$runExperiment = Join-Path $PSScriptRoot 'run-experiment.ps1'
$runWeek2 = Join-Path $PSScriptRoot 'run-week2.ps1'

$tempRoot = Join-Path ([IO.Path]::GetTempPath()) ('tv4-week2-verify-' + [Guid]::NewGuid().ToString('N'))
$null = New-Item -ItemType Directory -Path $tempRoot -Force

$logLines = New-Object System.Collections.Generic.List[string]
function Write-Log([string]$Message) {
    $line = "[$([DateTimeOffset]::UtcNow.ToString('o'))] $Message"
    $logLines.Add($line)
    Write-Output $line
}

try {
    Write-Log "Start TV4 Week 2 runner verification (PowerShell $($PSVersionTable.PSVersion))"

    # Test 1: Normal execution with stdout, stderr, exit code, and marker hash
    $cmdExe = Join-Path $env:SystemRoot 'System32\cmd.exe'
    $cmdHash = (Get-FileHash -LiteralPath $cmdExe -Algorithm SHA256).Hash
    $t1Root = Join-Path $tempRoot 'test1-exited'
    $t1Dir = & $runExperiment -SampleId 'FIXTURE-MARKER' -Binary $cmdExe -Sha256 $cmdHash `
        -TimeoutSeconds 10 -OutputRoot $t1Root `
        -Arguments @('/c', 'echo D08 LAB MARKER>marker.txt & echo fixture-stdout-ok & echo fixture-stderr-ok 1>&2')

    $t1Meta = Get-Content -LiteralPath (Join-Path $t1Dir 'run.json') -Raw | ConvertFrom-Json
    $t1Stdout = (Get-Content -LiteralPath (Join-Path $t1Dir 'stdout.log') -Raw).Trim()
    $t1Stderr = (Get-Content -LiteralPath (Join-Path $t1Dir 'stderr.log') -Raw).Trim()

    if ($t1Meta.status -ne 'exited' -or $t1Meta.exit_code -ne 0 -or -not $t1Meta.marker_sha256) {
        throw "Test 1 FAILED: unexpected metadata in $t1Dir"
    }
    if ($t1Stdout -notmatch 'fixture-stdout-ok' -or $t1Stderr -notmatch 'fixture-stderr-ok') {
        throw "Test 1 FAILED: stdout/stderr capture mismatch"
    }
    Write-Log "Test 1 PASS: run_id=$($t1Meta.run_id) status=$($t1Meta.status) exit_code=$($t1Meta.exit_code) marker_sha256=$($t1Meta.marker_sha256)"

    # Test 2: Preflight SHA-256 mismatch blocks execution before B1 runs
    $t2Root = Join-Path $tempRoot 'test2-preflight'
    $fakeManifest = Join-Path $tempRoot 'manifest-bad-sha.csv'
    $wrongSha = '0' * 64
    @(
        'sample_id,role,technique_label,variant,sha256,binary_path'
        "S-FIXB1,B1,no_api_hashing,fixture,$cmdHash,$cmdExe"
        "S-FIXB2,B2,no_api_hashing,fixture,$wrongSha,$cmdExe"
    ) | Set-Content -LiteralPath $fakeManifest -Encoding UTF8

    $preflightBlocked = $false
    $preflightError = ''
    try {
        $null = & $runWeek2 -ManifestPath $fakeManifest -OutputRoot $t2Root -TimeoutSeconds 5
    } catch {
        $preflightBlocked = $true
        $preflightError = $_.Exception.Message
    }

    if (-not $preflightBlocked) {
        throw 'Test 2 FAILED: run-week2.ps1 did not block mismatched SHA-256 in preflight'
    }
    if ((Test-Path -LiteralPath $t2Root) -and @(Get-ChildItem -LiteralPath $t2Root).Count -gt 0) {
        throw 'Test 2 FAILED: B1 ran even though B2 failed preflight'
    }
    Write-Log "Test 2 PASS: preflight blocked run before B1 executed (error='$preflightError')"

    # Test 3: Controlled timeout terminates process tree (parent + child) and records timed_out
    $t3Root = Join-Path $tempRoot 'test3-timeout'
    $childScript = Join-Path $tempRoot 'child-sleeper.ps1'
    @(
        '$PID | Set-Content -LiteralPath child.pid -NoNewline -Encoding ASCII'
        'Write-Output "child-started pid=$PID"'
        'Start-Sleep -Seconds 30'
    ) | Set-Content -LiteralPath $childScript -Encoding UTF8

    $t3Dir = & $runExperiment -SampleId 'FIXTURE-TIMEOUT' -Binary $cmdExe -Sha256 $cmdHash `
        -TimeoutSeconds 3 -OutputRoot $t3Root `
        -Arguments @('/c', "powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$childScript`"")

    $t3Meta = Get-Content -LiteralPath (Join-Path $t3Dir 'run.json') -Raw | ConvertFrom-Json
    $childPidFile = Join-Path $t3Dir 'child.pid'
    if (-not (Test-Path -LiteralPath $childPidFile -PathType Leaf)) {
        throw "Test 3 FAILED: child process did not write child.pid in $t3Dir"
    }
    $childPid = [int]((Get-Content -LiteralPath $childPidFile -Raw).Trim())
    Start-Sleep -Milliseconds 300
    $parentAlive = $null -ne (Get-Process -Id $t3Meta.pid -ErrorAction SilentlyContinue)
    $childAlive = $null -ne (Get-Process -Id $childPid -ErrorAction SilentlyContinue)

    if ($t3Meta.status -ne 'timed_out' -or -not $t3Meta.process_terminated -or $parentAlive -or $childAlive) {
        throw "Test 3 FAILED: timeout/process-tree handling invalid (status=$($t3Meta.status), terminated=$($t3Meta.process_terminated), parentAlive=$parentAlive, childAlive=$childAlive)"
    }
    if (@($t3Meta.descendant_pids) -notcontains $childPid -or @($t3Meta.remaining_descendant_pids).Count -ne 0) {
        throw "Test 3 FAILED: run.json did not record descendant_pids=$childPid and empty remaining_descendant_pids"
    }
    Write-Log "Test 3 PASS: run_id=$($t3Meta.run_id) status=$($t3Meta.status) parent_pid=$($t3Meta.pid) child_pid=$childPid duration_ms=$($t3Meta.duration_ms) process_terminated=$($t3Meta.process_terminated) parent_alive=$parentAlive child_alive=$childAlive"

    # Test 4: Negative test - surviving child after parent-only fallback MUST fail cleanup (status=runner_failed, process_terminated=false)
    $t4Root = Join-Path $tempRoot 'test4-surviving-child'
    $noopKiller = Join-Path $tempRoot 'noop-taskkill.cmd'
    '@exit /b 1' | Set-Content -LiteralPath $noopKiller -Encoding ASCII

    $t4Threw = $false
    $t4Error = ''
    try {
        $null = & $runExperiment -SampleId 'FIXTURE-TIMEOUT' -Binary $cmdExe -Sha256 $cmdHash `
            -TimeoutSeconds 3 -OutputRoot $t4Root -TaskkillPath $noopKiller `
            -Arguments @('/c', "powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$childScript`"")
    } catch {
        $t4Threw = $true
        $t4Error = $_.Exception.Message
    }

    $t4RunDirs = @(Get-ChildItem -LiteralPath $t4Root -Directory)
    if ($t4RunDirs.Count -ne 1) {
        throw 'Test 4 FAILED: expected exactly one run directory'
    }
    $t4Dir = $t4RunDirs[0].FullName
    $t4Meta = Get-Content -LiteralPath (Join-Path $t4Dir 'run.json') -Raw | ConvertFrom-Json
    $t4ChildPidFile = Join-Path $t4Dir 'child.pid'
    $t4ChildPid = [int]((Get-Content -LiteralPath $t4ChildPidFile -Raw).Trim())
    try {
        if (-not $t4Threw -or $t4Meta.status -ne 'runner_failed' -or $t4Meta.process_terminated -ne $false) {
            throw "Test 4 FAILED: runner did not report runner_failed/process_terminated=false when child survived (status=$($t4Meta.status), terminated=$($t4Meta.process_terminated))"
        }
        if (@($t4Meta.remaining_descendant_pids) -notcontains $t4ChildPid) {
            throw "Test 4 FAILED: remaining_descendant_pids did not record surviving child PID $t4ChildPid"
        }
        Write-Log "Test 4 PASS: surviving child detected (run_id=$($t4Meta.run_id) status=$($t4Meta.status) process_terminated=$($t4Meta.process_terminated) surviving_child_pid=$t4ChildPid error='$t4Error')"
    } finally {
        Stop-Process -Id $t4ChildPid -Force -ErrorAction SilentlyContinue
    }

    if ($SaveEvidence) {
        $evDir = [IO.Path]::GetFullPath($EvidenceDir)
        $null = New-Item -ItemType Directory -Path $evDir -Force
        $timeoutOut = Join-Path $evDir 'timeout-sample'
        if (Test-Path -LiteralPath $timeoutOut) {
            Remove-Item -LiteralPath $timeoutOut -Recurse -Force
        }
        Copy-Item -LiteralPath $t3Dir -Destination $timeoutOut -Recurse -Force
        $logLines | Set-Content -LiteralPath (Join-Path $evDir 'runner-verification.log') -Encoding UTF8
        Write-Log "Saved verification log and timeout sample to $evDir"
    }

    Write-Output 'ALL 4 WEEK 2 RUNNER TESTS PASSED.'
} finally {
    if (Test-Path -LiteralPath $tempRoot) {
        Remove-Item -LiteralPath $tempRoot -Recurse -Force -ErrorAction SilentlyContinue
    }
}
