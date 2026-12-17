# Celeste Mauve (Old) browser launcher

**Play online:** [Mauve (Old) browser launcher](https://a-faus.github.io/celeste-mauve-old/)

This GitHub Pages project launches Mauve (Old) through the Webleste browser port. It prepares the shared Celeste base data, installs the official Everest 1.6722.0 stable runtime, installs Mauve (Old) with its required helpers, then opens the game.

## Mod archives

The launcher installs only the following map and helper archives. The browser verifies each archive's size and SHA-256 before installing it. The original Mauve (Old) ZIP is kept unchanged in `public-site/mods/MauveOld.zip` because the linked Google Drive download fails when fetched cross-origin from GitHub Pages. The six helper ZIPs are fetched from their CORS-enabled GameBanana file-cache URLs.

- Mauve (Old) 1.0.0
- Brokemia Helper 1.8.5
- Maddie's Helping Hand 1.40.10
- Isa's Grab Bag 1.7.3
- Contort Helper 1.5.5
- VivHelper 1.14.10
- Gravity Helper 1.2.33

The Mauve (Old) archive declares five helper dependencies. Its map record separately identifies Gravity Helper as missing, so the launcher includes that as a sixth helper. Everest is runtime support, not an extra mod archive.

## Browser storage

The browser reuses the Celeste base game and Everest runtime in the existing a-faus Ranked data folder to avoid storing a second 868 MB copy. On each start, this page clears the active mod folder and installs only this map's listed archives. Saves stay local on this device and are not uploaded or synced between browsers.

## Development and verification

Run `python tools/test_launcher_packages.py` to check the manifest and Everest runtime archive. Run `node --check public-site/public-boot.mjs` to check the startup script.

GitHub Pages publishes `public-site` through the workflow in `.github/workflows/pages.yml`. The base game is fetched from the separate Celeste browser package. Map and helper archives are requested from their sources listed in `public-site/package-manifest.json`.
