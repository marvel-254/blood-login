# Blood Login

A mobile-first login page written in [Blood](https://blood-lang.org) and compiled to WebAssembly. It is published with GitHub Pages.

**Live page:** https://marvel-254.github.io/blood-login/

> **Demo only.** There is no backend. Any email that looks valid and a password of 8 or more characters signs in locally in the tab. Nothing is sent anywhere. Do not type a real password.

## What is here

- The full page UI is Blood code in [`blood/src/`](blood/src): layout, colors, typography, text fields, the custom checkbox, validation, buttons, info messages, and the signed-in state. The six fragments are joined in name order into one Blood module at build time.
- Blood's official `pkg/ui` web host runs that code as WebAssembly. HTML/CSS only provides the viewport shell, a loading screen, the favicon, and styling for the native input overlay.
- Mobile-first single column below 980 px; a split brand-panel layout at 980 px and wider. The layout rebuilds on resize and device rotation.
- The form validates empty and invalid email addresses and passwords shorter than 8 characters. Enter submits from the password field.
- "Forgot password?", "Create an account", Google, and GitHub are wired to clear demo messages because no auth provider is connected.
- "Remember me" is a custom Blood-drawn checkbox with a full-row hit target.
- The host uses its Canvas 2D renderer, so the page does not need a GPU. It also works on browsers without WebGPU.

## Project layout

| Path | Purpose |
| --- | --- |
| `blood/src/01_core.blood` … `06_page.blood` | The login page: model, messages, drawing, validation, and state changes |
| `blood/frame.blood` | Thin Wasm exports that connect the Blood view to `ui.web.Surface` |
| `blood/package.blood` | Preview package manifest |
| `site/index.html` | Mobile-first HTML shell, loading screen, native input styling |
| `site/favicon.svg` | Favicon |
| `scripts/build.sh` | Rebuilds `docs/` from source using Blood's upstream `ui-preview` toolchain |
| `scripts/patch_host.py` | Small patches to the stock host: password/email input types and Canvas 2D default |
| `.github/workflows/deploy.yml` | Builds the site on GitHub Actions and deploys `docs/` to GitHub Pages |

`docs/` is generated and is not committed. The workflow uploads it as the Pages artifact.

## Run locally

The generated `docs/` folder is a static site:

```sh
python3 -m http.server 8080 --directory docs
# open http://localhost:8080
```

## Rebuild from source

Needs Blood `0.0.28`, Clang, `wasm-ld`, `git`, `rsync`, and `python3`.

```sh
# 1. Install Blood (macOS / Linux)
curl -fsSL https://blood-lang.org/install.sh | sh -s -- --version 0.0.28
export PATH="$HOME/.blood/bin:$PATH"

# 2. On Linux, install Clang and the Wasm linker if they are missing
sudo apt-get install -y clang lld

# 3. Build docs/
BLOOD_LTO=0 scripts/build.sh
```

`scripts/build.sh` clones the pinned upstream Blood commit into `.build/blood` (or uses `BLOOD_SRC` if set), joins `blood/src/*.blood` into `.build/view.blood`, compiles it to `docs/surface.wasm`, applies the host patches, and copies the shell files. If Blood does not find your tools automatically, set `BLOOD_CC` and `BLOOD_WASM_LD` to the full paths of `clang` and `wasm-ld`.

The build pins upstream Blood at commit `676f2ed4327de9d7175538e877e0c2da864c32f5` and uses `pkg/ui` at that revision.

## Notes and credits

- Blood is early pre-alpha software. This page pins Blood `0.0.28` and its `pkg/ui` web host from that era.
- The browser host files in `docs/` (`host.js`, `render.js`, `window.js`, `editor.js`, `abi.js`, `trap.js`, `ui.wgsl`) come from [`anomalyco/blood`](https://github.com/anomalyco/blood) and are MIT licensed, copyright Anomaly. Two small local patches are applied by `scripts/patch_host.py` and are marked `blood-login` in the generated files.
- `render.js` uses Canvas 2D unless the HTML shell sets `globalThis.__bloodUseWebGPU = true` before importing `host.js`.
- `host.js` maps the Blood text field labelled "Password" to an `<input type="password">` and the field labelled "Email address" to an email keyboard/autocomplete hint.
- Blood: https://github.com/anomalyco/blood · https://blood-lang.org
