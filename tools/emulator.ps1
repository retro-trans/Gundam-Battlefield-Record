param(
    [Parameter(Mandatory)]
    [ValidateSet('start', 'stop', 'status', 'screenshot')]
    [string]$Action,
    [string]$Game,
    [ValidateSet('Interpreter', 'LLVM')]
    [string]$Ppu = 'Interpreter',
    [ValidateSet('English (US)', 'Japanese')]
    [string]$Language = 'English (US)',
    [ValidatePattern('^[0-9]{8}$')]
    [string]$UserId,
    [ValidateRange(1, 2147483647)]
    [int]$ProcessId,
    [ValidatePattern('^[A-Za-z0-9_-]+$')]
    [string]$InputConfig,
    [switch]$NoDebugger,
    [switch]$GraphicsReadback,
    [switch]$QtKeyboard,
    [switch]$LogDisplayBuffers,
    [switch]$Write
)

$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $PSScriptRoot
$emulatorHome = Join-Path $project 'work\emulator\rpcs3'
$executable = Join-Path $emulatorHome 'rpcs3.exe'
$runsDirectory = Join-Path $project 'work\emulator\runs'
if ($ProcessId -and $Action -eq 'start') { throw '-ProcessId applies to status, stop, and screenshot.' }
$running = @(Get-Process -Name rpcs3 -ErrorAction SilentlyContinue | Where-Object {
    $_.Path -eq $executable -and (!$ProcessId -or $_.Id -eq $ProcessId)
})

if ($Action -eq 'status') {
    $running | Select-Object Id, Path
    return
}

if ($Action -eq 'screenshot') {
    if ($running.Count -ne 1) { throw 'Select one running project RPCS3 instance with -ProcessId.' }
    $process = $running[0]
    $window = $process.MainWindowHandle
    if (!$window -or $process.MainWindowTitle -notmatch '\[BLJS10050\]') {
        throw 'The Battlefield Record game window is unavailable.'
    }
    $screenshots = Join-Path $emulatorHome 'screenshots\BLJS10050'
    if (!$Write) {
        Write-Output "RPCS3 $($process.Id) would take a screenshot in $screenshots"
        return
    }

    Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;

public static class GundamScreenshotHotkey
{
    [DllImport("user32.dll")]
    public static extern IntPtr GetForegroundWindow();

    [DllImport("user32.dll")]
    public static extern uint GetWindowThreadProcessId(IntPtr window, out uint processId);

    [DllImport("user32.dll", SetLastError = true)]
    public static extern bool PostMessage(IntPtr window, uint message, UIntPtr key, IntPtr flags);
}
'@
    $foreground = [GundamScreenshotHotkey]::GetForegroundWindow()
    $windowProcess = [uint32]0
    $null = [GundamScreenshotHotkey]::GetWindowThreadProcessId($window, [ref]$windowProcess)
    if ($foreground -ne $window -or $windowProcess -ne $process.Id) {
        throw 'Focus the Battlefield Record game window before requesting a screenshot.'
    }
    $before = @(Get-ChildItem -LiteralPath $screenshots -File -Filter '*.png' -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Name)
    $f12 = [UIntPtr]0x7b
    # F12 scan code and one press. The key-up flags also set bits 30 and 31.
    if (![GundamScreenshotHotkey]::PostMessage($window, 0x0100, $f12, [IntPtr]0x00580001)) {
        throw 'Could not send F12 to the RPCS3 window.'
    }
    Start-Sleep -Milliseconds 120
    if (![GundamScreenshotHotkey]::PostMessage($window, 0x0101, $f12, [IntPtr]([int32]0xc0580001))) {
        throw 'Could not release F12 in the RPCS3 window.'
    }

    $timeout = [DateTime]::UtcNow.AddSeconds(5)
    do {
        $added = Get-ChildItem -LiteralPath $screenshots -File -Filter '*.png' -ErrorAction SilentlyContinue |
            Where-Object { $_.Name -notin $before } | Sort-Object LastWriteTimeUtc -Descending | Select-Object -First 1
        if ($added -and $added.Length -gt 32) {
            $png = try { [IO.File]::ReadAllBytes($added.FullName) } catch [IO.IOException] { $null }
            if ($png.Length -gt 32 -and [Text.Encoding]::ASCII.GetString($png, $png.Length - 8, 4) -eq 'IEND') {
                Write-Output $added.FullName
                return
            }
        }
        Start-Sleep -Milliseconds 100
    } while ([DateTime]::UtcNow -lt $timeout)
    throw 'RPCS3 did not finish a screenshot. Check that the game is running and its screenshot shortcut is F12.'
}

