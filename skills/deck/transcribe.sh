#!/bin/bash
# Transcribe a voice note locally with whisper.cpp: writes <recording>.txt beside the recording.
#   transcribe.sh <recording: m4a, mp3, wav, …> [--timestamps] [--lang en|auto|…] [--model <ggml model file>]
# The model is --model, else $WHISPER_MODEL, else the first ggml-*.bin in ${XDG_DATA_HOME:-~/.local/share}/whisper.
# Needs ffmpeg and whisper.cpp's whisper-cli on PATH.
set -euo pipefail
usage() { sed -n '2,5p' "$0" | sed 's/^# \{0,1\}//'; exit 1; }
[ $# -ge 1 ] || usage
case $1 in -h|--help) usage ;; esac
in=$1; shift
stamps=0; lang=auto; model=${WHISPER_MODEL:-}
while [ $# -gt 0 ]; do
  case $1 in
    --timestamps) stamps=1 ;;
    --lang) [ $# -ge 2 ] || usage; lang=$2; shift ;;
    --model) [ $# -ge 2 ] || usage; model=$2; shift ;;
    *) usage ;;
  esac
  shift
done
[ -f "$in" ] || { echo "error: $in not found" >&2; exit 1; }
command -v ffmpeg >/dev/null || { echo "error: ffmpeg not found on PATH. If it is installed, put its folder on PATH (setup's check.py shows where it is); if not, install ffmpeg (macOS: brew install ffmpeg)." >&2; exit 1; }
command -v whisper-cli >/dev/null || { echo "error: whisper-cli not found on PATH. If it is installed, put its folder on PATH (setup's check.py shows where it is); if not, install whisper.cpp (macOS: brew install whisper-cpp)." >&2; exit 1; }
if [ -z "$model" ]; then
  dir=${XDG_DATA_HOME:-$HOME/.local/share}/whisper
  model=$(ls "$dir"/ggml-*.bin 2>/dev/null | head -1 || true)
fi
[ -n "$model" ] && [ -f "$model" ] || {
  echo "error: no whisper model. Download one (e.g. ggml-large-v3-turbo-q5_0.bin, with whisper.cpp's models/download-ggml-model.sh) into ${XDG_DATA_HOME:-$HOME/.local/share}/whisper, or pass --model." >&2; exit 1; }
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
out=${in%.*}.txt
rm -f "$out"    # never leave an earlier transcript looking like this one
ffmpeg -v error -y -i "$in" -ar 16000 -ac 1 -c:a pcm_s16le "$tmp/note.wav"
# Plain words by default (-nt); with --timestamps, whisper-cli's own [00:00:01.000 --> …] lines. No array: an empty
# one is an "unbound variable" under set -u in the bash 3.2 macOS ships.
nt=-nt
[ "$stamps" = 1 ] && nt=
if ! whisper-cli -m "$model" -f "$tmp/note.wav" -l "$lang" $nt 2>"$tmp/log" > "$tmp/out.txt"; then
  cat "$tmp/log" >&2; echo "error: whisper-cli failed; no transcript written" >&2; exit 1
fi
[ -s "$tmp/out.txt" ] || { cat "$tmp/log" >&2; echo "error: the transcript is empty; nothing written" >&2; exit 1; }
mv "$tmp/out.txt" "$out"
echo "$out"
