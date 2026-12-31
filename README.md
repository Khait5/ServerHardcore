# Servidor Minecraft Bedrock Hardcore — 4 Bosses (Ubuntu Linux)

Configuración completa, lista para desplegar en **Ubuntu**, de un **Minecraft Bedrock Dedicated Server (última versión `1.26.71+` / compatible desde `1.21.90`)** en modo **Hardcore nativo**, **100% compatible con Logros (Achievements)** y mecánicas **100% Vanilla**, con:
- **Panel visual superpuesto compacto** (sin desbordamiento y con **2x Shift** para expandir u ocultar).
- **27 objetivos secuenciales 1 a 1**: **15 Fundamentos Comunes** + **4 Bosses ordenados por accesibilidad/dificultad** (12 pasos).
- **Contador nativo de días sobrevividos (`Día X`)** usando `world.getDay() + 1` (100% compatible con Logros; se reinicia a `Día 1` en cada reset).
- **Contador de muertes/reinicios histórico** desde la instalación del servidor (sincronizado automáticamente desde `backups/fallen_runs/` y `backups/hardcore_stats.json`).
- **Coordenadas `X Y Z` en tiempo real** en ambos paneles, e **iconos pixel-art de minerales disponibles según tu altura Y y dimensión** (`font/glyph_E0.png`) en el panel ampliado.
- **Tiempo de juego activo** (`hc_playtime_seconds`): **solo cuenta cuando hay jugadores conectados**.
- **Progreso 100% sincronizado en equipo** entre todos los jugadores conectados.
- **Auto-reset del mundo al morir cualquier jugador** mediante `scripts/hardcore_watchdog.py` (con respaldo automático en `backups/fallen_runs/` y Logros activos en cada nueva partida).

---

## ¿Qué incluye este proyecto?

| Ruta | Descripción |
| :--- | :--- |
| `setup_ubuntu.sh` | Instala dependencias, descarga la **última versión oficial Linux** de Mojang, instala los packs, genera el mundo inicial y activa Hardcore nativo (`IsHardcore=1`). |
| `start_server.sh` | Lanza el servidor bajo el watchdog Hardcore (`--screen` y `--no-reset` opcionales). |
| `deploy_ubuntu.sh` | **Actualización automática en 1 comando**: detiene `screen`, configura `core.fileMode false`, hace `git pull`, aplica `chmod +x`, ejecuta `./update_server.sh` *(o `./update_packs.sh` con `--packs-only`)* y arranca `./start_server.sh --screen`. |
| `update_packs.sh` | **Actualización segura de interfaz/packs**: actualiza BP, RP y el contador histórico de muertes **sin tocar ni borrar tu mundo actual**. |
| `update_server.sh` | Respalda tu mundo y actualiza los binarios del servidor a la última versión sin perder progreso. |
| `scripts/enable_hardcore.py` | Editor/verificador NBT Little-Endian nativo para `level.dat`. Activa `IsHardcore=1`, `Difficulty=3`, `GameType=0`, `commandsEnabled=0`, `cheatsEnabled=0` y verifica Logros. |
| `scripts/hardcore_watchdog.py` | Watchdog multiplataforma (Ubuntu / Windows). Al morir un jugador, respalda el mundo caído, borra el mundo, genera uno nuevo virgen, activa `IsHardcore=1` + Logros y relanza el servidor. |
| `server.properties` | Ajustes Vanilla Hardcore (`gamemode=survival`, `difficulty=hard`, `allow-cheats=false`, `texturepack-required=true`, `content-log-console-output-enabled=true`). |
| `systemd/bedrock-hardcore.service` | Unidad `systemd` lista para dejar el servidor corriendo 24/7 en Ubuntu con auto-reset. |
| `packs/hardcore_objectives_bp/` | **Behavior Pack** (Script API v2.1.0 estable, sin Beta APIs, sin trucos). |
| `packs/hardcore_objectives_rp/` | **Resource Pack v1.0.6** (panel fijo `152px`, fuente `0.62`, `clips_children: true` y fuente pixel-art `font/glyph_E0.png` con siluetas clásicas de minerales, calavera y reloj). |
| `world_config/` | Vinculación automática de `world_behavior_packs.json` y `world_resource_packs.json`. |
| `tests/` | Suite automatizada (`test_enable_hardcore.py`, `test_watchdog.py`, `test_progression.mjs`, `validate_project.py`). |

---

## Compatibilidad con Logros (Achievements)

