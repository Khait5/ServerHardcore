#!/usr/bin/env python3
"""Watchdog multiplataforma (Ubuntu Linux / Windows) para Minecraft Bedrock Hardcore.

Funciones:
- Asegura que el mundo exista y tenga IsHardcore=1 + Difficulty=3 + Logros ACTIVOS.
- Reenvía stdout en tiempo real (y stdin si hay consola interactiva).
- Al detectar `[HC_RESET_TRIGGER] player=<nombre>` (emitido por el Behavior Pack
  cuando muere un jugador), espera `--reset-delay` segundos, detiene el servidor,
  respalda el mundo caído en `backups/fallen_runs/`, genera un mundo completamente
  nuevo con los packs vinculados, activa `IsHardcore=1` + Logros ACTIVOS y lo
  relanza automáticamente.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent
ENABLE_HARDCORE = SCRIPT_DIR / "enable_hardcore.py"

TRIGGER_RE = re.compile(r"\[HC_RESET_TRIGGER\]\s*player=([^\r\n]+)")


def sanitize_name(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", name.strip()).strip("_")
    return cleaned[:24] or "jugador"


def resolve_server_command(server_dir: Path, custom_exe: str | None) -> list[str]:
    if custom_exe:
        return [str(custom_exe)]
    if os.name == "nt":
        return [str(server_dir / "bedrock_server.exe")]
    return [str(server_dir / "bedrock_server")]


def build_env() -> dict[str, str]:
    env = os.environ.copy()
    if os.name != "nt":
        current_ld = env.get("LD_LIBRARY_PATH", "")
        env["LD_LIBRARY_PATH"] = f".:{current_ld}" if current_ld else "."
    return env


def copy_world_pack_configs(world_dir: Path, world_config_dir: Path) -> None:
    world_dir.mkdir(parents=True, exist_ok=True)
    for fname in ("world_behavior_packs.json", "world_resource_packs.json"):
        src = world_config_dir / fname
        if src.is_file():
            shutil.copy2(src, world_dir / fname)


def run_enable_hardcore(level_dat: Path, verify_only: bool = False) -> int:
    cmd = [sys.executable, str(ENABLE_HARDCORE)]
    if verify_only:
        cmd.append("--verify")
    cmd.append(str(level_dat))
    res = subprocess.run(cmd, capture_output=False, check=False)
    return res.returncode


def stop_process_gracefully(proc: subprocess.Popen[str], timeout: int = 25) -> None:
    if proc.poll() is not None:
        return
    try:
        if proc.stdin:
            proc.stdin.write("stop\n")
            proc.stdin.flush()
    except Exception:
        pass
    try:
        proc.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=5)


def bootstrap_world_and_patch(
    cmd: list[str],
    server_dir: Path,
    world_dir: Path,
    world_config_dir: Path,
    boot_timeout: int = 90,
) -> None:
    level_dat = world_dir / "level.dat"
    copy_world_pack_configs(world_dir, world_config_dir)

    if not level_dat.is_file():
        print("[WATCHDOG] Generando mundo nuevo virgen...", flush=True)
        proc = subprocess.Popen(
            cmd,
            cwd=str(server_dir),
            env=build_env(),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
            bufsize=1,
        )
        started = threading.Event()

        def reader() -> None:
            assert proc.stdout is not None
            for line in proc.stdout:
                print(line, end="", flush=True)
                if "Server started." in line:
                    started.set()

        t = threading.Thread(target=reader, daemon=True)
        t.start()

        if not started.wait(timeout=boot_timeout):
            print("[WATCHDOG] Timeout esperando 'Server started.' en bootstrap.", flush=True)
        else:
            time.sleep(1.5)
        stop_process_gracefully(proc)
        t.join(timeout=5)

    if not level_dat.is_file():
        raise RuntimeError(f"No se generó {level_dat} durante el bootstrap.")

    if run_enable_hardcore(level_dat, verify_only=True) != 0:
        print(f"[WATCHDOG] Activando IsHardcore=1 y Logros en {level_dat}...", flush=True)
        rc = run_enable_hardcore(level_dat, verify_only=False)
        if rc != 0:
            print("[WATCHDOG] ADVERTENCIA: enable_hardcore.py reportó alertas.", flush=True)


def archive_and_wipe_world(
    world_dir: Path, backups_dir: Path, world_name: str, dead_player: str
) -> Path | None:
    if not world_dir.exists():
        return None
    backups_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    dest = backups_dir / f"{world_name}_{stamp}_{sanitize_name(dead_player)}"
    print(f"[WATCHDOG] Respaldando mundo caído en: {dest}", flush=True)
    shutil.move(str(world_dir), str(dest))
    return dest


def count_fallen_backups(backups_dir: Path) -> int:
    if not backups_dir.is_dir():
        return 0
    return sum(1 for entry in backups_dir.iterdir() if entry.is_dir())


def sync_resets_counter(
    server_dir: Path, backups_dir: Path, increment: bool = False
) -> int:
    """Sincroniza el contador histórico de muertes/reinicios en JSON y serverStats.js.

    Cuenta carpetas existentes en `backups/fallen_runs/` y conserva el máximo con
    `backups/hardcore_stats.json` para recuperar muertes ocurridas desde la instalación
    y no perder jamás el total aunque se limpien respaldos antiguos.
    """
    stats_file = backups_dir.parent / "hardcore_stats.json"
    saved_resets = 0
    if stats_file.is_file():
        try:
            data = json.loads(stats_file.read_text(encoding="utf-8"))
            saved_resets = max(0, int(data.get("resets", 0)))
        except Exception:
            saved_resets = 0

    archived_count = count_fallen_backups(backups_dir)
    if increment:
        total = max(saved_resets + 1, archived_count)
    else:
        total = max(saved_resets, archived_count)

    stats_file.parent.mkdir(parents=True, exist_ok=True)
    stats_file.write_text(
        json.dumps({"resets": total}, indent=2) + "\n", encoding="utf-8"
    )

    stats_js = (
        server_dir
        / "behavior_packs"
        / "hardcore_objectives_bp"
        / "scripts"
        / "serverStats.js"
    )
    if stats_js.parent.is_dir():
        stats_js.write_text(
            "// Generado automáticamente por scripts/hardcore_watchdog.py\n"
            f"export const SERVER_RESETS = {total};\n",
            encoding="utf-8",
        )
    return total


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Ejecuta Bedrock Hardcore con auto-reset del mundo al morir un jugador."
    )
    parser.add_argument("--server-dir", type=Path, default=ROOT_DIR / "server")
    parser.add_argument("--world-name", default="HardcoreWorld")
    parser.add_argument("--world-config-dir", type=Path, default=ROOT_DIR / "world_config")
    parser.add_argument("--backups-dir", type=Path, default=ROOT_DIR / "backups" / "fallen_runs")
    parser.add_argument("--reset-delay", type=int, default=5)
    parser.add_argument("--no-reset", action="store_true", help="Desactiva el auto-reset al morir.")
    parser.add_argument(
        "--max-resets",
        type=int,
        default=0,
        help="Límite de resets antes de salir (0 = ilimitado, útil para pruebas).",
    )
    parser.add_argument(
        "--sync-stats-only",
        action="store_true",
        help="Sincroniza backups/hardcore_stats.json y serverStats.js sin arrancar el servidor.",
    )
    parser.add_argument(
        "--exe",
        default=None,
        help="Comando ejecutable personalizado del servidor (por defecto autodetecta bedrock_server).",
    )
    parser.add_argument(
        "--exe-arg",
        action="append",
        default=[],
        help="Argumento adicional para el ejecutable (útil para pruebas con servidor mock).",
    )
    args = parser.parse_args()

    server_dir = args.server_dir.resolve()
    world_config_dir = args.world_config_dir.resolve()
    backups_dir = args.backups_dir.resolve()
    world_dir = server_dir / "worlds" / args.world_name

    if args.sync_stats_only:
        total = sync_resets_counter(server_dir, backups_dir, increment=False)
        print(f"[WATCHDOG] Contador histórico de muertes/reinicios sincronizado: {total}", flush=True)
        return 0

    cmd = resolve_server_command(server_dir, args.exe) + list(args.exe_arg)

    if not args.exe and not Path(cmd[0]).is_file():
        print(f"[WATCHDOG ERROR] No existe el binario del servidor: {cmd[0]}", file=sys.stderr)
        return 1

    resets_done = 0
    while True:
        total_resets = sync_resets_counter(server_dir, backups_dir, increment=False)
        bootstrap_world_and_patch(cmd, server_dir, world_dir, world_config_dir)

        print(
            f"[WATCHDOG] Iniciando servidor Hardcore "
            f"(auto-reset={'OFF' if args.no_reset else 'ON'}, delay={args.reset_delay}s, "
            f"muertes_historicas={total_resets})...",
            flush=True,
        )
        proc = subprocess.Popen(
            cmd,
            cwd=str(server_dir),
            env=build_env(),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
            bufsize=1,
        )

        reset_event = threading.Event()
        dead_player_holder = ["desconocido"]

        def stdout_loop() -> None:
            assert proc.stdout is not None
            for line in proc.stdout:
                print(line, end="", flush=True)
                if not args.no_reset and not reset_event.is_set():
                    match = TRIGGER_RE.search(line)
                    if match:
                        dead_player_holder[0] = match.group(1).strip()
                        reset_event.set()

        t_out = threading.Thread(target=stdout_loop, daemon=True)
        t_out.start()

        # Reenviar stdin solo si es interactivo (no bloquea bajo systemd/daemons)
        def stdin_loop() -> None:
            if not sys.stdin or not sys.stdin.isatty():
                return
            while proc.poll() is None:
                try:
                    line = sys.stdin.readline()
                    if not line:
                        break
                    if proc.stdin:
                        proc.stdin.write(line)
                        proc.stdin.flush()
                except Exception:
                    break

        t_in = threading.Thread(target=stdin_loop, daemon=True)
        t_in.start()

        try:
            while proc.poll() is None:
                if reset_event.wait(timeout=0.5):
                    dead_player = dead_player_holder[0]
                    print(
                        f"\n[WATCHDOG] ¡MUERTE HARDCORE detectada ({dead_player})! "
                        f"Reiniciando mundo en {args.reset_delay}s...",
                        flush=True,
                    )
                    time.sleep(max(0, args.reset_delay))
                    stop_process_gracefully(proc)
                    break
        except KeyboardInterrupt:
            print("\n[WATCHDOG] Deteniendo servidor por señal del usuario...", flush=True)
            stop_process_gracefully(proc)
            t_out.join(timeout=3)
            return 0

        t_out.join(timeout=5)

        if reset_event.is_set() and not args.no_reset:
            archive_and_wipe_world(world_dir, backups_dir, args.world_name, dead_player_holder[0])
            new_total = sync_resets_counter(server_dir, backups_dir, increment=True)
            print(f"[WATCHDOG] Contador histórico actualizado: {new_total} muerte(s)/reinicio(s).", flush=True)
            resets_done += 1
            if args.max_resets > 0 and resets_done >= args.max_resets:
                print(f"[WATCHDOG] Límite de resets alcanzado ({resets_done}). Saliendo.", flush=True)
                return 0
            print("[WATCHDOG] Iniciando nueva partida Hardcore virgen...", flush=True)
            continue

        rc = proc.returncode or 0
        print(f"[WATCHDOG] Servidor detenido normalmente (exit {rc}).", flush=True)
        return rc


if __name__ == "__main__":
    raise SystemExit(main())
