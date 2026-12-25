#!/usr/bin/env python3
"""Activa y verifica modo Hardcore nativo y compatibilidad con Logros en level.dat (Bedrock).

Implementa un parser/serializador completo de NBT Little-Endian sin comprimir
para Minecraft Bedrock (cabecera de 8 bytes: storage_version <I, payload_length <I).
Cero dependencias externas. Soporta los 13 tipos de tag NBT (0..12) preservando
intactos todos los tags desconocidos/futuros de Bedrock 1.21.90 - 26.70+.
"""

from __future__ import annotations

import argparse
import shutil
import struct
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, List, Tuple

TAG_END = 0
TAG_BYTE = 1
TAG_SHORT = 2
TAG_INT = 3
TAG_LONG = 4
TAG_FLOAT = 5
TAG_DOUBLE = 6
TAG_BYTE_ARRAY = 7
TAG_STRING = 8
TAG_LIST = 9
TAG_COMPOUND = 10
TAG_INT_ARRAY = 11
TAG_LONG_ARRAY = 12


@dataclass
class NbtList:
    elem_type: int
    items: List[Any]


@dataclass
class NbtByteArray:
    data: bytes


@dataclass
class NbtIntArray:
    items: List[int]


@dataclass
class NbtLongArray:
    items: List[int]


@dataclass
class NbtValue:
    tag_type: int
    value: Any


class BufferReader:
    def __init__(self, data: bytes) -> None:
        self.data = data
        self.pos = 0

    def read(self, n: int) -> bytes:
        end = self.pos + n
        if end > len(self.data):
            raise ValueError(
                f"NBT truncado en offset {self.pos}: se pidieron {n} bytes, "
                f"quedan {len(self.data) - self.pos}"
            )
        chunk = self.data[self.pos:end]
        self.pos = end
        return chunk

    def read_fmt(self, fmt: str) -> Tuple[Any, ...]:
        size = struct.calcsize(fmt)
        return struct.unpack(fmt, self.read(size))

    def read_string(self) -> str:
        (length,) = self.read_fmt("<H")
        raw = self.read(length)
        return raw.decode("utf-8", errors="surrogateescape")

    def read_payload(self, tag_type: int) -> Any:
        if tag_type == TAG_BYTE:
            return self.read_fmt("<b")[0]
        if tag_type == TAG_SHORT:
            return self.read_fmt("<h")[0]
        if tag_type == TAG_INT:
            return self.read_fmt("<i")[0]
        if tag_type == TAG_LONG:
            return self.read_fmt("<q")[0]
        if tag_type == TAG_FLOAT:
            # Preservar bits exactos usando raw bytes via unpack/pack o float
            return self.read(4)
        if tag_type == TAG_DOUBLE:
            return self.read(8)
        if tag_type == TAG_BYTE_ARRAY:
            (length,) = self.read_fmt("<i")
            if length < 0:
                raise ValueError(f"Longitud negativa en TAG_Byte_Array: {length}")
            return NbtByteArray(self.read(length))
        if tag_type == TAG_STRING:
            return self.read_string()
        if tag_type == TAG_LIST:
            (elem_type,) = self.read_fmt("<B")
            (length,) = self.read_fmt("<i")
            if length < 0:
                raise ValueError(f"Longitud negativa en TAG_List: {length}")
            items = [self.read_payload(elem_type) for _ in range(length)]
            return NbtList(elem_type, items)
        if tag_type == TAG_COMPOUND:
            entries: List[Tuple[str, NbtValue]] = []
            while True:
                (child_type,) = self.read_fmt("<B")
                if child_type == TAG_END:
                    break
                name = self.read_string()
                payload = self.read_payload(child_type)
                entries.append((name, NbtValue(child_type, payload)))
            return entries
        if tag_type == TAG_INT_ARRAY:
            (length,) = self.read_fmt("<i")
            if length < 0:
                raise ValueError(f"Longitud negativa en TAG_Int_Array: {length}")
            items = list(self.read_fmt(f"<{length}i")) if length else []
            return NbtIntArray(items)
        if tag_type == TAG_LONG_ARRAY:
            (length,) = self.read_fmt("<i")
            if length < 0:
                raise ValueError(f"Longitud negativa en TAG_Long_Array: {length}")
            items = list(self.read_fmt(f"<{length}q")) if length else []
            return NbtLongArray(items)
        raise ValueError(f"Tipo de tag NBT desconocido: {tag_type} en offset {self.pos}")


