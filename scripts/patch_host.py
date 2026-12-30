#!/usr/bin/env python3
"""Small, documented patches to the stock ui.web browser host.

host.js: Blood text fields become plain <input> elements in the browser mirror.
This patch lets the field labelled "Password" use type=password and lets the
field labelled "Email address" ask mobile keyboards for an email address.

render.js: WebGPU can be lost or missing on some browsers and virtual machines.
This small login page uses the host's built-in Canvas 2D renderer unless the
HTML shell explicitly sets globalThis.__bloodUseWebGPU = true.
"""
from pathlib import Path
import sys

host_path = Path(sys.argv[1])
render_path = host_path.with_name("render.js")

# --- host.js: password and email input semantics ---------------------------
src = host_path.read_text(encoding="utf-8")
anchor = "        b ??= create(c.id, input)\n"
marker = "        // blood-login: native password and email input semantics.\n"
patch = """        // blood-login: native password and email input semantics.
        if (input) {
          const wantsPassword = c.name === 'Password'
          const nextType = wantsPassword ? 'password' : 'text'
          if (b.type !== nextType) b.type = nextType
          const nextAutocomplete = c.name === 'Email address' ? 'email' : wantsPassword ? 'current-password' : 'off'
          if (b.autocomplete !== nextAutocomplete) b.autocomplete = nextAutocomplete
          if (c.name === 'Email address') b.inputMode = 'email'
        }
"""
if marker in src:
    print(f"host already patched: {host_path}")
elif anchor not in src:
    raise SystemExit(f"host patch anchor not found in {host_path}")
else:
    host_path.write_text(src.replace(anchor, anchor + patch, 1), encoding="utf-8")
    print(f"patched host: {host_path}")

# --- render.js: Canvas 2D renderer by default -------------------------------
src = render_path.read_text(encoding="utf-8")
anchor = "  if (typeof navigator !== 'undefined' && navigator.gpu) {\n"
marker = "  // blood-login: Canvas 2D is the dependable path for this small page.\n"
patched = "  // blood-login: Canvas 2D is the dependable path for this small page.\n  if (globalThis.__bloodUseWebGPU === true && typeof navigator !== 'undefined' && navigator.gpu) {\n"
if marker in src:
    print(f"renderer already patched: {render_path}")
elif anchor not in src:
    raise SystemExit(f"renderer patch anchor not found in {render_path}")
else:
    render_path.write_text(src.replace(anchor, patched, 1), encoding="utf-8")
    print(f"patched renderer: {render_path}")
