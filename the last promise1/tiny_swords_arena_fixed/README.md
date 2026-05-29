# Tiny Swords Arena - Collision Cover Edition

Versi ini memakai asset asli dari **Tiny Swords Free Pack** dan sudah diperbaiki dari versi sebelumnya.

## Fitur perbaikan

- Window Pygame sudah memakai mode `RESIZABLE`, jadi tombol minimize, maximize/kotak, dan close di title bar Windows berfungsi normal.
- Saat window di-resize atau di-maximize, tampilan game otomatis di-scale mengikuti ukuran layar device user.
- Pohon dekorasi/parallax bergerak dari kanan ke kiri di menu dan arena.
- Collision untuk player dan musuh sudah ditambahkan pada rumah, castle, tower, barak, pohon, dan batu.
- Batu diperbesar dan tidak bisa ditembus.
- Semak diperbesar dan berfungsi sebagai tempat bersembunyi: player/musuh yang masuk ke area semak tidak terlihat di layar.
- Projectile panah juga akan berhenti ketika menabrak objek solid.
- Asset karakter Tiny Swords tetap dipakai untuk player, musuh, UI, bangunan, resource, particle, pohon, batu, dan semak.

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
