#!/usr/bin/env bash
# What the SightCircuit icon runs (work-order item L45): the app's launch screen, with the settings that
# scripts/install_app_icon.sh wrote. One app at a time. It installs nothing and starts nothing else; what is missing it
# says in one sentence. The app's output goes to artifacts/camera-hud/app/app.log, the previous start's to app.log.1.
#
#   start_app.sh                        start the app
#   start_app.sh --check-settings FILE  only check a settings file (the installer's own check)
set -euo pipefail
own_locale="${LC_ALL-unset}"  # The app gets its own language back at the end.
export LC_ALL=C.UTF-8
umask 077

sightcircuit_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
app_manifest=artifacts/camera-hud/checkpoint-manifest.json
app_settings=artifacts/camera-hud/app-settings
app_logs=artifacts/camera-hud/app
app_python=.venv-replay/bin/python
region='' rotation='' alignment='' pictures='' longest='' wrong=''

# Say one sentence where the wearer can see it, and end. The icon has no terminal, so a dialog comes first.
refuse() {
    printf 'SightCircuit: %s\n' "$1" >&2
    if command -v kdialog >/dev/null 2>&1 && kdialog --title SightCircuit --sorry "$1" >/dev/null 2>&1; then
        :
    elif command -v notify-send >/dev/null 2>&1; then
        notify-send SightCircuit "$1" >/dev/null 2>&1 || :
    fi
    exit 1
}

# The rules of camera/region.py and runtime/scope.py, which the app applies again.
region_fits() {
    local number='(0|1|0?\.[0-9]{1,17}|1\.0{1,17})'
    [[ $1 =~ ^$number,$number,$number,$number$ ]] || return 1
    awk -F, '{ exit !($1 < $3 && $2 < $4 && $3 - $1 >= 0.05 - 1e-9 && $4 - $2 >= 0.05 - 1e-9) }' <<<"$1"
}

alignment_fits() {
    local scale='[0-4](\.[0-9]{1,17})?' offset='-?[01](\.[0-9]{1,17})?'
    [[ $1 =~ ^$scale,$scale,$offset,$offset,(0|90|180|270)$ ]] || return 1
    awk -F, '{ exit !($1 >= 0.25 && $1 <= 4 && $2 >= 0.25 && $2 <= 4 && $3 >= -1 && $3 <= 1 && $4 >= -1 && $4 <= 1) }' \
        <<<"$1"
}

# Read known KEY=VALUE lines, each at most once, and check every value. Nothing in the file is ever run.
# ``wrong`` names the first thing that is not right.
read_settings() {
    local line key value seen=' '
    while IFS= read -r line || [ -n "$line" ]; do
        key="${line%%=*}" value="${line#*=}"
        wrong="a line that is not a setting"
        [[ $line == *=* ]] || return 1
        [[ $key =~ ^(X-SightCircuit|REGION|ROTATION|ALIGNMENT|PICTURES|LONGEST)$ ]] || return 1
        wrong="$key"
        [[ $seen != *" $key "* ]] || return 1
        seen+="$key "
        case "$key" in
            X-SightCircuit) [ "$value" = 1 ] || return 1 ;;
            REGION) region_fits "$value" || return 1; region="$value" ;;
            ROTATION) [[ $value =~ ^(0|90|180|270)$ ]] || return 1; rotation="$value" ;;
            ALIGNMENT) alignment_fits "$value" || return 1; alignment="$value" ;;
            PICTURES) [[ $value =~ ^(copies|shared|shared-shown)$ ]] || return 1; pictures="$value" ;;
            LONGEST)
                [[ $value =~ ^[1-9][0-9]{2,3}$ ]] && ((value <= 1800)) || return 1
                longest="$value" ;;
        esac
    done <"$1"
    for key in X-SightCircuit REGION ROTATION ALIGNMENT; do
        wrong="$key"
        [[ $seen == *" $key "* ]] || return 1
    done
    wrong=''
}

if [ "$#" -eq 2 ] && [ "$1" = --check-settings ]; then
    read_settings "$2" || { echo "Not usable: $wrong" >&2; exit 1; }
    exit 0
elif [ "$#" -ne 0 ]; then
    echo "Usage: start_app.sh [--check-settings FILE]" >&2
    exit 2
fi

cd -- "$sightcircuit_root"
[ -f "$app_settings" ] && [ -r "$app_settings" ] \
    || refuse "The app's settings are missing. Ask the Frame manager to install the icon again."
read_settings "$app_settings" \
    || refuse "The app's settings cannot be used ($wrong). Ask the Frame manager to install the icon again."
[ -x "$app_python" ] && [ -f scripts/camera_hud.py ] \
    || refuse "The app's programs are not installed. Ask the Frame manager to set SightCircuit up."
[ -f "$app_manifest" ] \
    || refuse "The record of the checked programs is missing. Ask the Frame manager to check SightCircuit again."
command -v flock >/dev/null 2>&1 || refuse "The program flock is missing, so the app cannot start safely."

# The lock lives as long as descriptor 9, which the app keeps through exec; Python hands it to no process it starts.
app_lock=artifacts/camera-hud/app.lock
if [ -n "${XDG_RUNTIME_DIR:-}" ] && [ -d "$XDG_RUNTIME_DIR" ] && [ -w "$XDG_RUNTIME_DIR" ]; then
    app_lock="$XDG_RUNTIME_DIR/sightcircuit-app.lock"
fi
{ : >>"$app_lock"; } 2>/dev/null || refuse "The app cannot write its files, so it did not start."
exec 9>>"$app_lock"
flock -n 9 || refuse "SightCircuit is already open."

mkdir -p -- "$app_logs" 2>/dev/null || refuse "The app cannot write its files, so it did not start."
if [ -e "$app_logs/app.log" ]; then
    mv -f -- "$app_logs/app.log" "$app_logs/app.log.1" 2>/dev/null \
        || refuse "The app cannot write its files, so it did not start."
fi
{ : >"$app_logs/app.log"; } 2>/dev/null || refuse "The app cannot write its files, so it did not start."

app_arguments=(--app --manifest "$app_manifest" --region "$region" --rotation "$rotation" "--alignment=$alignment")
[ -z "$pictures" ] || app_arguments+=(--pictures "$pictures")
[ -z "$longest" ] || app_arguments+=(--longest "$longest")
if [ "$own_locale" = unset ]; then unset LC_ALL; else export LC_ALL="$own_locale"; fi
exec "$app_python" scripts/camera_hud.py "${app_arguments[@]}" </dev/null >>"$app_logs/app.log" 2>&1
