#!/usr/bin/env python3
"""Pruebas unitarias del parser/parcheador NBT Bedrock level.dat (enable_hardcore.py)."""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import enable_hardcore as eh  # noqa: E402


def build_mock_level_dat(
    is_hardcore: int = 0,
    difficulty: int = 2,
    gametype: int = 0,
    commands_enabled: int = 0,
    cheats_enabled: int = 0,
    loaded_in_creative: int = 0,
    include_wrong_lowercase: bool = False,
) -> bytes:
    """Construye un level.dat binario Bedrock con los 13 tipos NBT."""
    sub_compound = [
        ("bonus", eh.NbtValue(eh.TAG_SHORT, 1234)),
        ("ratio", eh.NbtValue(eh.TAG_FLOAT, eh.struct.pack("<f", 1.5))),
        ("exact", eh.NbtValue(eh.TAG_DOUBLE, eh.struct.pack("<d", 3.1415926535))),
    ]
    root_entries = [
        ("LevelName", eh.NbtValue(eh.TAG_STRING, "HardcoreWorld")),
        ("RandomSeed", eh.NbtValue(eh.TAG_LONG, -987654321012345)),
        ("IsHardcore", eh.NbtValue(eh.TAG_BYTE, is_hardcore)),
        ("Difficulty", eh.NbtValue(eh.TAG_INT, difficulty)),
        ("GameType", eh.NbtValue(eh.TAG_INT, gametype)),
        ("commandsEnabled", eh.NbtValue(eh.TAG_BYTE, commands_enabled)),
        ("cheatsEnabled", eh.NbtValue(eh.TAG_BYTE, cheats_enabled)),
        ("hasBeenLoadedInCreative", eh.NbtValue(eh.TAG_BYTE, loaded_in_creative)),
        ("byteArr", eh.NbtValue(eh.TAG_BYTE_ARRAY, eh.NbtByteArray(b"\x00\x01\x02\x7f\xff"))),
        ("intArr", eh.NbtValue(eh.TAG_INT_ARRAY, eh.NbtIntArray([10, -20, 30]))),
        ("longArr", eh.NbtValue(eh.TAG_LONG_ARRAY, eh.NbtLongArray([10000000000, -42]))),
        (
            "experiments",
            eh.NbtValue(
                eh.TAG_LIST,
                eh.NbtList(eh.TAG_STRING, ["future_26_70_flag", "vanilla_parity"]),
            ),
        ),
        ("nested", eh.NbtValue(eh.TAG_COMPOUND, sub_compound)),
        ("FutureUnknownTag2670", eh.NbtValue(eh.TAG_INT, 2670)),
    ]
    if include_wrong_lowercase:
        root_entries.append(("hardcore", eh.NbtValue(eh.TAG_BYTE, 1)))
    return eh.serialize_level_dat(10, "", root_entries)


def run_cli(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "enable_hardcore.py"), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)

        # Caso 1: Mundo normal sin IsHardcore (y con clave errónea 'hardcore') -> --verify debe fallar
        level_dat = tmp_path / "level.dat"
        level_dat.write_bytes(
            build_mock_level_dat(
                is_hardcore=0,
                difficulty=2,
                cheats_enabled=1,
                include_wrong_lowercase=True,
            )
        )
        res_before = run_cli(["--verify", str(level_dat)])
        assert res_before.returncode == 1, f"Se esperaba exit 1 antes del parche: {res_before}"

        # Caso 2: Aplicar parche Hardcore
        res_patch = run_cli([str(level_dat)])
        assert res_patch.returncode == 0, f"Error al parchear: {res_patch.stderr}"
        bak = tmp_path / "level.dat.bak"
        assert bak.is_file(), "No se creó level.dat.bak"

        # Verificar campos y preservación exacta de tags desconocidos
        patched_raw = level_dat.read_bytes()
        storage_v, root_name, entries = eh.parse_level_dat(patched_raw)
        assert storage_v == 10
        assert root_name == ""
        assert eh.get_entry(entries, "IsHardcore").value == 1
        assert eh.get_entry(entries, "hardcore") is None, "La clave incorrecta 'hardcore' debe eliminarse"
        assert eh.get_entry(entries, "Difficulty").value == 3
        assert eh.get_entry(entries, "GameType").value == 0
        assert eh.get_entry(entries, "commandsEnabled").value == 0
        assert eh.get_entry(entries, "cheatsEnabled").value == 0
        assert eh.get_entry(entries, "hasBeenLoadedInCreative").value == 0
        assert eh.get_entry(entries, "LevelName").value == "HardcoreWorld"
        assert eh.get_entry(entries, "RandomSeed").value == -987654321012345
        assert eh.get_entry(entries, "FutureUnknownTag2670").value == 2670
        assert eh.get_entry(entries, "byteArr").value.data == b"\x00\x01\x02\x7f\xff"
        assert eh.get_entry(entries, "intArr").value.items == [10, -20, 30]
        assert eh.get_entry(entries, "longArr").value.items == [10000000000, -42]
        assert eh.get_entry(entries, "experiments").value.items == [
            "future_26_70_flag",
            "vanilla_parity",
        ]
        nested = eh.get_entry(entries, "nested").value
        assert eh.get_entry(nested, "bonus").value == 1234
        assert eh.struct.unpack("<f", eh.get_entry(nested, "ratio").value)[0] == 1.5
        assert eh.struct.unpack("<d", eh.get_entry(nested, "exact").value)[0] == 3.1415926535

        # Longitud de cabecera exacta
        _, declared_len = eh.struct.unpack("<II", patched_raw[:8])
        assert declared_len == len(patched_raw) - 8

        # Caso 3: --verify en mundo parcheado -> exit 0
        res_after = run_cli(["--verify", str(level_dat)])
        assert res_after.returncode == 0, f"Se esperaba exit 0 tras el parche: {res_after.stderr}"

        # Caso 4: Mundo que ya perdió logros (hasBeenLoadedInCreative=1) -> --verify debe fallar
        creative_dat = tmp_path / "creative_level.dat"
        creative_dat.write_bytes(
            build_mock_level_dat(is_hardcore=1, difficulty=3, loaded_in_creative=1)
        )
        res_creative = run_cli(["--verify", str(creative_dat)])
        assert res_creative.returncode == 1, "Se esperaba exit 1 con hasBeenLoadedInCreative=1"
        assert "hasBeenLoadedInCreative" in res_creative.stderr

    print("[OK] test_enable_hardcore.py: TODOS LOS TESTS PASARON (4/4 escenarios)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
