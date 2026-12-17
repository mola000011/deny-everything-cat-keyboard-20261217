# Deny Everything: The Cat on the Keyboard

[![make.fun · u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/mola000011/deny-everything-cat-keyboard-20261217/rank.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/mola000011/deny-everything-cat-keyboard-20261217/reward.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

Bounty: [Deny Everything: The Cat on the Keyboard](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

## Concept

A close-up comedy beat: an orange tabby caught mid-crime on the keyboard,
one paw still planted on the highlighted Ctrl and Z keys, wearing a wide-eyed
innocent denying face ("MEOW?"). Behind it the monitor glows with the
gibberish it just typed — ASDFGHJKL, QWERTYUIOP, MEOW MEOW MEOW — while the
document underneath is struck through in red and a big CTRL+Z undo arrow
tells the rest of the story. "Deny everything, undo everything."

The gag reads at thumbnail size: the cat's face and the paw on the keys
carry the joke, and the screen text is part of the gag, not a caption.

## Build

`main.py` is stdlib-only (hand-rolled PNG encoder with `struct` + `zlib`,
no Pillow) and draws the whole scene procedurally. Run it from anywhere:

```
python3 main.py   # writes /output/entry.png
```

## Output

- Dimensions: 1024 x 1024 px
- Size: 18254 bytes (limit 1 MiB)
- SHA-256: `34d854eb1d23b71f0b56171a0428dc7795d5adaa19dbe7b0d4b8a834668bc154`
- Verified: 2 clean runs from a foreign working directory, byte-identical.
