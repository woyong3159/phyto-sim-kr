#!/bin/bash
# Travel vlog autopilot - macOS setup. No admin rights needed. Safe to run again.
# Usage:  bash setup_mac.sh
# Installs (inside this folder / ~/.local only): uv + Python 3.12 venv (.venv), Python packages,
# ffmpeg static build with zscale+libass (Homebrew's ffmpeg lacks zscale), fonts.
set -uo pipefail
ENGINE="$(cd "$(dirname "$0")" && pwd)"
cd "$ENGINE"
say() { echo "[setup] $*"; }
export PATH="$HOME/.local/bin:$HOME/.cargo/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"

# ---- 1. uv ----
if ! command -v uv >/dev/null 2>&1; then
  say "installing uv"
  curl -LsSf https://astral.sh/uv/install.sh | sh || { say "uv install failed"; exit 1; }
fi
UV="$(command -v uv)"
say "uv: $UV"

# ---- 2. Python venv + packages ----
PY="$ENGINE/.venv/bin/python"
if [ ! -x "$PY" ]; then
  say "creating Python 3.12 environment"
  "$UV" venv --python 3.12 "$ENGINE/.venv" || { say "uv venv failed"; exit 1; }
fi
say "installing Python packages (first time: a few minutes)"
"$UV" pip install --python "$PY" -r "$ENGINE/requirements.txt" || { say "pip install failed"; exit 1; }

# ---- 3. ffmpeg with zscale (iPhone HDR colour) ----
ff_ok() {  # capture first: with pipefail, grep -q closing the pipe early would look like a failure
  local f
  f="$("$1" -hide_banner -filters 2>/dev/null)" || return 1
  grep -q " overlay " <<<"$f" && grep -q " zscale " <<<"$f"
}
FF=""
if command -v ffmpeg >/dev/null 2>&1 && ff_ok "$(command -v ffmpeg)"; then FF="$(command -v ffmpeg)"; fi
if [ -z "$FF" ] && [ -x "$ENGINE/ffmpeg/ffmpeg" ] && ff_ok "$ENGINE/ffmpeg/ffmpeg"; then FF="$ENGINE/ffmpeg/ffmpeg"; fi
if [ -z "$FF" ]; then
  case "$(uname -m)" in arm64) ARCH=arm64 ;; *) ARCH=amd64 ;; esac
  mkdir -p "$ENGINE/ffmpeg"
  for tool in ffmpeg ffprobe; do
    ok=0
    for chan in release snapshot; do
      url="https://ffmpeg.martin-riedl.de/redirect/latest/macos/$ARCH/$chan/$tool.zip"
      say "downloading $tool ($ARCH $chan)"
      if curl -fsSL "$url" -o "$ENGINE/ffmpeg/$tool.zip"; then ok=1; break; fi
    done
    if [ "$ok" = 1 ]; then
      (cd "$ENGINE/ffmpeg" && unzip -o -q "$tool.zip" && rm -f "$tool.zip")
      chmod +x "$ENGINE/ffmpeg/$tool" 2>/dev/null
      xattr -d com.apple.quarantine "$ENGINE/ffmpeg/$tool" 2>/dev/null || true
    fi
  done
  if [ -x "$ENGINE/ffmpeg/ffmpeg" ] && ff_ok "$ENGINE/ffmpeg/ffmpeg"; then FF="$ENGINE/ffmpeg/ffmpeg"; fi
fi
if [ -z "$FF" ] && command -v brew >/dev/null 2>&1 && ! command -v ffmpeg >/dev/null 2>&1; then
  say "static ffmpeg unavailable - installing Homebrew ffmpeg (HDR clips get a simpler colour conversion)"
  brew install ffmpeg || true
fi
if [ -n "$FF" ]; then
  printf "%s" "$(dirname "$FF")" > "$ENGINE/ffmpeg_path.txt"
  say "ffmpeg: $FF"
elif command -v ffmpeg >/dev/null 2>&1; then
  say "using $(command -v ffmpeg) (no zscale: HDR clips get a simpler colour conversion)"
else
  say "ffmpeg not installed - the static-ffmpeg Python package will be used as a fallback"
fi

# ---- 4. fonts ----
mkdir -p "$ENGINE/fonts"
get_font() {
  local dst="$ENGINE/fonts/$1"
  if [ ! -s "$dst" ] || [ "$(wc -c < "$dst")" -lt 10000 ]; then
    say "downloading font $1"
    curl -fsSL "$2" -o "$dst" || { rm -f "$dst"; say "font download failed: $1 (a Mac font will be used)"; }
  fi
}
get_font Pretendard-SemiBold.otf "https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/public/static/Pretendard-SemiBold.otf"
get_font BlackHanSans-Regular.ttf "https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/blackhansans/BlackHanSans-Regular.ttf"

# ---- 5. check ----
say "checking"
"$PY" "$ENGINE/autopilot.py" doctor
