#!/usr/bin/env python3
"""Prueba automatizada del watchdog de auto-reset Hardcore (hardcore_watchdog.py)."""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import enable_hardcore as eh  # noqa: E402

MOCK_SERVER = r"""
import pathlib, sys, time
sys.path.insert(0, sys.argv[1])
import enable_hardcore as eh

state_file = pathlib.Path("boot_count.txt")
count = int(state_file.read_text()) if state_file.exists() else 0
count += 1
state_file.write_text(str(count))

level_dat = pathlib.Path("worlds/HardcoreWorld/level.dat")
if not level_dat.exists():
    level_dat.parent.mkdir(parents=True, exist_ok=True)
    raw = eh.serialize_level_dat(10, "", [
        ("LevelName", eh.NbtValue(eh.TAG_STRING, "HardcoreWorld")),
        ("IsHardcore", eh.NbtValue(eh.TAG_BYTE, 0)),
        ("Difficulty", eh.NbtValue(eh.TAG_INT, 3)),
        ("GameType", eh.NbtValue(eh.TAG_INT, 0)),
        ("commandsEnabled", eh.NbtValue(eh.TAG_BYTE, 0)),
        ("cheatsEnabled", eh.NbtValue(eh.TAG_BYTE, 0)),
        ("hasBeenLoadedInCreative", eh.NbtValue(eh.TAG_BYTE, 0)),
        ("RunNumber", eh.NbtValue(eh.TAG_INT, count)),
    ])
    level_dat.write_bytes(raw)
    print("Server started.", flush=True)
    line = sys.stdin.readline()
    sys.exit(0)

print("Server started.", flush=True)
if count == 2:
    # Simular muerte de jugador en la primera partida real tras bootstrap
    print("[HC_RESET_TRIGGER] player=Steve", flush=True)
    line = sys.stdin.readline()
    sys.exit(0)

# En la segunda partida ya reseteada, salir limpio
time.sleep(0.2)
sys.exit(0)
"""


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        server_dir = tmp_path / "server"
        bp_scripts = server_dir / "behavior_packs" / "hardcore_objectives_bp" / "scripts"
        bp_scripts.mkdir(parents=True)
        backups_dir = tmp_path / "backups" / "fallen_runs"
        # Simular 3 partidas caídas históricas ya existentes desde la instalación
        for i in range(1, 4):
            (backups_dir / f"HardcoreWorld_2026122{i}_120000_Jugador{i}").mkdir(parents=True)
        mock_path = tmp_path / "mock_server.py"
        mock_path.write_text(MOCK_SERVER, encoding="utf-8")

        # 0. --sync-stats-only debe detectar los 3 reinicios históricos y escribir serverStats.js
        res_sync = subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "hardcore_watchdog.py"),
                "--sync-stats-only",
                "--server-dir",
                str(server_dir),
                "--world-name",
                "HardcoreWorld",
                "--backups-dir",
                str(backups_dir),
            ],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        assert res_sync.returncode == 0, f"--sync-stats-only falló: {res_sync.stderr}"
        stats_js = bp_scripts / "serverStats.js"
        assert "SERVER_RESETS = 3;" in stats_js.read_text(encoding="utf-8")

        res = subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "hardcore_watchdog.py"),
                "--server-dir",
                str(server_dir),
                "--world-name",
                "HardcoreWorld",
                "--world-config-dir",
                str(ROOT / "world_config"),
                "--backups-dir",
                str(backups_dir),
                "--reset-delay",
                "0",
                "--max-resets",
                "1",
                "--exe",
                sys.executable,
                "--exe-arg",
                str(mock_path),
                "--exe-arg",
                str(ROOT / "scripts"),
            ],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        assert res.returncode == 0, f"Watchdog falló:\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}"

        # 1. El mundo caído debe estar archivado en backups/
        archived = list(backups_dir.glob("HardcoreWorld_*_Steve"))
        assert len(archived) == 1, f"Se esperaba 1 mundo archivado, se hallaron: {archived}"
        assert (archived[0] / "level.dat").is_file(), "El respaldo debe contener level.dat"

        # 2. En el stdout debe aparecer la detección de muerte y el conteo actualizado (3 -> 4)
        assert "MUERTE HARDCORE detectada (Steve)" in res.stdout
        assert "Respaldando mundo caído" in res.stdout
        assert "Contador histórico actualizado: 4" in res.stdout
        assert "Límite de resets alcanzado (1)" in res.stdout
        assert "SERVER_RESETS = 4;" in stats_js.read_text(encoding="utf-8")
        stats_json = tmp_path / "backups" / "hardcore_stats.json"
        assert stats_json.is_file() and '"resets": 4' in stats_json.read_text(encoding="utf-8")

        # 3. Al re-arrancar con el mismo mock, el watchdog debe generar mundo nuevo con IsHardcore=1
        res2 = subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "hardcore_watchdog.py"),
                "--server-dir",
                str(server_dir),
                "--world-name",
                "HardcoreWorld",
                "--world-config-dir",
                str(ROOT / "world_config"),
                "--backups-dir",
                str(backups_dir),
                "--reset-delay",
                "0",
                "--exe",
                sys.executable,
                "--exe-arg",
                str(mock_path),
                "--exe-arg",
                str(ROOT / "scripts"),
            ],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        assert res2.returncode == 0, f"Segundo arranque falló:\n{res2.stdout}\n{res2.stderr}"
        new_level = server_dir / "worlds" / "HardcoreWorld" / "level.dat"
        assert new_level.is_file(), "El nuevo mundo virgen debe existir"
        assert (server_dir / "worlds" / "HardcoreWorld" / "world_behavior_packs.json").is_file()
        assert (server_dir / "worlds" / "HardcoreWorld" / "world_resource_packs.json").is_file()
        _, _, entries = eh.parse_level_dat(new_level.read_bytes())
        ok, issues = eh.evaluate_status(entries)
        assert ok, f"Nuevo mundo no es Hardcore/Logros: {issues}"

    print("[OK] test_watchdog.py: TODOS LOS TESTS PASARON (bootstrap, muerte -> backup -> wipe -> IsHardcore=1)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
