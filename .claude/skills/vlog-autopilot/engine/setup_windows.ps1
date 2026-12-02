# Travel vlog autopilot - Windows setup. No admin rights needed. Safe to run again.
# Usage:  powershell -NoProfile -ExecutionPolicy Bypass -File setup_windows.ps1
# Installs (inside this folder / the user profile only): uv + Python 3.12 venv (.venv),
# Python packages, ffmpeg (full build with zscale), fonts, CUDA libraries if an NVIDIA GPU exists.
# "Continue": Windows PowerShell 5.1 turns progress text that tools print on stderr into errors,
# so native commands are checked with $LASTEXITCODE instead.
$ErrorActionPreference = "Continue"
$ProgressPreference = "SilentlyContinue"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$Engine = $PSScriptRoot
Set-Location $Engine
function Say($m) { Write-Host "[setup] $m" }

# ---- 1. uv (Python installer/manager) ----
$uv = (Get-Command uv -ErrorAction SilentlyContinue).Source
if (-not $uv) {
    $cands = @((Join-Path $env:USERPROFILE ".local\bin\uv.exe"), (Join-Path $env:USERPROFILE ".cargo\bin\uv.exe"))
    $uv = $cands | Where-Object { Test-Path $_ } | Select-Object -First 1
    if (-not $uv) {
        Say "installing uv"
        powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://astral.sh/uv/install.ps1 | iex"
        $uv = $cands | Where-Object { Test-Path $_ } | Select-Object -First 1
    }
    if (-not $uv) { throw "uv install failed" }
}
Say "uv: $uv"

# ---- 2. Python venv + packages ----
$py = Join-Path $Engine ".venv\Scripts\python.exe"
if (-not (Test-Path $py)) {
    Say "creating Python 3.12 environment"
    & $uv venv --python 3.12 (Join-Path $Engine ".venv")
    if ($LASTEXITCODE -ne 0) { throw "uv venv failed" }
}
Say "installing Python packages (first time: a few minutes)"
& $uv pip install --python $py -r (Join-Path $Engine "requirements.txt")
if ($LASTEXITCODE -ne 0) { throw "pip install failed" }

$gpu = $false
if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) {
    & nvidia-smi -L | Out-Host
    if ($LASTEXITCODE -eq 0) { $gpu = $true }
}
if ($gpu) {
    Say "NVIDIA GPU found: installing CUDA libraries for fast speech recognition (~1 GB)"
    & $uv pip install --python $py "nvidia-cublas-cu12" "nvidia-cudnn-cu12==9.*"
    if ($LASTEXITCODE -ne 0) { Say "CUDA libraries failed to install - CPU will be used (slower, still works)" }
}

# ---- 3. ffmpeg (needs zscale for iPhone HDR colour) ----
function Test-FF($exe) {
    try {
        $f = (& $exe -hide_banner -filters 2>$null) -join "`n"
        return ($f -match "\soverlay\s" -and $f -match "\szscale\s")
    } catch { return $false }
}
$ff = $null
$onPath = (Get-Command ffmpeg -ErrorAction SilentlyContinue).Source
if ($onPath -and (Test-FF $onPath)) { $ff = $onPath }
$wingetRoot = Join-Path $env:LOCALAPPDATA "Microsoft\WinGet\Packages"
function Find-WingetFF {
    if (Test-Path $wingetRoot) {
        Get-ChildItem $wingetRoot -Directory -Filter "Gyan.FFmpeg*" -ErrorAction SilentlyContinue |
            ForEach-Object { Get-ChildItem $_.FullName -Recurse -Filter ffmpeg.exe -ErrorAction SilentlyContinue } |
            Select-Object -First 1
    }
}
if (-not $ff) {
    $found = Find-WingetFF
    if (-not $found -and (Get-Command winget -ErrorAction SilentlyContinue)) {
        Say "installing ffmpeg (Gyan full build) with winget"
        winget install --id Gyan.FFmpeg -e --scope user --silent --accept-source-agreements --accept-package-agreements | Out-Host
        $found = Find-WingetFF
    }
    if ($found -and (Test-FF $found.FullName)) { $ff = $found.FullName }
}
if (-not $ff) {
    $local = Get-ChildItem (Join-Path $Engine "ffmpeg") -Recurse -Filter ffmpeg.exe -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $local) {
        Say "downloading ffmpeg from gyan.dev"
        $zip = Join-Path $Engine "ffmpeg.zip"
        try {
            Invoke-WebRequest "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip" -OutFile $zip -UseBasicParsing -ErrorAction Stop
            Expand-Archive $zip (Join-Path $Engine "ffmpeg") -Force -ErrorAction Stop
            Remove-Item $zip
        } catch { Say "ffmpeg download failed: $_" }
        $local = Get-ChildItem (Join-Path $Engine "ffmpeg") -Recurse -Filter ffmpeg.exe | Select-Object -First 1
    }
    if ($local) { $ff = $local.FullName }
}
if ($ff) {
    [IO.File]::WriteAllText((Join-Path $Engine "ffmpeg_path.txt"), (Split-Path $ff))
    Say "ffmpeg: $ff"
} else {
    Say "ffmpeg not installed - the static-ffmpeg Python package will be used as a fallback"
}

# ---- 4. fonts ----
$fonts = Join-Path $Engine "fonts"
New-Item -ItemType Directory -Force $fonts | Out-Null
$urls = @{
    "Pretendard-SemiBold.otf"  = "https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/public/static/Pretendard-SemiBold.otf";
    "BlackHanSans-Regular.ttf" = "https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/blackhansans/BlackHanSans-Regular.ttf"
}
foreach ($k in $urls.Keys) {
    $dst = Join-Path $fonts $k
    if (-not (Test-Path $dst) -or (Get-Item $dst).Length -lt 10000) {
        Say "downloading font $k"
        try { Invoke-WebRequest $urls[$k] -OutFile $dst -UseBasicParsing -ErrorAction Stop } catch { Say "font download failed: $k (a Windows font will be used)" }
    }
}

# ---- 5. check ----
Say "checking"
& $py (Join-Path $Engine "autopilot.py") doctor
exit $LASTEXITCODE
