# Tiny Swords Arena - Fixed Collision Map Edition

Versi ini sudah diperbaiki dari ZIP project sebelumnya dan sudah menyertakan seluruh isi asset dari `Tiny Swords (Free Pack)` ke folder `assets/tiny_swords/`.

## Perbaikan utama

- Semua asset dari free pack disalin ke dalam project, termasuk folder Buildings, Units, Terrain, UI Elements, Particle FX, dan file `.aseprite` dari pack.
- Bug pohon bergerak/geser menyamping diperbaiki dengan memakai frame pohon yang benar, yaitu ukuran frame `192x256`, lalu dibuat static agar tidak ikut animasi seperti karakter.
- Posisi pohon, rumah/bangunan, batu, dan semak diperbaiki memakai sistem `foot anchor` / `midbottom`, sehingga objek menempel pada tanah dan bayangannya.
- Batu dan semak diperbesar agar tidak terlalu kecil di map.
- Ukuran arena diperbesar dari `1024x640` menjadi `1280x768`.
- Collision ditambahkan untuk pohon, batu, semak, dan bangunan/rumah.
- Player dan musuh sama-sama tidak bisa menembus objek collision.
- Panah musuh archer juga akan berhenti jika mengenai obstacle.
- Tampilan menu awal diperbaiki agar tombol dan panel tidak pecah/terlalu menumpuk.

## Cara menjalankan

```bash
pip install -r requirements.txt
python main.py
```

Di Windows bisa langsung klik:

```text
run_game.bat
```

Di Linux/macOS:

```bash
./run_game.sh
```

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
requirements.txt
src/
  config.py
  game.py
  ui.py
  world.py
  entities.py
  core/
    assets.py
    animation.py
assets/tiny_swords/
  Buildings/
  Particle FX/
  Terrain/
  UI Elements/
  Units/
```
