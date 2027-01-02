#!/usr/bin/env bash
# Put the SightCircuit icon in this user's application menu (work-order item L45), on the owner's click in the Frame
# manager's session. No root, no network; it does not start the app. It writes three files and nothing else:
#   artifacts/camera-hud/app-settings                         the settings scripts/start_app.sh reads
#   ~/.local/share/icons/hicolor/scalable/apps/sightcircuit.svg
#   ~/.local/share/applications/sightcircuit.desktop          (both under $XDG_DATA_HOME when it is set)
# Each carries X-SightCircuit=1; a file at one of these places without it is never replaced or removed.
#
#   install_app_icon.sh --region X0,Y0,X1,Y1 --rotation N --alignment SX,SY,OX,OY,TURN
#                       [--pictures copies|copies-in-turn|copies-in-room|copies-by-box|shared|shared-shown|vulkan] [--longest SECONDS]
#                       (100 to 1800; over 100 not with copies of any kind)
#   install_app_icon.sh --remove
set -euo pipefail
export LC_ALL=C.UTF-8

refuse() { echo "install_app_icon: $1" >&2; exit 1; }
usage() {
    echo "Usage: install_app_icon.sh --region X0,Y0,X1,Y1 --rotation N --alignment SX,SY,OX,OY,TURN" \
        "[--pictures copies|copies-in-turn|copies-in-room|copies-by-box|shared|shared-shown|vulkan] [--longest SECONDS] | --remove" >&2
    exit 2
}

[ "$(id -u)" -ne 0 ] || refuse "run it as the headset's own user, not as root"
sightcircuit_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
[[ $sightcircuit_root != *[[:cntrl:]]* ]] || refuse "the checkout's path has a control character in it"

remove='' settings_text='X-SightCircuit=1'$'\n' given=' '
while [ "$#" -gt 0 ]; do
    case "$1" in
        --remove) remove=1; shift; continue ;;
        --region|--rotation|--alignment|--pictures|--longest)
            [ "$#" -ge 2 ] || usage
            option="$1" value="$2"; shift 2 ;;
        --region=*|--rotation=*|--alignment=*|--pictures=*|--longest=*)
            option="${1%%=*}" value="${1#*=}"; shift ;;
        *) usage ;;
    esac
    [[ $given != *" $option "* ]] || refuse "$option was given twice"
    given+="$option "
    # One line of plain characters; what each setting may be is start_app.sh's check, below.
    [[ $value =~ ^[0-9a-z.,-]{1,120}$ ]] || refuse "$option: not a usable value"
    key="${option#--}"
    settings_text+="${key^^}=$value"$'\n'
done
if [ -n "$remove" ]; then
    [ "$given" = ' ' ] || usage
else
    for option in --region --rotation --alignment; do
        [[ $given == *" $option "* ]] || usage
    done
fi

