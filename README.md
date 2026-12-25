# Shield SMP Resource Pack

Jeden velký resource pack pro celý Shield SMP: štíty, menu, base, světy a peníze. **Každý nový obrázek nebo pack patří sem**,
pluginy už žádný vlastní pack neposílají.

## Jak něco přidat

1. Dej soubory do složky `pack/` (`pack/assets/<jméno>/...`). Celý hotový pack přidáš příkazem `python pack.py pridej cesta/k/packu.zip`.
2. Spusť `python pack.py sestav`. Zkontroluje pack a vyrobí nový zip v `hotove/` a `pack.json`.
3. Commitni všechno do větve `main`.
4. Počkej 5 minut (tak dlouho si GitHub pamatuje starý `pack.json`) a restartuj server.

Adresu ani sha1 nikam nepiš. Plugin EzyykShields (od 2.0.8) si při startu serveru přečte `pack.json` a pošle hráčům nejnovější pack.

## Pravidla

- Každý plugin má svou složku v `assets/` (`shieldsmp`, `smpbase`, `smprtp`, `smpeco`). Nový si založí další.
- Soubory v `assets/minecraft/` jsou společné pro všechny. Nepřepisovat, jen doplňovat.
- V configu pluginu má být `pack.merged: true`. Znamená to, že jeho obrázky jsou v tomhle packu.
- Staré zipy v `hotove/` nemaž hned, server je posílá až do restartu.
- Repo je veřejné, nedávej sem hesla ani nic tajného.

Hlavní pack serveru (`ezyyk-pack`, ikony do tabulky) je zatím zvlášť. Vyrábí ho ItemsAdder a je zamčený proti rozbalení.