if ($Action -eq 'stop') {
    $running | Select-Object Id, Path
    if ($Write) {
        foreach ($process in $running) {
            $details = Get-CimInstance Win32_Process -Filter "ProcessId = $($process.Id)"
            if (!$details.CommandLine) { continue }
            $match = [regex]::Match($details.CommandLine, '\s--config\s+"([^"]+)"')
            if (!$match.Success) { continue }
            $runConfig = $match.Groups[1].Value
            $runDirectory = Split-Path -Parent $runConfig
            if ((Split-Path -Parent $runDirectory) -ne $runsDirectory -or (Split-Path -Leaf $runConfig) -ne 'config.yml') {
                continue
            }
            Stop-Process -InputObject $process
            $process.WaitForExit()

            $log = Join-Path $emulatorHome 'log\RPCS3.log'
            $archivedLog = Join-Path $runDirectory 'RPCS3.log'
            if ((Test-Path -LiteralPath $log) -and !(Test-Path -LiteralPath $archivedLog)) {
                try {
                    $header = (Get-Content -LiteralPath $log -TotalCount 16) -join "`n"
                    if ($header.Contains($runConfig)) {
                        Copy-Item -LiteralPath $log -Destination $archivedLog
                    }
                } catch {
                    Write-Warning "Could not archive RPCS3 log for $runDirectory. $($_.Exception.Message)"
                }
            }
        }
    }
    return
}

if ($running) { throw 'The project RPCS3 instance is already running.' }
if (!(Test-Path -LiteralPath $executable -PathType Leaf)) { throw "Portable RPCS3 missing at $executable" }
if ($UserId -and !(Test-Path -LiteralPath (Join-Path $emulatorHome "dev_hdd0\home\$UserId\localusername") -PathType Leaf)) {
    throw "RPCS3 local user $UserId does not exist in the project emulator"
}
if (!$Game) { $Game = Join-Path $project 'work\source\baseline-joliet' }
$gamePath = (Resolve-Path -LiteralPath $Game).Path
if (!(Test-Path -LiteralPath (Join-Path $gamePath 'PS3_GAME\USRDIR\EBOOT.BIN') -PathType Leaf)) {
    throw "Expected an extracted PS3 disc at $gamePath"
}
if ($InputConfig -and $QtKeyboard) {
    throw '-InputConfig requires a no-GUI run. Omit -QtKeyboard.'
}
if ($InputConfig -and !(Test-Path -LiteralPath (Join-Path $emulatorHome "config\input_configs\global\$InputConfig.yml") -PathType Leaf)) {
    throw "Portable RPCS3 input configuration $InputConfig was not found."
}

$port = 24881
if (!$NoDebugger -and $env:GUNDAM0081_GDB_PORT -and (!([int]::TryParse($env:GUNDAM0081_GDB_PORT, [ref]$port)) -or $port -lt 1024 -or $port -gt 65535)) {
    throw 'GUNDAM0081_GDB_PORT must be between 1024 and 65535.'
}
$run = Join-Path $runsDirectory ((Get-Date -Format 'yyyyMMdd-HHmmss-fff') + '-' + $PID)
$config = Join-Path $run 'config.yml'
$decoder = if ($Ppu -eq 'LLVM') { 'Recompiler (LLVM)' } else { 'Interpreter (static)' }
$readback = $GraphicsReadback.IsPresent.ToString().ToLowerInvariant()
$gdbEndpoint = if ($NoDebugger) { '""' } else { "127.0.0.1:$port" }
$keyboardConfig = if ($QtKeyboard) { "`n  Native UI:`n    Use Qt On-Screen-Keyboard: true" } else { '' }
$rsxLog = if ($LogDisplayBuffers) { "`nLog:`n  sys_rsx: Warning" } else { '' }
Write-Output "Game $gamePath"
Write-Output "Run $run"
if ($NoDebugger) { Write-Output 'GDB disabled' } else { Write-Output "GDB $gdbEndpoint" }
Write-Output 'Master volume 0'
Write-Output "PPU decoder $decoder"
Write-Output "System language $Language"
if ($UserId) { Write-Output "RPCS3 local user $UserId" }
if ($InputConfig) { Write-Output "RPCS3 input configuration $InputConfig" }
Write-Output "Write Color Buffers $readback"
if ($QtKeyboard) { Write-Output 'Use Qt On-Screen-Keyboard true' }
if ($LogDisplayBuffers) { Write-Output 'Log RSX display buffer registrations' }
if (!$Write) { return }

New-Item -ItemType Directory -Path $run | Out-Null
@"
Audio:
  Master Volume: 0
Core:
  PPU Decoder: $decoder
System:
  Language: $Language
Video:
  Write Color Buffers: ${readback}${keyboardConfig}
Miscellaneous:
  GDB Server: $gdbEndpoint$rsxLog
"@ | Set-Content -LiteralPath $config -Encoding utf8
$launchArguments = @('--config', ('"' + $config + '"'))
if ($UserId) { $launchArguments += @('--user-id', $UserId) }
if ($InputConfig) { $launchArguments += @('--input-config', $InputConfig) }
$launchArguments += ('"' + $gamePath + '"')
if (!$QtKeyboard) { $launchArguments = @('--no-gui') + $launchArguments }
$process = Start-Process -FilePath $executable -WorkingDirectory $emulatorHome -WindowStyle Hidden `
    -ArgumentList $launchArguments `
    -RedirectStandardOutput (Join-Path $run 'stdout.log') -RedirectStandardError (Join-Path $run 'stderr.log') -PassThru
Write-Output "PID $($process.Id)"
