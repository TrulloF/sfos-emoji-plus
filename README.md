# sfos-emoji-plus

Adds 1,080 emoji (up to Unicode 17) to the Emoji+ keyboard for Sailfish OS (`keyboard-custom-emoji` 0.4.7 by Janne Edelman, 834 emoji). Unofficial patch; the keyboard must be installed first. Existing emoji keep their place; new ones fill the gaps and follow on extra pages.

Not included: skin tone variants, and the 9 emoji of Unicode 18 (not in the phone's Noto font).

    devel-su sh /home/defaultuser/emoji-plus/install.sh              # old emoji keep their look
    devel-su sh /home/defaultuser/emoji-plus/install.sh --new-look   # old ones in the new style too
    devel-su sh /home/defaultuser/emoji-plus/install.sh --undo
    systemctl --user restart maliit-server                           # afterwards, as defaultuser

The images go to `emoji-plus/` in the keyboard's folder as PNG (Qt chooses the decoder by file extension, PNG data named .gif does not load); four QML files are changed, originals in `original/`. New images are rendered from the phone's `Noto-COLRv1.ttf` (Noto Color Emoji). With the default old look, the existing emoji are the keyboard's own images, copied on the phone under a `.png` name; they are not part of this repository.

The enlarged key preview shows the image too: as text, Sailfish draws emoji in black and white and splits combined ones (ZWJ sequences) into their parts. Apps that show emoji as text have the same limit.

The keyboard's settings page moves below the notch band of sfos-notchband (portrait, while the band is switched on); it is not a Silica page, so sfos-notchband itself cannot move it.

`tools/`: `analyse.py` (what is missing, from Unicode's emoji-test.txt), `render.py` (images, Playwright), `build.py` (EmojiLibrary.qml and archives). They expect a work folder with `work/an.py` (= analyse.py), `emoji/` (the keyboard's files and fonts from the phone) and `emojidata/emoji-test.txt`.

Copy the repository's files to `~/emoji-plus` on the phone before running `install.sh`. Run it again after a keyboard update.

## License and credits

Apache License 2.0 (see `LICENSE` and `NOTICE`), like Emoji+ itself, whose `EmojiLibrary.qml` is changed here. Emoji images from [Noto Color Emoji](https://github.com/googlefonts/noto-emoji) (SIL OFL 1.1 / Apache 2.0) by Google.