def write_string(out: bytearray, text: str) -> None:
    encoded = text.encode("utf-8", errors="surrogateescape")
    out.extend(struct.pack("<H", len(encoded)))
    out.extend(encoded)


def write_payload(out: bytearray, tag_type: int, value: Any) -> None:
    if tag_type == TAG_BYTE:
        out.extend(struct.pack("<b", int(value)))
    elif tag_type == TAG_SHORT:
        out.extend(struct.pack("<h", int(value)))
    elif tag_type == TAG_INT:
        out.extend(struct.pack("<i", int(value)))
    elif tag_type == TAG_LONG:
        out.extend(struct.pack("<q", int(value)))
    elif tag_type == TAG_FLOAT:
        if isinstance(value, (bytes, bytearray)) and len(value) == 4:
            out.extend(value)
        else:
            out.extend(struct.pack("<f", float(value)))
    elif tag_type == TAG_DOUBLE:
        if isinstance(value, (bytes, bytearray)) and len(value) == 8:
            out.extend(value)
        else:
            out.extend(struct.pack("<d", float(value)))
    elif tag_type == TAG_BYTE_ARRAY:
        out.extend(struct.pack("<i", len(value.data)))
        out.extend(value.data)
    elif tag_type == TAG_STRING:
        write_string(out, value)
    elif tag_type == TAG_LIST:
        out.extend(struct.pack("<Bi", value.elem_type, len(value.items)))
        for item in value.items:
            write_payload(out, value.elem_type, item)
    elif tag_type == TAG_COMPOUND:
        for name, nbt_val in value:
            out.extend(struct.pack("<B", nbt_val.tag_type))
            write_string(out, name)
            write_payload(out, nbt_val.tag_type, nbt_val.value)
        out.extend(struct.pack("<B", TAG_END))
    elif tag_type == TAG_INT_ARRAY:
        out.extend(struct.pack("<i", len(value.items)))
        if value.items:
            out.extend(struct.pack(f"<{len(value.items)}i", *value.items))
    elif tag_type == TAG_LONG_ARRAY:
        out.extend(struct.pack("<i", len(value.items)))
        if value.items:
            out.extend(struct.pack(f"<{len(value.items)}q", *value.items))
    else:
        raise ValueError(f"Tipo de tag NBT no soportado al escribir: {tag_type}")


def parse_level_dat(raw: bytes) -> Tuple[int, str, List[Tuple[str, NbtValue]]]:
    if len(raw) < 8:
        raise ValueError("Archivo level.dat demasiado pequeño (< 8 bytes de cabecera).")
    storage_version, declared_len = struct.unpack("<II", raw[:8])
    payload = raw[8:]
    if len(payload) != declared_len:
        raise ValueError(
            f"Longitud en cabecera ({declared_len}) no coincide con payload real ({len(payload)})."
        )
    reader = BufferReader(payload)
    (root_type,) = reader.read_fmt("<B")
    if root_type != TAG_COMPOUND:
        raise ValueError(f"El nodo raíz debe ser TAG_Compound (10), se encontró {root_type}.")
    root_name = reader.read_string()
    root_entries = reader.read_payload(TAG_COMPOUND)
    if reader.pos != len(payload):
        raise ValueError(
            f"Quedan {len(payload) - reader.pos} bytes sin leer tras el compound raíz."
        )
    return storage_version, root_name, root_entries


def serialize_level_dat(
    storage_version: int, root_name: str, root_entries: List[Tuple[str, NbtValue]]
) -> bytes:
    payload = bytearray()
    payload.extend(struct.pack("<B", TAG_COMPOUND))
    write_string(payload, root_name)
    write_payload(payload, TAG_COMPOUND, root_entries)
    header = struct.pack("<II", storage_version, len(payload))
    return header + bytes(payload)


def get_entry(entries: List[Tuple[str, NbtValue]], key: str) -> NbtValue | None:
    for name, val in entries:
        if name == key:
            return val
    return None


def set_entry(
    entries: List[Tuple[str, NbtValue]], key: str, tag_type: int, value: Any
) -> None:
    for idx, (name, _) in enumerate(entries):
        if name == key:
            entries[idx] = (key, NbtValue(tag_type, value))
            return
    entries.append((key, NbtValue(tag_type, value)))


def remove_entry(entries: List[Tuple[str, NbtValue]], key: str) -> bool:
    for idx, (name, _) in enumerate(entries):
        if name == key:
            entries.pop(idx)
            return True
    return False


