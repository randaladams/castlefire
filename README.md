# Castle Fire

A turn-based castle cannon game for Amazon Fire TV, built for the Fire TV Stick 4K (1st gen, Fire OS 6).
Lob shots over the mountain, read the wind, and knock down the CPU's castle first.
Castles break apart block by block and fall at 76% damage. A match is best 2 out of 3 games.

- Earn coins by winning games and matches; the loser earns a little for damage done.
- Spend them on the trebuchet, cannon and rocket (each shot costs coins), a longer aiming pointer, stronger walls,
  a bigger castle, and repair kits that rebuild blocks during a game. The CPU shops too.
- Hit the bird and it catches your shot, turns around, and drops it as a bomb when you press the button.
- Castles can stand at different heights, and the CPU's angle and power show only during its own shot.
- Two players: Blue and Red pass the remote. Every match starts even; between games the winner shops first, then the
  loser. Each player's angle and power hide once their turn ends. Two-player coins never mix with single-player ones.

![Aiming over the mountain](screenshot.png)

## Install on a Fire TV Stick

1. Go to Settings > My Fire TV. If there is no Developer Options entry, open About and select the device name 7 times.
2. In Developer Options, turn on Apps from Unknown Sources.
3. Install the free **Downloader** app from the Amazon Appstore and open it.
4. Enter `github.com/randaladams/castlefire/raw/main/castlefire.apk`, then choose Install.

## Controls

| Remote | Action |
| --- | --- |
| Up / Down | Angle (hold to move faster) |
| Left / Right | Power (hold to move faster) |
| Center button | Fire, use a repair kit, drop the bird's bomb, select |
| Menu or Play/Pause | Switch weapon, or pick a repair kit |
| Back | Pause; on the title screen, exit |

On a computer, open `index.html` and use the arrow keys, Enter, Escape, and W to switch weapon.

## Test options

Settings > Test options (also in the pause menu) sets any upgrade for you or the CPU, gives test coins, and
controls the bird and castle heights. Test upgrades are kept apart from the ones you earn.

## Change the game

Everything is in `app/game.html`. Weapons, prices, coins, wind, the bird and CPU skill are at the top of the script.
Run `./build.sh` to rebuild `castlefire.apk` and `index.html`, and raise `versionCode` in
`app/AndroidManifest.xml` for each new release.

The signing key lives in `signing/`, which is deliberately not in this repo. Updates install over the old
version only when they are signed with the same key.

The font is Caveat Brush, under the license in `font/LICENSE`.
