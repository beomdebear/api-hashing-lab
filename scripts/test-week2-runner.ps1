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
        foreach ($remPid in @($t4ChildPid) + @($t4Meta.remaining_descendant_pids)) {
            Stop-Process -Id $remPid -Force -ErrorAction SilentlyContinue
        }
    }

    # Test 5: Negative test - taskkill writes to stderr or is missing -> MUST still run fallback kill parent AND populate remaining_descendant_pids
    $t5Root = Join-Path $tempRoot 'test5-stderr-missing-taskkill'
    $stderrKiller = Join-Path $tempRoot 'stderr-taskkill.cmd'
    "@echo ERROR: simulated taskkill stderr failure 1>&2`r`n@exit /b 1" | Set-Content -LiteralPath $stderrKiller -Encoding ASCII

    $t5Threw = $false
    $t5Error = ''
    try {
        $null = & $runExperiment -SampleId 'FIXTURE-TIMEOUT' -Binary $cmdExe -Sha256 $cmdHash `
            -TimeoutSeconds 3 -OutputRoot $t5Root -TaskkillPath $stderrKiller `
            -Arguments @('/c', "powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$childScript`"")
    } catch {
        $t5Threw = $true
        $t5Error = $_.Exception.Message
    }

    $t5RunDirs = @(Get-ChildItem -LiteralPath $t5Root -Directory)
    if ($t5RunDirs.Count -ne 1) {
        throw 'Test 5 FAILED: expected exactly one run directory'
    }
    $t5Dir = $t5RunDirs[0].FullName
    $t5Meta = Get-Content -LiteralPath (Join-Path $t5Dir 'run.json') -Raw | ConvertFrom-Json
    $t5ChildPid = [int]((Get-Content -LiteralPath (Join-Path $t5Dir 'child.pid') -Raw).Trim())
    $t5ParentAlive = $null -ne (Get-Process -Id $t5Meta.pid -ErrorAction SilentlyContinue)
    try {
        if (-not $t5Threw -or $t5ParentAlive -or $t5Meta.status -ne 'runner_failed' -or $t5Meta.process_terminated -ne $false) {
            throw "Test 5 FAILED: fallback or failure status invalid (parentAlive=$t5ParentAlive, status=$($t5Meta.status), terminated=$($t5Meta.process_terminated))"
        }
        if (@($t5Meta.remaining_descendant_pids) -notcontains $t5ChildPid) {
            throw "Test 5 FAILED: remaining_descendant_pids was empty or missing child PID $t5ChildPid"
        }
        Write-Log "Test 5 PASS: taskkill stderr handled, fallback killed parent (parent_alive=$t5ParentAlive) and remaining_descendant_pids recorded surviving_child_pid=$t5ChildPid (status=$($t5Meta.status), process_terminated=$($t5Meta.process_terminated))"
    } finally {
        foreach ($remPid in @($t5ChildPid) + @($t5Meta.remaining_descendant_pids)) {
            Stop-Process -Id $remPid -Force -ErrorAction SilentlyContinue
        }
    }

    # Test 6: Parent exits normally while child survives -> cleanup must detect/handle orphan child (both clean kill & failed kill)
    $t6Root = Join-Path $tempRoot 'test6-parent-exit-orphan-child'
    $orphanLauncher = Join-Path $tempRoot 'orphan-launcher.ps1'
    @(
        "`$c = Start-Process -FilePath powershell.exe -ArgumentList @('-NoProfile','-ExecutionPolicy','Bypass','-File',`"$childScript`") -WindowStyle Hidden -PassThru"
        'for ($i = 0; $i -lt 30 -and -not (Test-Path -LiteralPath child.pid); $i++) { Start-Sleep -Milliseconds 100 }'
        'exit 0'
    ) | Set-Content -LiteralPath $orphanLauncher -Encoding UTF8

    $t6Threw = $false
    try {
        $null = & $runExperiment -SampleId 'FIXTURE-MARKER' -Binary $cmdExe -Sha256 $cmdHash `
            -TimeoutSeconds 10 -OutputRoot $t6Root -TaskkillPath $noopKiller `
            -Arguments @('/c', "powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$orphanLauncher`"")
    } catch {
        $t6Threw = $true
    }
    $t6Dir = @(Get-ChildItem -LiteralPath $t6Root -Directory)[0].FullName
    $t6Meta = Get-Content -LiteralPath (Join-Path $t6Dir 'run.json') -Raw | ConvertFrom-Json
    $t6ChildPid = [int]((Get-Content -LiteralPath (Join-Path $t6Dir 'child.pid') -Raw).Trim())
    try {
        if (-not $t6Threw -or $t6Meta.status -ne 'runner_failed' -or $t6Meta.process_terminated -ne $false -or @($t6Meta.remaining_descendant_pids) -notcontains $t6ChildPid) {
            throw "Test 6 FAILED: orphan child after normal parent exit was not caught (status=$($t6Meta.status), terminated=$($t6Meta.process_terminated), remaining=$($t6Meta.remaining_descendant_pids -join ','))"
        }
        Write-Log "Test 6 PASS: parent exited normally with surviving child=$t6ChildPid -> caught as runner_failed, process_terminated=False"
    } finally {
        foreach ($remPid in @($t6ChildPid) + @($t6Meta.remaining_descendant_pids)) {
            Stop-Process -Id $remPid -Force -ErrorAction SilentlyContinue
        }
    }

    # Test 7: Intermediate child exits before grandchild -> continuous tracking must catch & terminate grandchild on timeout
    $t7Root = Join-Path $tempRoot 'test7-grandchild'
    $grandchildScript = Join-Path $tempRoot 'grandchild-sleeper.ps1'
    @(
        '$PID | Set-Content -LiteralPath grandchild.pid -NoNewline -Encoding ASCII'
        'Start-Sleep -Seconds 30'
    ) | Set-Content -LiteralPath $grandchildScript -Encoding UTF8

    $intermediateScript = Join-Path $tempRoot 'intermediate-child.ps1'
    @(
        "Start-Process -FilePath powershell.exe -ArgumentList @('-NoProfile','-ExecutionPolicy','Bypass','-File',`"$grandchildScript`") -WindowStyle Hidden"
        'for ($i = 0; $i -lt 30 -and -not (Test-Path -LiteralPath grandchild.pid); $i++) { Start-Sleep -Milliseconds 100 }'
        'exit 0'
    ) | Set-Content -LiteralPath $intermediateScript -Encoding UTF8

    $t7ParentScript = Join-Path $tempRoot 'parent-waiter.ps1'
    @(
        "Start-Process -FilePath powershell.exe -ArgumentList @('-NoProfile','-ExecutionPolicy','Bypass','-File',`"$intermediateScript`") -WindowStyle Hidden -Wait"
        'Start-Sleep -Seconds 30'
    ) | Set-Content -LiteralPath $t7ParentScript -Encoding UTF8

    $t7Dir = & $runExperiment -SampleId 'FIXTURE-TIMEOUT' -Binary $cmdExe -Sha256 $cmdHash `
        -TimeoutSeconds 4 -OutputRoot $t7Root `
        -Arguments @('/c', "powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$t7ParentScript`"")
    $t7Meta = Get-Content -LiteralPath (Join-Path $t7Dir 'run.json') -Raw | ConvertFrom-Json
    $t7GrandPid = [int]((Get-Content -LiteralPath (Join-Path $t7Dir 'grandchild.pid') -Raw).Trim())
    $t7GrandAlive = $null -ne (Get-Process -Id $t7GrandPid -ErrorAction SilentlyContinue)
    try {
        if ($t7Meta.status -ne 'timed_out' -or -not $t7Meta.process_terminated -or $t7GrandAlive -or @($t7Meta.descendant_pids) -notcontains $t7GrandPid) {
            throw "Test 7 FAILED: grandchild $t7GrandPid was missed (status=$($t7Meta.status), grandAlive=$t7GrandAlive, descendants=$($t7Meta.descendant_pids -join ','))"
        }
        Write-Log "Test 7 PASS: intermediate child exited early; grandchild=$t7GrandPid tracked and terminated (grandchild_alive=$t7GrandAlive, process_terminated=$($t7Meta.process_terminated))"
    } finally {
        Stop-Process -Id $t7GrandPid -Force -ErrorAction SilentlyContinue
    }

    # Test 8: Win32_Process query failure -> runner MUST still attempt taskkill/fallback AND NOT claim process_terminated=true
    $t8Root = Join-Path $tempRoot 'test8-cim-failure'
    $t8Threw = $false
    try {
        $null = & $runExperiment -SampleId 'FIXTURE-TIMEOUT' -Binary $cmdExe -Sha256 $cmdHash `
            -TimeoutSeconds 3 -OutputRoot $t8Root -ProcessQueryMode 'fail' `
            -Arguments @('/c', "powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$childScript`"")
    } catch {
        $t8Threw = $true
    }
    $t8Dir = @(Get-ChildItem -LiteralPath $t8Root -Directory)[0].FullName
    $t8Meta = Get-Content -LiteralPath (Join-Path $t8Dir 'run.json') -Raw | ConvertFrom-Json
    $t8ParentAlive = $null -ne (Get-Process -Id $t8Meta.pid -ErrorAction SilentlyContinue)
    $t8ChildPid = if (Test-Path -LiteralPath (Join-Path $t8Dir 'child.pid')) { [int]((Get-Content -LiteralPath (Join-Path $t8Dir 'child.pid') -Raw).Trim()) } else { 0 }
    try {
        if (-not $t8Threw -or $t8ParentAlive -or $t8Meta.process_terminated -ne $false -or $t8Meta.process_tree_verified -ne $false -or $t8Meta.status -ne 'runner_failed') {
            throw "Test 8 FAILED: CIM query failure handling invalid (parentAlive=$t8ParentAlive, status=$($t8Meta.status), terminated=$($t8Meta.process_terminated), verified=$($t8Meta.process_tree_verified))"
        }
        Write-Log "Test 8 PASS: Win32_Process query failure still killed parent (parent_alive=$t8ParentAlive) and refused to claim process_terminated=True (process_tree_verified=$($t8Meta.process_tree_verified), status=$($t8Meta.status))"
    } finally {
        if ($t8ChildPid -ge 1) { Stop-Process -Id $t8ChildPid -Force -ErrorAction SilentlyContinue }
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

    Write-Output 'ALL 8 WEEK 2 RUNNER TESTS PASSED.'
} finally {
    if (Test-Path -LiteralPath $tempRoot) {
        Remove-Item -LiteralPath $tempRoot -Recurse -Force -ErrorAction SilentlyContinue
    }
}