def evaluate_status(entries: List[Tuple[str, NbtValue]]) -> Tuple[bool, List[str]]:
    hardcore = get_entry(entries, "IsHardcore")
    difficulty = get_entry(entries, "Difficulty")
    gametype = get_entry(entries, "GameType")
    commands = get_entry(entries, "commandsEnabled")
    cheats = get_entry(entries, "cheatsEnabled")
    creative = get_entry(entries, "hasBeenLoadedInCreative")

    hc_val = hardcore.value if hardcore else 0
    diff_val = difficulty.value if difficulty else -1
    gt_val = gametype.value if gametype else -1
    cmd_val = commands.value if commands else 0
    cheat_val = cheats.value if cheats else 0
    cr_val = creative.value if creative else 0

    issues: List[str] = []
    if hc_val != 1:
        issues.append(f"IsHardcore={hc_val} (se esperaba 1)")
    if get_entry(entries, "hardcore") is not None:
        issues.append("clave heredada incorrecta 'hardcore' presente (ejecuta el parche para limpiarla)")
    if diff_val != 3:
        issues.append(f"Difficulty={diff_val} (se esperaba 3 = Hard)")
    if gt_val != 0:
        issues.append(f"GameType={gt_val} (se esperaba 0 = Survival)")
    if cmd_val != 0:
        issues.append(f"commandsEnabled={cmd_val} (se esperaba 0 para Logros)")
    if cheat_val != 0:
        issues.append(f"cheatsEnabled={cheat_val} (se esperaba 0 para Logros)")
    if cr_val != 0:
        issues.append(
            f"hasBeenLoadedInCreative={cr_val} (¡ALERTA! Este mundo ya perdió los Logros)"
        )

    return (len(issues) == 0), issues


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Activa o verifica Hardcore nativo y Logros en un level.dat de Bedrock."
    )
    parser.add_argument("level_dat", type=Path, help="Ruta al archivo level.dat")
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Solo verifica el estado (no modifica el archivo). Exit 0 si OK, 1 si falla.",
    )
    args = parser.parse_args()

    path: Path = args.level_dat
    if not path.is_file():
        print(f"[ERROR] No existe el archivo: {path}", file=sys.stderr)
        return 1

    raw = path.read_bytes()
    storage_version, root_name, entries = parse_level_dat(raw)

    if args.verify:
        ok, issues = evaluate_status(entries)
        if ok:
            print(
                f"[OK] {path} -> IsHardcore=1, Difficulty=3, Survival, "
                f"commandsEnabled=0, cheatsEnabled=0, Logros ACTIVOS (storage v{storage_version})"
            )
            return 0
        print(f"[FAIL] {path} no cumple requisitos Hardcore/Logros:", file=sys.stderr)
        for issue in issues:
            print(f"  - {issue}", file=sys.stderr)
        return 1

    backup_path = path.with_suffix(".dat.bak")
    if not backup_path.exists():
        shutil.copy2(path, backup_path)
        print(f"[BACKUP] Respaldo creado en: {backup_path}")

    creative = get_entry(entries, "hasBeenLoadedInCreative")
    if creative is not None and creative.value != 0:
        print(
            "[ADVERTENCIA] Este mundo tiene hasBeenLoadedInCreative=1. "
            "Los logros fueron desactivados previamente al abrirlo en Creativo. "
            "Genera un mundo nuevo para tener logros 100% activos.",
            file=sys.stderr,
        )

    if remove_entry(entries, "hardcore"):
        print("[LIMPIEZA] Eliminada clave incorrecta 'hardcore' en minúsculas.")

    set_entry(entries, "IsHardcore", TAG_BYTE, 1)
    set_entry(entries, "Difficulty", TAG_INT, 3)
    set_entry(entries, "GameType", TAG_INT, 0)
    set_entry(entries, "commandsEnabled", TAG_BYTE, 0)
    set_entry(entries, "cheatsEnabled", TAG_BYTE, 0)

    patched = serialize_level_dat(storage_version, root_name, entries)
    # Auto-verificación antes de sobrescribir
    parse_level_dat(patched)

    tmp_path = path.with_suffix(".dat.tmp")
    tmp_path.write_bytes(patched)
    tmp_path.replace(path)

    ok, issues = evaluate_status(entries)
    if ok:
        print(
            f"[OK] {path} actualizado -> IsHardcore=1, Difficulty=3, GameType=0, "
            f"commandsEnabled=0, cheatsEnabled=0, Logros ACTIVOS ({len(patched)} bytes)"
        )
        return 0

    print("[ADVERTENCIA] Parche aplicado, pero quedan alertas:", file=sys.stderr)
    for issue in issues:
        print(f"  - {issue}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