data_home="${XDG_DATA_HOME:-}"
if [[ $data_home != /* ]]; then  # A relative path is not valid there and is ignored.
    [[ ${HOME:-} == /* ]] || refuse "HOME is not set"
    data_home="$HOME/.local/share"
fi
[[ $data_home != *[[:cntrl:]]* ]] || refuse "the data directory's path has a control character in it"
settings="$sightcircuit_root/artifacts/camera-hud/app-settings"
icon="$data_home/icons/hicolor/scalable/apps/sightcircuit.svg"
entry="$data_home/applications/sightcircuit.desktop"

present() { [ -e "$1" ] || [ -L "$1" ]; }
own() { [ -f "$1" ] && [ ! -L "$1" ] && grep -qxE '(<!-- )?X-SightCircuit=1( -->)?' -- "$1"; }

if [ -n "$remove" ]; then
    foreign=''
    for path in "$entry" "$icon" "$settings"; do
        if ! present "$path"; then
            continue
        elif own "$path"; then
            rm -f -- "$path"
            echo "Removed: $path"
        else
            foreign=1
            echo "Left alone, not SightCircuit's: $path" >&2
        fi
    done
    [ -z "$foreign" ] || exit 1
    echo "The SightCircuit icon is removed."
    exit 0
fi

for path in "$settings" "$icon" "$entry"; do
    ! present "$path" || own "$path" || refuse "there is another file at $path; nothing was written"
done

staged=''
trap '[ -z "$staged" ] || rm -f -- "$staged"' EXIT
# Standard input to a new file beside its place; ``place`` then moves it there in one step.
stage() {
    mkdir -p -- "$(dirname -- "$1")"
    staged="$(mktemp -- "$1.XXXXXX")"
    cat >"$staged"
}
place() {
    chmod "$2" -- "$staged"
    mv -fT -- "$staged" "$1"
    staged=''
    echo "Wrote: $1"
}

# A string in a desktop entry: a backslash is written twice.
entry_string() { printf '%s' "${1//\\/\\\\}"; }
# One quoted argument of Exec: ", `, $ and \ escaped, % doubled; then the whole as a string.
entry_argument() {
    local text="$1"
    text="${text//\\/\\\\}"
    text="${text//\"/\\\"}"
    text="${text//\`/\\\`}"
    text="${text//\$/\\\$}"
    text="${text//%/%%}"
    entry_string "\"$text\""
}

stage "$settings" <<<"${settings_text%$'\n'}"
checked="$(bash "$sightcircuit_root/scripts/start_app.sh" --check-settings "$staged" 2>&1)" \
    || refuse "${checked:-the settings could not be checked}; nothing was written"
place "$settings" 600
stage "$icon" <<'SVG'
<?xml version="1.0" encoding="UTF-8"?>
<!-- X-SightCircuit=1 -->
<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#0b0720"/><stop offset="0.65" stop-color="#4a1470"/>
    </linearGradient>
    <linearGradient id="sun" gradientUnits="userSpaceOnUse" x1="0" y1="27" x2="0" y2="83">
      <stop offset="0" stop-color="#ffb3ec"/><stop offset="0.45" stop-color="#ff5fd2"/><stop offset="1" stop-color="#8a45ff"/>
    </linearGradient>
    <linearGradient id="ground" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#2c0f52"/><stop offset="1" stop-color="#0d0620"/>
    </linearGradient>
    <radialGradient id="glow" gradientUnits="userSpaceOnUse" cx="64" cy="60" r="52">
      <stop offset="0.62" stop-color="#ff4fd0" stop-opacity="0"/><stop offset="0.635" stop-color="#ff4fd0" stop-opacity="0.5"/><stop offset="1" stop-color="#c03cff" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect x="4" y="4" width="120" height="120" rx="27" fill="url(#sky)"/>
  <circle cx="64" cy="60" r="52" fill="url(#glow)"/>
  <path fill="url(#sun)" d="M31.1 58A33 33 0 0 1 96.9 58zM31.1 62H96.9A33 33 0 0 1 96.2 67H31.8A33 33 0 0 1 31.1 62zM32.9 71H95.1A33 33 0 0 1 93.4 75H34.6A33 33 0 0 1 32.9 71zM37 79H91A33 33 0 0 1 87.7 83H40.3A33 33 0 0 1 37 79z"/>
  <path fill="url(#ground)" d="M4 83H124V97A27 27 0 0 1 97 124H31A27 27 0 0 1 4 97z"/>
  <path fill="none" stroke="#d44cff" stroke-width="1.6" d="M5 89H123M5 97.5H123M8.3 110H119.7M64 83L64 123M70.2 83L86 123M57.8 83L42 123M76.9 83L108.3 121M51.1 83L19.7 121M85.3 83L120.3 108.6M42.7 83L7.7 108.6M96.5 83L122.9 95.6M31.5 83L5.1 95.6M114.4 83L123 85.6M13.6 83L5 85.6"/>
  <path fill="none" stroke="#ff8ae4" stroke-width="2.4" d="M4 83H124"/>
  <g fill="none" stroke-linecap="round">
    <path stroke="#2af0ff" stroke-opacity="0.28" stroke-width="13" d="M21 47V36A15 15 0 0 1 36 21H47M81 21H92A15 15 0 0 1 107 36V47M107 81V92A15 15 0 0 1 92 107H81M47 107H36A15 15 0 0 1 21 92V81"/>
    <path stroke="#2af0ff" stroke-width="7" d="M21 47V36A15 15 0 0 1 36 21H47M81 21H92A15 15 0 0 1 107 36V47M107 81V92A15 15 0 0 1 92 107H81M47 107H36A15 15 0 0 1 21 92V81"/>
  </g>
</svg>
SVG
place "$icon" 644
stage "$entry" <<ENTRY
[Desktop Entry]
Type=Application
Version=1.0
Name=SightCircuit
Comment=Neon boxes name what you see
Exec=$(entry_argument "$sightcircuit_root/scripts/start_app.sh")
Icon=$(entry_string "$icon")
Terminal=false
Categories=Utility;
StartupNotify=true
X-SightCircuit=1
ENTRY
place "$entry" 644
echo "The SightCircuit icon is in the application menu, under Utilities. Take it away with: install_app_icon.sh --remove"
