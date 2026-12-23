---
name: local-image-generation
description: Generate images for free on a local NVIDIA laptop GPU (6 GB VRAM is enough) with the open-source Z-Image Turbo model and stable-diffusion.cpp, so Kiro or any other agent can make images without paid APIs or ChatGPT. Use when the user wants image generation in Kiro, wants to replace ChatGPT/Codex image generation, or asks for coloring-book pages or illustrations on their own machine.
license: MIT
metadata:
  author: PlusPioneers
  version: "1.0.0"
---

# Local image generation (free)

Kiro's models cannot draw images (see [kiro-setup](../kiro-setup/SKILL.md)). This setup gives any agent a free, local image generator it can call from the shell. No MCP server is needed: the agent runs [scripts/gen.sh](scripts/gen.sh).

## Why this stack

| Choice | Reason |
|---|---|
| [stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp) (MIT) | Single program, no Python/PyTorch (saves ~3-5 GB of disk) |
| **Vulkan** build (31 MB) | Works on NVIDIA/AMD/Intel; the CUDA build plus runtime is ~1 GB |
| [Z-Image Turbo](https://huggingface.co/leejet/Z-Image-Turbo-GGUF) Q4_K (Apache-2.0) | Strong quality, 8 steps, runs on 4 GB VRAM ([official guide](https://github.com/leejet/stable-diffusion.cpp/wiki/How-to-Use-Z%E2%80%90Image-on-a-GPU-with-Only-4GB-VRAM)) |

Total disk: about 7 GB. Put it on a drive with space (never a full system drive).

## Install (Windows, Git Bash)

```bash
T=/e/image-tools; mkdir -p $T/models $T/sd && cd $T
# pick the latest *-bin-win-vulkan-x64.zip from https://github.com/leejet/stable-diffusion.cpp/releases
curl -sL -o sd.zip <vulkan zip url> && unzip -q sd.zip -d sd && rm sd.zip
cd models
curl -sL -O https://huggingface.co/leejet/Z-Image-Turbo-GGUF/resolve/main/z_image_turbo-Q4_K.gguf          # 3.7 GB
curl -sL -O https://huggingface.co/unsloth/Qwen3-4B-Instruct-2507-GGUF/resolve/main/Qwen3-4B-Instruct-2507-Q4_K_M.gguf  # 2.5 GB text encoder
curl -sL -O https://huggingface.co/Comfy-Org/z_image_turbo/resolve/main/split_files/vae/ae.safetensors   # 0.3 GB VAE
```

## Use

```bash
IMAGE_TOOLS=/e/image-tools bash scripts/gen.sh "<prompt>" out.png [seed]
```

Tested on an RTX 4050 Laptop (6 GB), 24 GB RAM, 768x1024: **~99 s for the first image, ~29 s after** → 50 pages in ~25 minutes, no daily limit.

From Kiro CLI, just ask: *"Run `bash scripts/gen.sh '<prompt>' raw/xx01.png` for each line of scenes.txt, then look at each image and list any with wrong anatomy."* Kiro's Claude models can read the images to validate them.

## Coloring-book prompt (tested)

```text
children's coloring book page, pure black ink outlines only on pure white paper, every area left empty white for coloring,
no gray, no shading, no shadows, no filled black areas, thick uniform lines, <scene>
```

Stating counts ("a cow with four legs") fixes anatomy.

## Known limits

- **Gray tints remain** (cow spots, cheeks, ear insides) even when the prompt forbids them; `--cfg-scale 1.0` means negative prompts are ignored. Fix in post-processing: keep only dark pixels as lines and turn grays white, then validate.
- It sometimes adds a border frame; trim or regenerate.
- Use a different seed (`-s`) to get a new picture for a rejected page.
