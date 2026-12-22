#!/bin/sh
# Adds the emoji of Unicode 7 to 17 to the Emoji+ keyboard (keyboard-custom-emoji 0.4.7).
# Run as root:  sh install.sh              add the missing emoji
#               sh install.sh --new-look   also show the old ones in the new style
#               sh install.sh --undo       back to the original
# The original images stay untouched; the new ones are in emoji-plus/.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
K=${KEYBOARD_DIR:-/usr/share/maliit/plugins/com/jolla/custom_emoji}
B="$K/original"
QML="EmojiLibrary.qml EmojiSymbolKey.qml EmojiCfgSymbolKey.qml EmojiConfiguration.qml"
[ -f "$K/EmojiLibrary.qml" ] || { echo "Emoji+ keyboard not found"; exit 1; }

restore() {
    [ -d "$B" ] || return 0
    # an older installer version saved fewer files
    for f in $QML; do [ ! -f "$B/$f" ] || cp -p "$B/$f" "$K/$f"; done
    rm -rf "$B" "$K/emoji-plus"
}

case "$1" in
--undo)
    [ -d "$B" ] || { echo "not installed"; exit 0; }
    restore
    echo "original restored" ;;
""|--new-look)
    tar tzf "$HERE/new.tar.gz" > /dev/null
    [ -z "$1" ] || tar tzf "$HERE/newlook.tar.gz" > /dev/null
    # a reinstalled keyboard package has original files again: the backup is stale then
    if (cd "$K" && sha256sum -c "$HERE/original.sha256" > /dev/null 2>&1); then rm -rf "$B" "$K/emoji-plus"; else restore; fi
    (cd "$K" && sha256sum -c "$HERE/original.sha256" > /dev/null 2>&1) || { echo "unknown keyboard version, nothing patched"; exit 1; }
    mkdir "$B" "$K/emoji-plus"
    for f in $QML; do cp -p "$K/$f" "$B/$f"; done
    if [ -z "$1" ]; then
        # old look: the keyboard's own images under a .png name (Qt reads GIF
        # data behind a .png name, not the other way round); they are not
        # shipped here, because they are not free to distribute
        for g in "$K"/emoji/*.gif; do
            n=${g##*/}; n=${n%.gif}
            [ -n "$n" ] && cp -p "$g" "$K/emoji-plus/$n.png"
        done
    else
        tar xzf "$HERE/newlook.tar.gz" -C "$K/emoji-plus"
    fi
    tar xzf "$HERE/new.tar.gz" -C "$K/emoji-plus"
    chmod 755 "$B" "$K/emoji-plus"
    chmod 644 "$K"/emoji-plus/*
    cat "$HERE/EmojiLibrary.qml" > "$K/EmojiLibrary.qml"
    # a "#" in a file name must be escaped in a URL
    for f in EmojiSymbolKey.qml EmojiCfgSymbolKey.qml; do
        sed 's/"emoji\/" + caption + ".gif"/"emoji-plus\/" + caption.replace("#", "%23") + ".png"/' "$B/$f" > "$K/$f"
        grep -q emoji-plus "$K/$f" || { restore; echo "patching failed, original restored"; exit 1; }
    done
    # enlarged preview: the font shows emoji in black and white and combined ones in pieces
    sed -i 's|^\( *\)y: parent.y - popper.height + Theme.paddingSmall$|&\n\1Image {\n\1    id: popperImage\n\1    anchors.centerIn: parent\n\1    width: Math.min(parent.width, parent.height) * 0.75\n\1    height: width\n\1    visible: emojiKeyboard.useColor === 1\n\1    source: visible \&\& popper.visible \&\& aEmojiSymbolKey.caption !== "" ? "emoji-plus/" + aEmojiSymbolKey.caption.replace("#", "%23") + ".png" : ""\n\1}|; s|^\( *\)id: popperText$|&\n\1visible: emojiKeyboard.useColor !== 1|' "$K/EmojiSymbolKey.qml"
    [ "$(grep -cE "id: popperImage|visible: emojiKeyboard.useColor !== 1" "$K/EmojiSymbolKey.qml")" = 2 ] || { restore; echo "patching failed, original restored"; exit 1; }
    # settings page: below the notch band (sfos-notchband) while that is switched on
    sed -e 's|^import Sailfish.Silica 1.0$|&\nimport Nemo.Configuration 1.0|' \
        -e 's|^    id: page$|&\n    property int bandHeight: bandSetting.value \&\& portraitMode ? Screen.topCutout.y + Screen.topCutout.height : 0\n    ConfigurationValue {\n        id: bandSetting\n        key: "/desktop/lipstick-jolla-home/notchband/enabled"\n        defaultValue: false\n    }|' \
        -e 's|^        id: title$|&\n        y: page.bandHeight|' \
        -e 's|^        height: parent.height - title.height$|        height: parent.height - y|' \
        -e 's|^        y: title.height$|        y: title.y + title.height|' "$B/EmojiConfiguration.qml" > "$K/EmojiConfiguration.qml"
    [ "$(grep -cE "import Nemo.Configuration|id: bandSetting|y: page.bandHeight|height: parent.height - y$|y: title.y \+ title.height" "$K/EmojiConfiguration.qml")" = 5 ] || { restore; echo "patching failed, original restored"; exit 1; }
    echo "installed, $(ls "$K/emoji-plus" | wc -l) emoji" ;;
*) echo "unknown option $1"; exit 1 ;;
esac
echo "now run as defaultuser: systemctl --user restart maliit-server"
