# Shield SMP Resource Pack

Jediný resource pack celého serveru: štíty, menu, base, světy, peníze, monumenty, tabulky duelů i ikony z ItemsAdderu.
**Každý nový obrázek nebo pack patří sem**, nic jiného už server neposílá.

## Jak něco přidat

1. Dej soubory do složky `pack/` (`pack/assets/<jméno>/...`). Celý hotový pack přidáš příkazem `python pack.py pridej cesta/k/packu.zip`.
2. Spusť `python pack.py sestav`. Zkontroluje pack a vyrobí nový zip v `hotove/` a `pack.json`.
3. Commitni všechno do větve `main` a pushni.

Hotovo. Server si nové verze všimne sám **do 10 minut a restart nepotřebuje**. Kdo se pak připojí, stáhne si ji ještě před vstupem do světa.
Kdo už ji má, nestahuje nic. Adresu ani sha1 nikam nepiš.

## Jak to funguje

- Pack posílá jenom plugin **EzyykPack**. Každé 2 minuty se koukne na `pack.json`, novou verzi si sám stáhne, ověří sha1 a teprve pak ji začne dávat hráčům.
- Pack má pořád stejné ID, takže nová verze u hráče nahradí starou a v seznamu packů je vždycky jen jeden.
- Je povinný. Kdo ho odmítne, na server se nedostane.
- `server.properties` má `resource-pack=` prázdné, `EzyykShields` má v configu `pack.enabled: false`, ostatní pluginy `pack.merged: true`. Nezapínat zpátky, hráč by dostal pack dvakrát.
- Jestli hráč pack má, řekne ostatním pluginům `EzyykShields.hasPack(player)`.

## Pack z ItemsAdderu

Leží celý v `itemsadder/pack.zip` a do velkého packu ho přidá až `sestav`. Když v ItemsAdderu něco změníš, vygeneruj na serveru nový
(`/iazip`) a dej `python pack.py pridej generated.zip`. Pozná ho sám a vymění.

## Pravidla

- Každý plugin má svou složku v `assets/` (`shieldsmp`, `smpbase`, `smprtp`, `smpeco`, `monumenty`). Nový si založí další.
- Soubory v `assets/minecraft/` jsou společné pro všechny. Nepřepisovat, jen doplňovat.
- Staré zipy v `hotove/` nemaž, někdo je ještě může stahovat.
- Repo je veřejné, nedávej sem hesla ani nic tajného.
