# Penjelasan OOP pada Tiny Swords Arena

Project ini sudah diperkuat agar lebih mudah dijelaskan sebagai project OOP.

## 1. Inheritance

Inheritance terlihat pada file `src/entities.py`.

```python
class GameObject(ABC):
    ...

class Character(GameObject):
    ...

class Player(Character):
    ...

class Enemy(Character):
    ...
```

Artinya:

- `Player` dan `Enemy` mewarisi fitur dari `Character`.
- `Character` mewarisi fitur dasar dari `GameObject`.
- `Decoration`, `Collectible`, `Projectile`, `Effect`, dan `FloatingText` juga mewarisi `GameObject`.

## 2. Enkapsulasi

Data dan perilaku objek dibungkus dalam class masing-masing.

Contoh:

- `Player` menyimpan `hp`, `pos`, `rect`, `velocity`, `attack_timer`, dan method seperti `start_attack()`, `damage()`, `update()`, `draw()`.
- `Enemy` menyimpan `hp`, `speed`, `attack_range`, `damage_value`, dan logic mengejar/menyerang player.
- `Decoration` menyimpan image, posisi tanah, collision rect, cover rect, dan logic draw/update sendiri.

## 3. Abstraksi

`GameObject` memakai `ABC` dan `@abstractmethod`.

```python
class GameObject(ABC):
    @abstractmethod
    def update(self, dt):
        raise NotImplementedError

    @abstractmethod
    def draw(self, surface):
        raise NotImplementedError
```

Artinya setiap objek game harus punya `update()` dan `draw()`, tetapi detail cara update/draw berbeda-beda di setiap class.

## 4. Polymorphism

Polymorphism terlihat di `src/world.py` ketika banyak objek berbeda dimasukkan ke satu list dan digambar dengan method yang sama.

```python
for obj in sorted(drawables, key=lambda o: getattr(o, "sort_y", o.rect.bottom)):
    obj.draw(surface)
```

Objek yang dipanggil bisa berupa:

- `Decoration`
- `Collectible`
- `Enemy`
- `Projectile`
- `Effect`
- `Player`

Masing-masing punya `draw()` sendiri, tetapi World cukup memanggil `obj.draw(surface)`.
