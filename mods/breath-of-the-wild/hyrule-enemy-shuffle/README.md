# Hyrule Enemy Shuffle

An original custom profile for the community-made Breath of the Wild Randomizer. It shuffles selected overworld enemy camps between common Bokoblin, Lizalfos, and Moblin variants.

## What this download is

This combined ZIP contains the Hyrule Enemy Shuffle profile, setup notes, and an unmodified ZIP snapshot of the community randomizer's source code. It is **not** a ready-to-run app, a finished game-file patch, or a copy of Breath of the Wild.

The included `cover.svg` is original promotional art, not a gameplay screenshot.

## Requirements

- A legally obtained Wii U game dump and Cemu.
- RoccoDev's [Breath of the Wild Randomizer](https://github.com/roccodev/botw-randomizer). The included source snapshot does not contain its Git submodules; the upstream README explains how to clone recursively and build it. There is no ready-to-run release on GitHub.
- The randomizer's DLC enemy-camp data. Its built-in `#enemycamps` location requires AOC/DLC data.

## Setup

1. Download and extract this ZIP.
2. Follow the instructions in the bundled source archive's README to obtain its submodules and build the randomizer app.
3. Copy `profile.json` into the built application's `RandomizerProfiles` folder.
4. Start the randomizer, select **Hyrule Enemy Shuffle**, and generate output using your own game files.
5. Follow the randomizer and Cemu instructions for loading its generated `contents` files. Back up your game files first.

The source archive is from [RoccoDev's repository](https://github.com/roccodev/botw-randomizer) and includes its GPL-3.0 license. This is a source bundle, not an instant-install randomizer.

## Compatibility

This profile targets Breath of the Wild for Wii U and the Cemu workflow. Tears of the Kingdom has no Wii U version and cannot run in Cemu, so this pack does not support TOTK.
