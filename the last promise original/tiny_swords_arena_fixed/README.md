# Tiny Swords Arena - Fixed Asset Edition

Versi ini memperbaiki tampilan kotak ungu/magenta dengan cara:

- Path asset dibuat benar dari lokasi project, bukan dari folder kerja terminal.
- Asset karakter langsung diambil dari `Tiny Swords (Free Pack)`.
- Player memakai **Blue Warrior** dengan animasi idle, run, dan attack.
- Musuh memakai **Red Warrior**, **Purple Lancer**, dan **Red Archer**.
- Map memakai tileset, water, foam, bangunan, pohon, batu, semak, resource gold/wood/meat, particle dust/explosion, dan UI custom.

## Cara menjalankan

```bash
pip install -r requirements.txt
python main.py
```

Di Windows bisa langsung klik `run_game.bat`.

## Kontrol

- `WASD` atau `Arrow`: bergerak
- `SPACE` / klik kiri: serang
- `SHIFT`: sprint
- `P`: pause
- `R`: restart saat game over
- `ESC`: kembali ke menu

## Struktur penting

```text
main.py
src/
  config.py
  game.py
  core/assets.py
  core/animation.py
  entities.py
  world.py
  ui.py
assets/tiny_swords/
  Buildings/
  Units/
  Terrain/
  UI Elements/
  Particle FX/
```
