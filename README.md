# Badders

Badminton in the terminal: a 3D court drawn in braille characters, a computer
opponent, and a shuttle that flies like a real one. Written in Python with no
required libraries. It also runs inside Neovim.

```text
 New game!                                                                                           medium
 *you 0 : 0 opponent                               ⣰⡀                                         power: normal
 hit at 137 km/h   now 13 km/h   height 7.3 m      ⠈⠘⡄
                                                     ⢱
                                                      ⡅
                                                      ⢸
                                                       ⡇
                                                       ⢸
                                                        ⡇
                                                        ⢱
                                                        ⠘⡄
                                                         ⢣
                                                         ⠸⡀
                                                          ⡇
                                                  ⡠⡀      ⢸
                                                ⣠⡠⢳⢇      ⠈⡆
                                    ⢀⣀⣀⣀⣀       ⠉⠁⢸ ⠁      ⢱       ⢀⣀⣀⣀⣀
                                    ⠸  ⢸ ⠉⢹⣉⣉⣏⣉⣉⣏⣉⣏⣏⣉⣉⣏⣉⣉⣏⣉⣹⣏⣉⣉⣏⣉⣹⠉⠁⢸  ⠸
                                    ⢸  ⢸ ⡔⢹⡝⠉⢹⠉⠉⡏⠉⠉⡏⠉⡭⡯⡍⠉⡏⠉⠉⣏⠉⢹⠉⠙⣽⠑⡄⢸  ⢸
                                    ⢸⠉⠉⡩⠋⢩⠋⠉⠉⠉⠉⠉⠉⠉⠉⠹⢍⣫⡯⣋⠉⣉⡉⠉⠹⠉⠉⠉⠉⠉⢫⠉⠫⡉⠉⢹
                                    ⢸⢀⠜⠉⡹⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⡩⠝⠙⣯⡉⠙⢟⠝⠉⠉⠉⠉⠉⠉⠉⠉⠹⡉⠙⢄⢸
                                   ⢀⠜⠃⢀⠎              ⡇⠉⠢⡄          ⠈⢆ ⠛⢄
                                  ⡠⠊ ⡰⠁              ⢠⢣  ⠈⠂⢄          ⠱⡀⠈⠢⡀
                                ⢠⠊⠉⢉⠝⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⡝⡟⡍⠉⠉⠉⠉⠙⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠙⢍⠉⠉⢢
                              ⢀⠔⠁ ⡠⠃                ⢠⠃⡇⢣                 ⠣⡀ ⠑⢄
                             ⡰⠁ ⢀⠔⠁                 ⠘ ⡇⠘                  ⠑⢄  ⠱⡀
                           ⡠⠊  ⡠⠊                     ⡇                    ⠈⠢⡀ ⠈⠢⡀
                         ⢀⠔⠁  ⡔⠁                      ⡇                      ⠑⡄  ⠑⢄
                        ⡔⠁  ⢠⠊                        ⡇                       ⠈⢢   ⠑⡄
                      ⡠⠚⠒⠒⠒⡲⠓⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⡗⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠳⡒⠒⠒⠚⠢⡀
                    ⢀⠎   ⢀⠎                           ⡇                          ⠈⢆   ⠈⢆
                   ⠐⠓⠒⠒⠒⠒⠓⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠓⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠓⠒⠒⠒⠒⠓
```

You run to the shuttle automatically. You choose the shot, the aim, the power and,
most importantly, the timing.

## Install

You need Python 3.9 or newer, on Linux or macOS, and a terminal with 24-bit colour.

```sh
pipx install git+https://github.com/petedodd/badders
badders
```

For smooth graphics in Ghostty or Kitty (press `g` in the game), include Pillow:

```sh
pipx install "badders[pixels] @ git+https://github.com/petedodd/badders"
```

Or run it from a copy of this repository, without installing:

```sh
git clone https://github.com/petedodd/badders
cd badders
python3 -m badders
```

## Programs

| Command | What it does |
| --- | --- |
| `badders` | A full game against the computer, first to 21 |
| `badders practice` | The opponent feeds you shots and you time the swing (`space`) |
| `badders look` | Watch shots from any angle |
| `badders lab` | Physics lab: change speed and angle, compare air with no air |

## Keys in a match

| Key | Action |
| --- | --- |
| `1` `2` `3` `4` | Swing: clear, drop, smash, lift. When serving, `1` or `4` is high, `2` or `3` is low |
| `h` `l` | Hold while you swing to aim left or right, as you see it on screen |
| `k` `j` | More or less power: soft, normal or hard. It goes back to normal after each shot |
| arrows, `+` `-` | Move the view, zoom |
| `p` `c` | Player view, corner view |
| `d` | Difficulty: easy, medium, hard, expert |
| `s` | Slow motion |
| `a` | Air on or off, from the next hit |
| `e` | Dust on or off: a puff when a winning shot lands (off to start with) |
| `g` | Braille or pixel graphics |
| `n` | New game, when the last one is over |
| `q` | Quit |

Swing as the shuttle reaches the blue marker. Too early and it flies high and left;
too late and it goes low and right. More power sends clears, drops, lifts and serves
deeper, so they land closer to the back line, and makes a smash faster.

## Neovim

You need Neovim 0.11 or newer and `python3`. With [lazy.nvim](https://github.com/folke/lazy.nvim):

```lua
{ "petedodd/badders", cmd = "Badders" }
```

Then `:Badders` starts a match in a floating window, and `:Badders practice`, `look`
or `lab` starts the others. The game doesn't need installing separately.

Neovim doesn't tell the game when a key is let go, so holding `h` or `l` relies on key
repeat and is a little less smooth. Pixel graphics don't work there. To leave the game's
window without quitting, press `Ctrl-\` then `Ctrl-n`.

## How it works

The shuttle feels gravity and air drag that grows with the square of its speed, worked
out a thousandth of a second at a time. Some good places to start reading:

- `badders/physics.py`: how the shuttle flies
- `badders/camera.py`: turning 3D points into screen points
- `badders/shots.py`: finding the speed and angle for a shot
- `badders/opponent.py`: how the computer thinks, and the difficulty levels

Run the tests with `python3 -m tests`.

## Licence

MIT: see [LICENSE](LICENSE).
