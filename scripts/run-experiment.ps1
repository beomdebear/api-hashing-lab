#Requires -Version 5.1
[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [ValidatePattern('^(B[1-6]|P[1-5]|E[1-2]|FIXTURE-[A-Z0-9_-]+)$')]
    [string]$SampleId,

    [Parameter(Mandatory)]
    [string]$Binary,

    [Parameter(Mandatory)]
    [ValidatePattern('^[0-9a-fA-F]{64}$')]
    [string]$Sha256,

    [ValidateRange(1, 300)]
    [int]$TimeoutSeconds = 10,

    [string]$OutputRoot = '',

    [string[]]$Arguments = @(),

    [string]$TaskkillPath = 'taskkill.exe',

    [ValidateSet('cim', 'fail')]
    [string]$ProcessQueryMode = 'cim'
)

$ErrorActionPreference = 'Stop'
if (-not $OutputRoot) {
    $OutputRoot = Join-Path $PSScriptRoot '../artifacts/runs/tv4'
}

function Get-DescendantProcessIds([int[]]$RootPids, [string]$QueryMode = 'cim') {
    if ($QueryMode -eq 'fail') {
        throw 'Simulated Win32_Process query failure.'
    }
    $allProcs = @(Get-CimInstance -ClassName Win32_Process -Property ProcessId, ParentProcessId)
    $byParent = @{}
    foreach ($p in $allProcs) {
        $ppid = [int]$p.ParentProcessId
        if (-not $byParent.ContainsKey($ppid)) {
            $byParent[$ppid] = New-Object System.Collections.Generic.List[int]
        }
        $byParent[$ppid].Add([int]$p.ProcessId)
    }

    $result = New-Object System.Collections.Generic.List[int]
    $queue = New-Object System.Collections.Generic.Queue[int]
    $visited = New-Object System.Collections.Generic.HashSet[int]
    foreach ($rp in $RootPids) {
        if ($rp -ge 1 -and $visited.Add($rp)) {
            $queue.Enqueue($rp)
        }
    }

    while ($queue.Count -gt 0) {
        $current = $queue.Dequeue()
        if ($byParent.ContainsKey($current)) {
            foreach ($child in $byParent[$current]) {
                if ($visited.Add($child)) {
                    $result.Add($child)
                    $queue.Enqueue($child)
                }
            }
        }
    }
    return @($result)
}

function Get-AliveProcessIds([int[]]$Pids) {
    $alive = New-Object System.Collections.Generic.List[int]
    foreach ($pidItem in $Pids) {
        if ($pidItem -ge 1 -and $null -ne (Get-Process -Id $pidItem -ErrorAction SilentlyContinue)) {
            $alive.Add($pidItem)
        }
    }
    return @($alive)
}

function Invoke-SafeTaskkill([int]$TargetPid, [string]$KillerPath) {
    $prevEap = $ErrorActionPreference
    try {
        $ErrorActionPreference = 'Continue'
        $null = & $KillerPath /PID $TargetPid /T /F 2>&1
        return $null
    } catch {
        return $_.Exception.Message
    } finally {
        $ErrorActionPreference = $prevEap
    }
}

$executable = Get-Item -LiteralPath $Binary
if ($executable.PSIsContainer -or $executable.Extension -ne '.exe') {
    throw 'Binary phải là một tệp .exe của bộ mẫu marker.'
}
$hash = (Get-FileHash -LiteralPath $executable.FullName -Algorithm SHA256).Hash
if ($hash -ne $Sha256.ToUpperInvariant()) {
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
    descendant_pids = @()
    remaining_descendant_pids = @()
    process_tree_verified = $false
    process_terminated = $null
    marker_sha256 = $null
    stdout = 'stdout.log'
    stderr = 'stderr.log'
    powershell_version = $PSVersionTable.PSVersion.ToString()
    error = $null
}

$process = $null
$stopwatch = [Diagnostics.Stopwatch]::StartNew()
$trackedDescendants = New-Object System.Collections.Generic.HashSet[int]
$processQueryFailed = $false
$processQueryError = $null

function Update-TrackedDescendants([int]$RootPid) {
    if ($script:processQueryFailed) { return }
    try {
        $roots = New-Object System.Collections.Generic.List[int]
        $roots.Add($RootPid)
        foreach ($d in $script:trackedDescendants) { $roots.Add($d) }
        $found = @(Get-DescendantProcessIds -RootPids @($roots) -QueryMode $ProcessQueryMode)
        foreach ($f in $found) {
            if ($f -ne $RootPid) {
                $null = $script:trackedDescendants.Add($f)
            }
        }
    } catch {
        $script:processQueryFailed = $true
        $script:processQueryError = $_.Exception.Message
    }
}

