#!/usr/bin/env bash
# What the SightCircuit icon runs (work-order item L45): the app's launch screen, with the settings that
# scripts/install_app_icon.sh wrote. It installs nothing and starts nothing else; what is missing, and an app that could
# not open, it says in one sentence. It waits for the app, passes SIGTERM, SIGINT and SIGHUP on to it, and ends with its
# exit code. The app itself allows one at a time (exit code 3). Each start's output has a log of its own,
# artifacts/camera-hud/app/app-<UTC time>-<process id>.log; the last two are kept.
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

# refuse SENTENCE [EXIT CODE]: say it where the wearer can see it, and end. The icon has no terminal: a dialog first.
refuse() {
    printf 'SightCircuit: %s\n' "$1" >&2
    if command -v kdialog >/dev/null 2>&1 && kdialog --title SightCircuit --sorry "$1" >/dev/null 2>&1; then
        :
    elif command -v notify-send >/dev/null 2>&1; then
        notify-send SightCircuit "$1" >/dev/null 2>&1 || :
    fi
    exit "${2:-1}"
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
            PICTURES) [[ $value =~ ^(copies|copies-in-turn|copies-in-room|copies-by-box|shared|shared-shown|vulkan)$ ]] || return 1; pictures="$value" ;;
            LONGEST)
                [[ $value =~ ^[1-9][0-9]{2,3}$ ]] && ((value <= 1800)) || return 1
                longest="$value" ;;
        esac
    done <"$1"
    for key in X-SightCircuit REGION ROTATION ALIGNMENT; do
        wrong="$key"
        [[ $seen == *" $key "* ]] || return 1
    done
    # A run on copied pictures, which is also the app's default, is at most 100 seconds.
    if [ -n "$longest" ] && ((longest > 100)) && [[ -z $pictures || $pictures = copies* ]]; then
        wrong=LONGEST
        return 1
    fi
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

own_log="$app_logs/app-$(date -u +%Y%m%dT%H%M%S.%NZ)-$$.log"
{ mkdir -p -- "$app_logs" && : >"$own_log"; } 2>/dev/null \
    || refuse "The app cannot write its files, so it did not start."

app_arguments=(--app --manifest "$app_manifest" --region "$region" --rotation "$rotation" "--alignment=$alignment")
[ -z "$pictures" ] || app_arguments+=(--pictures "$pictures")
[ -z "$longest" ] || app_arguments+=(--longest "$longest")

app_process='' passed=''
# shellcheck disable=SC2329  # The traps below call it.
pass_on() {
    passed="$1"
    [ -z "$app_process" ] || kill -s "$1" "$app_process" 2>/dev/null || :
}
for name in TERM INT HUP; do
    # shellcheck disable=SC2064  # The name as it is now.
    trap "pass_on $name" "$name"
done

if [ "$own_locale" = unset ]; then unset LC_ALL; else export LC_ALL="$own_locale"; fi
# Job control for the app alone: without it bash starts a background process with SIGINT ignored, and a Ctrl-C in a
# terminal would reach the app twice.
set -m
"$app_python" scripts/camera_hud.py "${app_arguments[@]}" </dev/null >>"$own_log" 2>&1 &
app_process=$!
[ -z "$passed" ] || kill -s "$passed" "$app_process" 2>/dev/null || :  # One that came before there was an app.

# A signal ends ``wait`` early, so it is waited again until the app itself has ended: it stops the camera and saves its
# report first.
code=''
while :; do
    passed='' ended=0
    wait -f "$app_process" 2>/dev/null || ended=$?
    if [ "$ended" -ne 127 ] || [ -z "$code" ]; then code=$ended; fi  # A later 127: its end was read already.
    [ -n "$passed" ] || break
done
set +m
trap - TERM INT HUP

if [ "$code" -eq 3 ]; then  # Another app is running: its log stays, and this start had nothing to say.
    rm -f -- "$own_log"
    refuse "SightCircuit is already open." 3
fi
# Keep the last two logs, and any whose start is still running.
kept=0
logs=("$app_logs"/app-*Z-*.log)
for ((index = ${#logs[@]} - 1; index >= 0; index--)); do
    writer="${logs[index]##*-}"
    if ((kept < 2)); then
        kept=$((kept + 1))
    elif ! kill -0 "${writer%.log}" 2>/dev/null; then
        rm -f -- "${logs[index]}" || :
    fi
done
[ "$code" -ne 2 ] || refuse "The app could not open. Ask the Frame manager to look at its log." 2
exit "$code"