1. **`allow-cheats=false`** en `server.properties` y `commandsEnabled=0` + `cheatsEnabled=0` en `level.dat`.
2. **Sin Beta APIs ni experimentos**: `@minecraft/server` `2.1.0` estable con `metadata.product_type: "addon"`.
3. **Control sin chat, sin comandos y sin objetos**: **2x Agacharse (doble Shift rápido)** cicla el panel entre **`compact` → `expanded` → `hidden` → `compact`**.
4. **Progreso compartido y auto-reset externos**: el Behavior Pack solo *observa* inventarios/equipo/dimensiones/muertes y emite `[HC_RESET_TRIGGER]` a consola para que `hardcore_watchdog.py` reinicie el mundo de forma limpia.

---

## Ruta Secuencial de 27 Objetivos (1 a 1)

### Fase 0 — Fundamentos Comunes (15 pasos)
1. **Mesa de Crafteo**: 1 Mesa de Crafteo.
2. **Herramientas Madera**: 1 Pico y 1 Hacha de madera+.
3. **Era de Piedra**: 1 Pico y 1 Hacha de piedra+.
4. **Carbón y Antorchas**: 8 Carbón y 8 Antorchas.
5. **Horno y Cama**: 1 Horno y 1 Cama.
6. **Fuente de Alimento**: 8 comidas cocinadas/pan.
7. **Minar Hierro**: 16 Hierro Crudo (o lingotes).
8. **Fundir Hierro**: 16 Lingotes de Hierro.
9. **Equipo de Hierro**: Pico, Espada, Hacha de hierro+ y 1 Cubo de Agua.
10. **Armadura y Escudo**: 1 Escudo y 4 piezas de Armadura de hierro+.
11. **Buscar Diamante**: Descender a `Y <= -30` en el Overworld.
12. **Minar Diamantes**: 8 Diamantes.
13. **Herramientas Diamante**: Pico y Espada de diamante+.
14. **Armadura de Diamante**: 2 piezas de Armadura de diamante+.
15. **Portal al Nether**: Viaja a la dimensión del Nether.

### Boss 1/4 — Guardián Anciano (`Monumento Oceánico`)
16. **Antídoto Marino**: 2 Cubos de Leche.
17. **Monumento Oceánico**: 1 Prismarina o Linterna del Mar.
18. **BOSS 1/4: Guardián Anciano** (`minecraft:elder_guardian`).

### Boss 2/4 — Dragón del End (`El End`)
19. **Fortaleza del Nether**: 6 Varas de Blaze.
20. **Portal al End**: 12 Ojos de Ender.
21. **BOSS 2/4: Dragón del End** (`minecraft:ender_dragon`).

### Boss 3/4 — El Wither (`Invocable`)
22. **Invocación Maldita**: 4 Arena/Tierra de Almas y 3 Cráneos Wither.
23. **Forja de Netherite**: 1 objeto o lingote de Netherite.
24. **BOSS 3/4: El Wither** (`minecraft:wither`).

### Boss 4/4 — El Warden (`Ciudad Antigua / Deep Dark`)
25. **Equipo de Sigilo**: 16 Lanas y 1 Manzana Dorada.
26. **Ciudad Antigua**: 1 Fragmento de Eco, Catalizador o Sensor de Sculk.
27. **BOSS 4/4: El Warden** (`minecraft:warden`).

---

## Despliegue en Ubuntu Linux

```bash
cd ~/ServerHardcore
chmod +x setup_ubuntu.sh start_server.sh update_server.sh scripts/enable_hardcore.py scripts/hardcore_watchdog.py

# Puertos UDP
sudo ufw allow 19132/udp
sudo ufw allow 19133/udp

# Instalar última versión oficial y preparar mundo Hardcore
./setup_ubuntu.sh

# Arrancar con auto-reset al morir (o añade --no-reset para desactivarlo)
./start_server.sh
./start_server.sh --screen
```

### Opción 24/7 con `systemd`

```bash
sudo cp systemd/bedrock-hardcore.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now bedrock-hardcore
sudo journalctl -u bedrock-hardcore -f
```

---

## Actualizar en Ubuntu en 1 comando (SIN borrar el mundo)

```bash
cd ~/ServerHardcore
chmod +x deploy_ubuntu.sh

# Actualiza repo + servidor + packs y arranca en screen (conservando tu mundo):
./deploy_ubuntu.sh

# O si solo quieres actualizar la interfaz/packs sin volver a bajar el binario de Mojang:
./deploy_ubuntu.sh --packs-only
```

---

## Pruebas Automatizadas

```bash
python3 tests/test_enable_hardcore.py
python3 tests/test_watchdog.py
node tests/test_progression.mjs
python3 tests/validate_project.py
```
