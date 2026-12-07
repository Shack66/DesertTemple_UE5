# Desert Temple

A small first playable of a desert temple, explored in third person. Built with Blender 5.2 LTS and Unreal Engine 5.6.1 as the semester project for 3D Animation at UTP.

## Download the game

The Windows build is published in the **Releases** section:

**[Download the latest build](../../releases/latest)**

1. Download `DesertTemple_Windows.zip` and extract it completely.
2. Open the `Windows` folder and run `ProyectoFinal_Templo.exe`.

Requirements: Windows 10 or 11 (64-bit). A DirectX 12 graphics card is recommended.
Windows may show a SmartScreen warning because the executable is not signed: click *More info* and then *Run anyway*.

## Controls

| Key | Action |
| --- | --- |
| W A S D | Move |
| Mouse | Look around |
| E | Interact (pull levers, open doors) |

## What you can do

- Explore a two-floor temple with a monumental staircase.
- Pull the floor levers to unlock the sealed doors and light the torches.
- Open the doors that are already unlocked by pressing E near them.

## About the project

- **Engine:** Unreal Engine 5.6.1 (main level: `L_CryptBlockout_B`)
- **Modeling and textures:** Blender 5.2 LTS, with PBR materials and baked normal and AO maps
- **Interaction:** Blueprints (door, lever and torch actors that share one interaction interface)
