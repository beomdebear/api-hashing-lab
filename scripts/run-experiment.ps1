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

    [string]$TaskkillPath = 'taskkill.exe'
)

$ErrorActionPreference = 'Stop'
if (-not $OutputRoot) {
    $OutputRoot = Join-Path $PSScriptRoot '../artifacts/runs/tv4'
}

function Get-DescendantProcessIds([int]$RootPid) {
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
    $null = $visited.Add($RootPid)
    $queue.Enqueue($RootPid)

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
        if ($null -ne (Get-Process -Id $pidItem -ErrorAction SilentlyContinue)) {
            $alive.Add($pidItem)
        }
    }
    return @($alive)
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
    process_terminated = $null
    marker_sha256 = $null
    stdout = 'stdout.log'
    stderr = 'stderr.log'
    powershell_version = $PSVersionTable.PSVersion.ToString()
    error = $null
}

$process = $null
$stopwatch = [Diagnostics.Stopwatch]::StartNew()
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
    if ($process.WaitForExit($TimeoutSeconds * 1000)) {
        $metadata.status = 'exited'
        $metadata.exit_code = $process.ExitCode
        $metadata.process_terminated = $true
    } else {
        $metadata.status = 'timed_out'
        $descendantsBeforeKill = @(Get-DescendantProcessIds -RootPid $process.Id)
        $metadata.descendant_pids = $descendantsBeforeKill

        $treeKillError = $null
        if ($PSVersionTable.PSVersion.Major -ge 7 -and $TaskkillPath -eq 'taskkill.exe') {
            try {
                $process.Kill($true)
            } catch {
                $treeKillError = $_.Exception.Message
            }
        } else {
            $prevEap = $ErrorActionPreference
            try {
                $ErrorActionPreference = 'Continue'
                $null = & $TaskkillPath /PID $process.Id /T /F 2>&1
            } catch {
                $treeKillError = $_.Exception.Message
            } finally {
                $ErrorActionPreference = $prevEap
            }
            if (-not $process.HasExited) {
                try {
                    $process.Kill()
                } catch [InvalidOperationException] {
                    if (-not $process.HasExited) { $treeKillError = $_.Exception.Message }
                } catch {
                    $treeKillError = $_.Exception.Message
                }
            }
        }

        $parentExited = $process.WaitForExit(5000)

        $deadline = [DateTimeOffset]::UtcNow.AddSeconds(5)
        $trackedDescendants = @($descendantsBeforeKill + @(Get-DescendantProcessIds -RootPid $process.Id) | Select-Object -Unique)
        $metadata.descendant_pids = $trackedDescendants
        $remaining = @(Get-AliveProcessIds -Pids $trackedDescendants)
        while ($remaining.Count -gt 0 -and [DateTimeOffset]::UtcNow -lt $deadline) {
            Start-Sleep -Milliseconds 150
            $remaining = @(Get-AliveProcessIds -Pids $trackedDescendants)
        }
        $metadata.remaining_descendant_pids = $remaining

        if (-not $parentExited) {
            $metadata.process_terminated = $false
            $msg = 'Tiến trình cha chưa xác nhận đã dừng sau timeout.'
            if ($remaining.Count -gt 0) {
                $msg += " Tiến trình con còn sống (PID: $($remaining -join ', '))."
            }
            if ($treeKillError) { $msg += " Chi tiết kill: $treeKillError" }
            throw $msg
        }

        if ($remaining.Count -gt 0) {
            $metadata.process_terminated = $false
            $msg = "Tiến trình con vẫn còn sống sau timeout (PID: $($remaining -join ', '))."
            if ($treeKillError) { $msg += " Chi tiết kill: $treeKillError" }
            throw $msg
        }

        $metadata.process_terminated = $true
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
    $metadata | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $runDir 'run.json') -Encoding UTF8
}

Write-Output $runDir