try {
    $startParams = @{
        FilePath               = $executable.FullName
        WorkingDirectory       = $runDir
        WindowStyle            = 'Hidden'
        RedirectStandardOutput = $stdoutPath
        RedirectStandardError  = $stderrPath
        PassThru               = $true
    }
    if ($Arguments -and $Arguments.Count -gt 0) {
        $startParams.ArgumentList = $Arguments
    }

    $process = Start-Process @startParams
    $null = $process.Handle
    $metadata.pid = $process.Id

    # Theo dõi cây tiến trình liên tục từ lúc launch để không bỏ sót grandchild khi child trung gian thoát sớm
    $timedOut = $false
    while (-not $process.WaitForExit(100)) {
        Update-TrackedDescendants -RootPid $process.Id
        if ($stopwatch.ElapsedMilliseconds -ge ($TimeoutSeconds * 1000)) {
            $timedOut = $true
            break
        }
    }
    Update-TrackedDescendants -RootPid $process.Id

    $treeKillErrors = New-Object System.Collections.Generic.List[string]
    if (-not $timedOut) {
        $metadata.status = 'exited'
        $metadata.exit_code = $process.ExitCode
        # Kiểm tra và cleanup các tiến trình con/cháu vẫn còn sống dù parent đã thoát bình thường
        $aliveOrphans = @(Get-AliveProcessIds -Pids @($trackedDescendants))
        foreach ($orphanPid in $aliveOrphans) {
            $err = Invoke-SafeTaskkill -TargetPid $orphanPid -KillerPath $TaskkillPath
            if ($err) { $treeKillErrors.Add($err) }
        }
    } else {
        $metadata.status = 'timed_out'
        # Luôn thực thi taskkill + fallback kill parent ngay cả khi Win32_Process query thất bại
        if ($PSVersionTable.PSVersion.Major -ge 7 -and $TaskkillPath -eq 'taskkill.exe') {
            try {
                $process.Kill($true)
            } catch {
                $treeKillErrors.Add($_.Exception.Message)
            }
        } else {
            $err = Invoke-SafeTaskkill -TargetPid $process.Id -KillerPath $TaskkillPath
            if ($err) { $treeKillErrors.Add($err) }
            if (-not $process.HasExited) {
                try {
                    $process.Kill()
                } catch [InvalidOperationException] {
                    if (-not $process.HasExited) { $treeKillErrors.Add($_.Exception.Message) }
                } catch {
                    $treeKillErrors.Add($_.Exception.Message)
                }
            }
        }

        # Dừng bổ sung mọi descendant/grandchild đã ghi nhận (phòng trường hợp child trung gian đã thoát trước)
        foreach ($descPid in @(Get-AliveProcessIds -Pids @($trackedDescendants))) {
            $err = Invoke-SafeTaskkill -TargetPid $descPid -KillerPath $TaskkillPath
            if ($err) { $treeKillErrors.Add($err) }
        }
    }

    $parentExited = $process.WaitForExit(5000)
    Update-TrackedDescendants -RootPid $process.Id

    $allTracked = @($trackedDescendants | Sort-Object)
    $metadata.descendant_pids = $allTracked

    $deadline = [DateTimeOffset]::UtcNow.AddSeconds(5)
    $remaining = @(Get-AliveProcessIds -Pids $allTracked)
    while ($remaining.Count -gt 0 -and [DateTimeOffset]::UtcNow -lt $deadline) {
        Start-Sleep -Milliseconds 150
        $remaining = @(Get-AliveProcessIds -Pids $allTracked)
    }
    $metadata.remaining_descendant_pids = $remaining

    if (-not $parentExited) {
        $metadata.process_tree_verified = $false
        $metadata.process_terminated = $false
        $msg = 'Tiến trình cha chưa xác nhận đã dừng sau timeout.'
        if ($remaining.Count -gt 0) { $msg += " Tiến trình con còn sống (PID: $($remaining -join ', '))." }
        if ($treeKillErrors.Count -gt 0) { $msg += " Chi tiết kill: $($treeKillErrors -join '; ')" }
        throw $msg
    }

    if ($remaining.Count -gt 0) {
        $metadata.process_tree_verified = (-not $processQueryFailed)
        $metadata.process_terminated = $false
        $msg = "Tiến trình con/cháu vẫn còn sống sau cleanup (PID: $($remaining -join ', '))."
        if ($treeKillErrors.Count -gt 0) { $msg += " Chi tiết kill: $($treeKillErrors -join '; ')" }
        throw $msg
    }

    if ($processQueryFailed) {
        $metadata.process_tree_verified = $false
        $metadata.process_terminated = $false
        throw "Không thể truy vấn Win32_Process để xác minh toàn bộ cây tiến trình ($processQueryError)."
    }

    $metadata.process_tree_verified = $true
    $metadata.process_terminated = $true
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
    $metadata | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $runDir 'run.json') -Encoding UTF8
}

Write-Output $runDir
