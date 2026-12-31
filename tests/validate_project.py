#!/usr/bin/env python3
"""Validación integral de integridad del proyecto ServerHardcore."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise AssertionError(f"JSON inválido en {path}: {exc}") from exc


def parse_properties(path: Path) -> dict[str, str]:
    props: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if "=" in stripped:
            k, v = stripped.split("=", 1)
            props[k.strip()] = v.strip()
    return props


EXCLUDED_DIRS = {"test_server_windows", "server", "backups", ".git"}


def is_project_file(path: Path) -> bool:
    rel = path.relative_to(ROOT)
    return not any(part in EXCLUDED_DIRS for part in rel.parts)


def main() -> int:
    # 1. Validar todos los JSON del proyecto (excluyendo servidores descargados)
    json_files = sorted(p for p in ROOT.rglob("*.json") if is_project_file(p))
    assert len(json_files) >= 8, f"Pocos archivos JSON encontrados: {len(json_files)}"
    for jf in json_files:
        load_json(jf)
    print(f"[OK] {len(json_files)} archivos JSON válidos")

    # 2. Verificar UUIDs y versiones cruzadas
    bp_manifest = load_json(ROOT / "packs" / "hardcore_objectives_bp" / "manifest.json")
    rp_manifest = load_json(ROOT / "packs" / "hardcore_objectives_rp" / "manifest.json")
    world_bp = load_json(ROOT / "world_config" / "world_behavior_packs.json")
    world_rp = load_json(ROOT / "world_config" / "world_resource_packs.json")

    bp_uuid = bp_manifest["header"]["uuid"]
    rp_uuid = rp_manifest["header"]["uuid"]
    assert bp_uuid != rp_uuid, "BP y RP deben tener UUIDs distintos"
    assert world_bp[0]["pack_id"] == bp_uuid, "world_behavior_packs.json no coincide con BP UUID"
    assert world_bp[0]["version"] == bp_manifest["header"]["version"]
    assert world_rp[0]["pack_id"] == rp_uuid, "world_resource_packs.json no coincide con RP UUID"
    assert world_rp[0]["version"] == rp_manifest["header"]["version"]

    # Dependencia BP -> RP
    dep_uuids = [d.get("uuid") for d in bp_manifest.get("dependencies", []) if "uuid" in d]
    assert rp_uuid in dep_uuids, "BP manifest debe depender del RP UUID"
    print("[OK] Coincidencia cruzada de UUIDs y versiones BP/RP/world_config")

    # 3. Cero -beta o APIs experimentales en manifests
    for mpath, manifest in [("BP", bp_manifest), ("RP", rp_manifest)]:
        raw = json.dumps(manifest)
        assert "-beta" not in raw.lower(), f"{mpath} contiene dependencia -beta (desactiva logros)"
        assert manifest["metadata"].get("product_type") == "addon", (
            f"{mpath} debe declarar metadata.product_type = addon"
        )
        assert manifest["header"]["min_engine_version"] >= [1, 21, 90]
    print("[OK] Manifests sin -beta y compatibles con Logros")

    # 4. server.properties achievement-safe & Hardcore-ready
    props = parse_properties(ROOT / "server.properties")
    assert props.get("allow-cheats") == "false", "allow-cheats debe ser false"
    assert props.get("difficulty") == "hard", "difficulty debe ser hard"
    assert props.get("gamemode") == "survival", "gamemode debe ser survival"
    assert props.get("texturepack-required") == "true", "texturepack-required debe ser true"
    assert props.get("level-name") == "HardcoreWorld"
    print("[OK] server.properties validado (Survival, Hard, cheats=false, texturepack=true)")

    # 5. Saltos de línea Unix LF estrictos en .sh, .py, .service
    lf_targets = [
        p
        for p in (
            list(ROOT.rglob("*.sh"))
            + list(ROOT.rglob("*.py"))
            + list(ROOT.rglob("*.service"))
        )
        if is_project_file(p)
    ]
    bad_crlf = []
    for p in lf_targets:
        data = p.read_bytes()
        if b"\r" in data:
            bad_crlf.append(str(p.relative_to(ROOT)))
    assert not bad_crlf, f"Archivos con CRLF detectados: {bad_crlf}"
    print(f"[OK] {len(lf_targets)} scripts (.sh/.py/.service) con saltos de línea Unix LF estrictos")

    # 6. Todos los iconos referenciados en objectives.js y main.js existen en RP
    js_sources = (
        (ROOT / "packs" / "hardcore_objectives_bp" / "scripts" / "objectives.js").read_text(
            encoding="utf-8"
        )
        + "\n"
        + (ROOT / "packs" / "hardcore_objectives_bp" / "scripts" / "main.js").read_text(
            encoding="utf-8"
        )
    )
    icon_refs = sorted(set(re.findall(r"textures/ui/[a-zA-Z0-9_]+", js_sources)))
    assert len(icon_refs) >= 7, f"Pocos iconos encontrados en JS: {icon_refs}"
    for ref in icon_refs:
        png = ROOT / "packs" / "hardcore_objectives_rp" / f"{ref}.png"
        assert png.is_file(), f"Falta textura referenciada: {png}"
    assert (ROOT / "packs" / "hardcore_objectives_bp" / "pack_icon.png").is_file()
    assert (ROOT / "packs" / "hardcore_objectives_rp" / "pack_icon.png").is_file()
    assert (ROOT / "packs" / "hardcore_objectives_rp" / "textures" / "ui" / "hc_hud_bg.png").is_file()
    print(f"[OK] Todas las texturas e iconos existen ({len(icon_refs)} referencias + pack_icons + bg)")

    # 7. Verificar glyph_E0.png (256x256 RGBA) y update_packs.sh no destructivo
    glyph_path = ROOT / "packs" / "hardcore_objectives_rp" / "font" / "glyph_E0.png"
    assert glyph_path.is_file(), "Falta packs/hardcore_objectives_rp/font/glyph_E0.png"
    from PIL import Image
    with Image.open(glyph_path) as gim:
        assert gim.size == (256, 256), f"glyph_E0.png debe ser 256x256, es {gim.size}"
        assert gim.mode == "RGBA", f"glyph_E0.png debe ser RGBA, es {gim.mode}"
    update_packs = (ROOT / "update_packs.sh").read_text(encoding="utf-8")
    assert "rm -rf \"${WORLD_DIR}\"" not in update_packs and "rm -rf \"${SERVER_DIR}/worlds" not in update_packs
    print("[OK] glyph_E0.png (256x256 RGBA) y update_packs.sh seguro verificados")

    # 8. Verificar que objectives.js no importa @minecraft/server
    obj_src = (ROOT / "packs" / "hardcore_objectives_bp" / "scripts" / "objectives.js").read_text(
        encoding="utf-8"
    )
    assert not re.search(r"^\s*import\s+.*@minecraft/server", obj_src, re.MULTILINE), (
        "objectives.js debe permanecer puro"
    )
    print("[OK] Validación integral completada sin errores.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
