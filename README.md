# Shield SMP Resource Pack

> **Od 1. 1. 2027 se pack mění přímo na serveru. Co pushneš sem, se ve hře neukáže.**
> Server si ho sám složí a pošle hráčům, GitHub už k tomu nepotřebuje. Tohle repo zůstává jako záloha.

Jediný resource pack celého serveru: štíty, menu, base, světy, peníze, monumenty, tabulky duelů i ikony z ItemsAdderu.

## Jak něco přidat

1. Na Helkoru otevři server **Main** a zip se svými obrázky (uvnitř složka `assets/<jméno>/...`) nahraj do `plugins/EzyykPack/pridej`.
   Jednotlivé soubory můžeš měnit i rovnou v `plugins/EzyykPack/pack`.
2. Napiš `/pack reload` (ve hře jako operátor, nebo do konzole bez lomítka).

Hotovo. Server pack složí, zkontroluje a **hned** ho pošle všem, kdo jsou ve hře. Restart není potřeba.
Když je v něm chyba, napíše ti ji a hráčům zůstane ten starý.

Nahrávej jen to, co jsi opravdu změnil, ne celý pack odsud. Na serveru můžou být novější soubory a přepsal bys je.

## Jak to funguje

- Pack skládá a posílá jenom plugin **EzyykPack** na Mainu. Ve složce `plugins/EzyykPack` je:
  - `pack/` = naše soubory,
  - `prepis/` = obrázky, které mají přednost před těmi z ItemsAdderu,
  - `pridej/` = sem zip s novinkami, po reloadu se rozbalí do `pack/` a přesune do `pridane/`,
  - `hotovy.zip` = poslední hotový pack, dělá se sám.
- Když by zip přepsal společné soubory v `assets/minecraft/`, plugin se zastaví a vypíše je. Jestli to tak opravdu chceš, napiš `/pack reload prepis`.
- Pack má pořád stejné ID, takže nová verze u hráče nahradí starou a v seznamu packů je vždycky jen jeden.
- Je povinný. Kdo ho odmítne, na server se nedostane.
- `server.properties` má `resource-pack=` prázdné, `EzyykShields` má v configu `pack.enabled: false`, ostatní pluginy `pack.merged: true`. Nezapínat zpátky, hráč by dostal pack dvakrát.
- Jestli hráč pack má, řekne ostatním pluginům `EzyykShields.hasPack(player)`.

## Pack z ItemsAdderu

Plugin si ho bere sám z `plugins/ItemsAdder/output/generated.zip`. Když v ItemsAdderu něco změníš, napiš `/iazip` a potom `/pack reload`.

## Značky hodností (OWNER, MOD, VIP...)

Kreslí je `Minecraft server/tagy/tagy.py` ve stylu našich menu a jsou na dvou místech:

- `prepis/` = obrázky, které mají přednost před těmi z ItemsAdderu. Znaky zůstaly stejné (`%img_ezyyk_owner%`, `%img_mod%`...), takže se v configech nic neměnilo. Přežijí i nový `/iazip`.
- `pack/assets/tagy` a `pack/assets/minecraft/font/` = nové znaky `\uE7A0` až `\uE7A9` (owner, admin, mod, eventer, creator, shield, mvp, vip, sub, player). Písmo se při skládání spojí s tím z ItemsAdderu.

## Pravidla

- Každý plugin má svou složku v `assets/` (`shieldsmp`, `smpbase`, `smprtp`, `smpeco`, `monumenty`). Nový si založí další.
- Soubory v `assets/minecraft/` jsou společné pro všechny. Nepřepisovat, jen doplňovat.
- `pack.py`, `pack.json` a zipy v `hotove/` jsou ze starého systému. Server je už nečte, nech je tu jako zálohu.
- Repo je veřejné, nedávej sem hesla ani nic tajného.
