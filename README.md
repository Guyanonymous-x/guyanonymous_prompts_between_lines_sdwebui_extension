# Guyanonymous' Prompts Between Lines

An extension for **Forge Neo** and other WebUIs of the same family (Forge, reForge, AUTOMATIC1111). It adds a third choice, **between lines**, to the built-in **Prompts from file or textbox** script's *Insert prompts at the* option, next to *start* and *end*.

With **between lines**, each line from the list goes between the lines of the prompt box above:

```
Prompt box:                    List of prompt inputs:
masterpiece, best quality      a red fox in the snow
photo, 35mm film, soft light   an old lighthouse at dusk
```

makes these prompts:

```
masterpiece, best quality          masterpiece, best quality
a red fox in the snow              an old lighthouse at dusk
photo, 35mm film, soft light       photo, 35mm film, soft light
```

So you can keep one line that starts every prompt and one line that ends every prompt.

## How the prompt box is split

- The **last line** of the prompt box is the end. **Every line above it** is the start, so the start can be several lines.
- Empty lines are ignored when finding the last line.
- If the prompt box has only one line, there is nothing to go between, so each list line is added at the end (as with *end*). The console says so.
- **Negative prompt:** a list line written as options, such as `--prompt "an old lighthouse" --negative_prompt "people"`, puts its negative text between the lines of the negative prompt box in the same way. (The script reads options only when the whole line is options.)
- The other per-line options of the script (`--steps`, `--seed` and so on) work as usual.

## Install

- **From the WebUI:** open **Extensions ▸ Install from URL**, enter
  `https://github.com/Guyanonymous-x/guyanonymous_prompts_between_lines_sdwebui_extension`
  and click **Install**, then **Extensions ▸ Installed ▸ Apply and restart UI**.
- **With git:** in your WebUI's `extensions` folder, run
  ```
  git clone https://github.com/Guyanonymous-x/guyanonymous_prompts_between_lines_sdwebui_extension.git
  ```
  then restart the WebUI.
- **Without git:** download `Guyanonymous_PromptsBetweenLines_v1.0.zip` from https://github.com/Guyanonymous-x/guyanonymous_prompts_between_lines_sdwebui_extension/releases/latest, unzip it into your WebUI's `extensions` folder, then restart the WebUI.

Then pick **Prompts from file or textbox** under *Script* in txt2img or img2img: *Insert prompts at the* now shows **between lines**.

No extra Python packages are needed.

## How it works

The built-in script is not changed on disk. The extension adds the choice to the script's radio button and, only while a *between lines* job runs, places each list line between the start and end lines just before the image is made. With *start*, *end*, or any other choice, the script runs exactly as without the extension. It also works with copies of the script that have extra choices.

## License

PolyForm Noncommercial 1.0.0, with a "what you make is yours" note: see [LICENSE.md](LICENSE.md).
