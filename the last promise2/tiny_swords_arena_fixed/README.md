# Tiny Swords Arena - OOP Visual Fix Edition

Versi ini memakai asset asli dari **Tiny Swords Free Pack** dan sudah diperbaiki dari versi sebelumnya.

## Fitur perbaikan

- Window Pygame tetap memakai mode `RESIZABLE`, jadi tombol minimize, maximize/kotak, dan close di title bar Windows berfungsi normal.
- Saat window di-resize atau di-maximize, tampilan game otomatis di-scale mengikuti ukuran layar device user.
- Bug pohon yang bergerak kanan-kiri sudah dihapus. Pohon sekarang diam di posisi map seperti rumah, hanya frame animasinya yang bergerak pelan.
- Letak rumah, pohon, batu, semak, item, dan karakter sudah memakai anchor kaki/tanah sehingga tidak terlihat mengambang dari bayangannya.
- Collision untuk player dan musuh sudah ditambahkan pada rumah, castle, tower, barak, pohon, dan batu.
- Batu dan semak diperbesar serta ditempatkan lebih rapi.
- Semak berfungsi sebagai tempat bersembunyi: player/musuh yang masuk ke area semak tidak terlihat di layar.
- Projectile panah berhenti ketika menabrak objek solid.
- Tampilan menu awal diperbaiki: pohon statis, panel 9-slice tidak pecah, tombol mulai lebih rapi, dan visual dibuat lebih mirip arena Tiny Swords.
- Struktur OOP diperkuat dengan inheritance, abstraksi formal, enkapsulasi, dan polymorphism.

## Cara menjalankan

```bash
pip install -r requirements.txt
python main.py
```

Atau di Windows:

```text
run_game.bat
```

## Kontrol

- WASD / Arrow: bergerak
- Shift: sprint
- Space / klik kiri: serang
- P: pause
- R: restart saat game over
- ESC: kembali ke menu

## Catatan OOP singkat

- `GameObject` adalah class abstrak untuk semua objek game.
- `Character` mewarisi `GameObject` dan menjadi parent untuk `Player` dan `Enemy`.
- `Decoration`, `Collectible`, `Projectile`, `Effect`, dan `FloatingText` juga mewarisi `GameObject`.
- World memanggil method `update()` dan `draw()` pada banyak jenis objek berbeda, sehingga polymorphism terlihat jelas.
