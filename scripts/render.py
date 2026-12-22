#!/usr/bin/env python3
"""Render STEREO AI visual overlays over an already-cleaned video.

This tool does not cut, trim, blur, resize, speed-change, or re-edit the source
video. It creates graphical overlays from the animation plan and composites
them over the source while stream-copying the original audio track.

Requirements:
    Python 3.10+
    FFmpeg + FFprobe available on PATH
    pip install -r scripts/requirements.txt

Example:
    python scripts/render.py \
      --plan JOB/animation-plan.json \
      --library . \
      --output JOB/stereo-animation.mp4
"""

from __future__ import annotations

import argparse
import html
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any

try:
    import cairosvg
    from PIL import Image, ImageChops, ImageOps
    from jsonschema import Draft202012Validator
except ImportError as exc:  # pragma: no cover - helpful runtime diagnostic
    missing = getattr(exc, "name", "unknown package")
    raise SystemExit(
        f"Missing dependency: {missing}. Install with: "
        "python -m pip install -r scripts/requirements.txt"
    ) from exc


SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_LIBRARY = SCRIPT_DIR.parent
DEFAULT_SCHEMA = DEFAULT_LIBRARY / "schemas" / "animation-plan.schema.json"
DEFAULT_CATALOG = DEFAULT_LIBRARY / "templates" / "catalog.json"

ALLOWED_ENTER = {
    "fade-in", "slide-up", "slide-left", "slide-right", "drop-in",
    "scale-in", "zoom-in", "pop-in",
    "draw-on", "wipe-up", "wipe-down", "wipe-center", "stagger",
}
ALLOWED_EXIT = {"fade-out", "slide-out-down", "slide-out-up", "slide-out-left",
                "zoom-out", "wipe-out-left"}
# exits that still need the alpha ramp so the element never pops out of existence.
# A 72-120 px travel is far smaller than a card, so motion alone would leave the
# element half in frame when `enable` cuts it: these fade while they move.
ALPHA_ENTER = {"fade-in", "slide-up", "slide-left", "slide-right", "drop-in",
               "scale-in", "zoom-in", "pop-in"}
ALPHA_EXIT = {"fade-out", "zoom-out", "slide-out-down", "slide-out-up", "slide-out-left"}
# per-preset travel distance in pixels, scaled down for short clips
TRAVEL = {"slide-up": (0, 72), "drop-in": (0, -72), "slide-left": (96, 0),
          "slide-right": (-96, 0)}
EXIT_TRAVEL = {"slide-out-down": (0, 72), "slide-out-up": (0, -72),
               "slide-out-left": (-120, 0)}
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
# quality gates from SKILL.md hard rules 9 and 10: the frame must not sit empty,
# and an element must stay at full opacity long enough to be read
MAX_EMPTY_GAP_SECONDS = 0.4
MIN_FULL_OPACITY_DWELL = 0.5
MIN_COVERAGE_RATIO = 0.90
# a template shrunk below this renders smaller than the burned-in captions
MIN_TEMPLATE_SCALE = 0.80
PLACEHOLDER_RE = re.compile(r"\{\{([A-Za-z0-9_]+)\}\}|(?<!\{)\{([A-Za-z0-9_]+)\}(?!\})")


class RenderError(RuntimeError):
    """An expected, user-correctable rendering or input error."""


@dataclass
class RenderItem:
    element_id: str
    source_png: Path
    start: float
    end: float
    x: int
    y: int
    width: int
    height: int
    opacity: float
    enter: str | None
    enter_duration: float
    exit: str | None
    exit_duration: float
    delay: float
    stagger_seconds: float
    z_index: int
    order: int


def run_command(args: list[str], *, capture: bool = True) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            args,
            check=True,
            text=True,
            stdout=subprocess.PIPE if capture else None,
            stderr=subprocess.PIPE if capture else None,
        )
    except FileNotFoundError as exc:
        raise RenderError(f"Не найдена программа: {args[0]}. Установи FFmpeg и FFprobe и добавь их в PATH.") from exc
    except subprocess.CalledProcessError as exc:
        details = (exc.stderr or exc.stdout or "").strip()
        if len(details) > 7000:
            details = details[-7000:]
        raise RenderError(f"Команда завершилась с ошибкой ({exc.returncode}):\n{details}") from exc


def ffprobe_info(video: Path, ffprobe: str) -> dict[str, Any]:
    result = run_command([
        ffprobe, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)
    ])
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise RenderError("FFprobe вернул некорректный JSON.") from exc

    video_streams = [s for s in data.get("streams", []) if s.get("codec_type") == "video"]
    if not video_streams:
        raise RenderError(f"В файле нет видеодорожки: {video}")
    stream = video_streams[0]

    def parse_rate(value: str | None) -> float:
        if not value or value == "0/0":
            return 0.0
        try:
            return float(Fraction(value))
        except (ValueError, ZeroDivisionError):
            return 0.0

    duration = stream.get("duration") or data.get("format", {}).get("duration")
    try:
        duration_value = float(duration)
    except (TypeError, ValueError):
        duration_value = 0.0
    fps = parse_rate(stream.get("avg_frame_rate")) or parse_rate(stream.get("r_frame_rate"))
    if duration_value <= 0 or fps <= 0:
        raise RenderError("Не удалось определить длительность или FPS исходного видео.")

    return {
        "duration": duration_value,
        "width": int(stream.get("width", 0)),
        "height": int(stream.get("height", 0)),
        "fps": fps,
        "video_codec": stream.get("codec_name", "unknown"),
        "audio_streams": [s for s in data.get("streams", []) if s.get("codec_type") == "audio"],
        "format_name": data.get("format", {}).get("format_name", "unknown"),
    }


def load_json(path: Path) -> dict[str, Any]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise RenderError(f"Файл не найден: {path}") from exc
    except json.JSONDecodeError as exc:
        raise RenderError(f"Некорректный JSON в {path}: {exc}") from exc


def validate_plan(plan: dict[str, Any], schema_path: Path) -> None:
    schema = load_json(schema_path)
    validator = Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(plan), key=lambda e: list(e.path))
    if errors:
        messages = []
        for err in errors[:20]:
            location = ".".join(str(x) for x in err.absolute_path) or "<root>"
            messages.append(f"- {location}: {err.message}")
        raise RenderError("animation-plan.json не прошёл проверку схемы:\n" + "\n".join(messages))


def resolve_project_file(project_dir: Path, raw_path: str, *, must_exist: bool = True) -> Path:
    p = Path(raw_path).expanduser()
    resolved = (p if p.is_absolute() else project_dir / p).resolve()
    if must_exist and not resolved.is_file():
        raise RenderError(f"Файл проекта не найден: {resolved}")
    return resolved


def safe_project_asset(project_dir: Path, raw_path: str) -> Path:
    p = Path(raw_path)
    if p.is_absolute() or ".." in p.parts:
        raise RenderError(f"Недопустимый путь к ресурсу проекта: {raw_path}")
    resolved = (project_dir / p).resolve()
    try:
        resolved.relative_to(project_dir.resolve())
    except ValueError as exc:
        raise RenderError(f"Ресурс выходит за пределы папки проекта: {raw_path}") from exc
    if not resolved.is_file():
        raise RenderError(f"Ресурс не найден: {resolved}")
    return resolved


def load_catalog(library: Path) -> dict[str, dict[str, Any]]:
    catalog_path = library / "templates" / "catalog.json"
    catalog = load_json(catalog_path)
    templates = catalog.get("templates", [])
    by_id: dict[str, dict[str, Any]] = {}
    for item in templates:
        template_id = item.get("id")
        if template_id:
            by_id[template_id] = item
    if not by_id:
        raise RenderError(f"В каталоге нет шаблонов: {catalog_path}")
    return by_id


def validate_template_data(template_id: str, metadata: dict[str, Any], data: dict[str, Any]) -> None:
    fields = {f["name"]: f for f in metadata.get("fields", [])}
    unknown = set(data) - set(fields)
    if unknown:
        raise RenderError(f"Шаблон {template_id}: неизвестные поля: {', '.join(sorted(unknown))}")

    missing = [name for name, spec in fields.items() if spec.get("required") and name not in data]
    if missing:
        raise RenderError(f"Шаблон {template_id}: отсутствуют обязательные поля: {', '.join(missing)}")

    for name, value in data.items():
        spec = fields[name]
        field_type = spec.get("type", "string")
        if field_type == "string":
            if not isinstance(value, str):
                raise RenderError(f"Шаблон {template_id}: поле {name} должно быть строкой.")
            max_length = spec.get("max_length")
            if max_length is not None and len(value) > max_length:
                raise RenderError(f"Шаблон {template_id}: поле {name} длиннее {max_length} символов.")
        elif field_type == "number":
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise RenderError(f"Шаблон {template_id}: поле {name} должно быть числом.")
            if "minimum" in spec and value < spec["minimum"]:
                raise RenderError(f"Шаблон {template_id}: поле {name} меньше {spec['minimum']}.")
            if "maximum" in spec and value > spec["maximum"]:
                raise RenderError(f"Шаблон {template_id}: поле {name} больше {spec['maximum']}.")


def substitute_template(svg_text: str, metadata: dict[str, Any], data: dict[str, Any], template_id: str) -> str:
    fields = {f["name"]: f for f in metadata.get("fields", [])}
    values: dict[str, str] = {}
    for name, spec in fields.items():
        value = data.get(name, "")
        if isinstance(value, bool):
            value_text = "true" if value else "false"
        elif isinstance(value, float):
            value_text = f"{value:g}"
        else:
            value_text = str(value)
        values[name] = html.escape(value_text, quote=True)

    def replace(match: re.Match[str]) -> str:
        name = match.group(1) or match.group(2)
        if name not in values:
            raise RenderError(f"Шаблон {template_id}: в SVG есть неизвестный placeholder {{{{{name}}}}}.")
        return values[name]

    rendered = PLACEHOLDER_RE.sub(replace, svg_text)
    leftovers = PLACEHOLDER_RE.findall(rendered)
    if leftovers:
        raise RenderError(f"Шаблон {template_id}: остались незаполненные поля SVG.")
    return rendered


def ensure_safe_svg(svg_bytes: bytes, label: str) -> None:
    try:
        root = ET.fromstring(svg_bytes)
    except ET.ParseError as exc:
        raise RenderError(f"Некорректный SVG ({label}): {exc}") from exc

    forbidden_tags = {"script", "foreignObject", "iframe", "object", "embed"}
    for elem in root.iter():
        tag = elem.tag.rsplit("}", 1)[-1]
        if tag in forbidden_tags:
            raise RenderError(f"SVG содержит запрещённый элемент <{tag}>: {label}")
        for key, value in elem.attrib.items():
            key_local = key.rsplit("}", 1)[-1].lower()
            if key_local.startswith("on"):
                raise RenderError(f"SVG содержит обработчик событий {key}: {label}")
            if key_local in {"href", "src"} and value and not value.startswith(("#", "data:image/")):
                raise RenderError(f"SVG содержит внешнюю ссылку: {label}")


def crop_alpha(image: Image.Image) -> tuple[Image.Image, tuple[int, int]]:
    image = image.convert("RGBA")
    alpha = image.getchannel("A")
    bbox = alpha.getbbox()
    if not bbox:
        raise RenderError("Графический элемент полностью прозрачный.")
    cropped = image.crop(bbox)
    return cropped, (bbox[0], bbox[1])


def render_template(element: dict[str, Any], library: Path, catalog: dict[str, dict[str, Any]], width: int, height: int, out_png: Path) -> tuple[int, int, int, int]:
    template_id = element["template_id"]
    if template_id not in catalog:
        raise RenderError(f"Неизвестный template_id: {template_id}")
    entry = catalog[template_id]
    template_dir = (library / "templates" / entry["path"]).resolve()
    metadata_path = template_dir / "template.json"
    metadata = load_json(metadata_path)
    data = element.get("data", {})
    validate_template_data(template_id, metadata, data)

    enter = element.get("animation", {}).get("enter", {}).get("preset")
    if enter and enter not in metadata.get("supported_animations", []):
        raise RenderError(
            f"Шаблон {template_id} не поддерживает анимацию {enter}. "
            f"Поддерживается: {', '.join(metadata.get('supported_animations', []))}"
        )

    svg_path = template_dir / metadata.get("source", "template.svg")
    try:
        svg_text = svg_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise RenderError(f"Не удалось прочитать SVG шаблона: {svg_path}") from exc
    replaced = substitute_template(svg_text, metadata, data, template_id)
    placement = element.get("placement")
    if placement:
        # Render the full template canvas first, crop its visible artwork, then
        # fit that artwork into a per-video placement box. This lets the agent move
        # a template away from a speaker or screen content without distorting it.
        canvas = metadata.get("canvas", {})
        render_w = int(canvas.get("width", 1920))
        render_h = int(canvas.get("height", 1080))
    else:
        render_w, render_h = width, height
    try:
        png_bytes = cairosvg.svg2png(bytestring=replaced.encode("utf-8"), output_width=render_w, output_height=render_h)
    except Exception as exc:
        raise RenderError(f"Не удалось преобразовать шаблон {template_id} в PNG: {exc}") from exc

    from io import BytesIO
    with Image.open(BytesIO(png_bytes)) as im:
        cropped, (crop_x, crop_y) = crop_alpha(im)
        if placement:
            box_w = max(1, round(float(placement["width"]) * width))
            box_h = max(1, round(float(placement["height"]) * height))
            fitted = ImageOps.contain(cropped, (box_w, box_h), method=Image.Resampling.LANCZOS)
            scale = min(box_w / max(1, cropped.width), box_h / max(1, cropped.height))
            if scale < MIN_TEMPLATE_SCALE:
                print(
                    f"WARNING: шаблон {template_id} сжат до {scale:.2f} от проектного размера "
                    f"(арт {cropped.width}x{cropped.height} в box {box_w}x{box_h}). Его текст станет "
                    f"мельче сожжённых субтитров: возьми box больше или нарисуй custom_svg "
                    f"в реальных пикселях кадра (SKILL.md, hard rule 10).",
                    file=sys.stderr,
                )
            fitted_canvas = Image.new("RGBA", (box_w, box_h), (0, 0, 0, 0))
            dx = (box_w - fitted.width) // 2
            dy = (box_h - fitted.height) // 2
            fitted_canvas.alpha_composite(fitted, (dx, dy))
            final_image, (fx, fy) = crop_alpha(fitted_canvas)
            final_image.save(out_png, format="PNG", optimize=True)
            x = round(float(placement["x"]) * width) + fx
            y = round(float(placement["y"]) * height) + fy
            return x, y, final_image.width, final_image.height
        cropped.save(out_png, format="PNG", optimize=True)
        return crop_x, crop_y, cropped.width, cropped.height


def render_custom_svg(asset: Path, placement: dict[str, float], width: int, height: int, out_png: Path) -> tuple[int, int, int, int]:
    tw = max(1, round(placement["width"] * width))
    th = max(1, round(placement["height"] * height))
    svg_bytes = asset.read_bytes()
    ensure_safe_svg(svg_bytes, str(asset))
    try:
        png_bytes = cairosvg.svg2png(bytestring=svg_bytes, output_width=tw, output_height=th)
    except Exception as exc:
        raise RenderError(f"Не удалось преобразовать пользовательский SVG {asset}: {exc}") from exc
    from io import BytesIO
    with Image.open(BytesIO(png_bytes)) as im:
        cropped, (cx, cy) = crop_alpha(im)
        cropped.save(out_png, format="PNG", optimize=True)
    x = round(placement["x"] * width) + cx
    y = round(placement["y"] * height) + cy
    return x, y, cropped.width, cropped.height


def render_image(asset: Path, placement: dict[str, float], fit: str, width: int, height: int, out_png: Path) -> tuple[int, int, int, int]:
    tw = max(1, round(placement["width"] * width))
    th = max(1, round(placement["height"] * height))
    try:
        with Image.open(asset) as im:
            source = im.convert("RGBA")
    except Exception as exc:
        raise RenderError(f"Не удалось открыть изображение {asset}: {exc}") from exc

    if fit == "cover":
        fitted = ImageOps.fit(source, (tw, th), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
        x_off = y_off = 0
        canvas = fitted
    else:
        contained = ImageOps.contain(source, (tw, th), method=Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        x_off = (tw - contained.width) // 2
        y_off = (th - contained.height) // 2
        canvas.alpha_composite(contained, (x_off, y_off))

    cropped, (cx, cy) = crop_alpha(canvas)
    cropped.save(out_png, format="PNG", optimize=True)
    x = round(placement["x"] * width) + cx
    y = round(placement["y"] * height) + cy
    return x, y, cropped.width, cropped.height


MASK_KINDS = {"draw-on", "wipe-up", "wipe-down", "wipe-center", "wipe-out-left"}


def mask_geq(kind: str, prog: str) -> str:
    """A per-pixel alpha mask for the wipe presets.

    Must run BEFORE scale: chaining geq after a scale with eval=frame aborts
    ffmpeg with "malloc(): corrupted top size". geq also keeps the frame size
    constant, which crop/pad with per-frame expressions cannot - they force the
    filtergraph to reinitialize and the whole render fails.
    """
    mask = {
        "draw-on": f"lt(X,W*{prog})",
        "wipe-up": f"gt(Y,H*(1-{prog}))",
        "wipe-down": f"lt(Y,H*{prog})",
        "wipe-center": f"lt(abs(X-W/2),(W/2)*{prog})",
        "wipe-out-left": f"gt(X,W*{prog})",
    }[kind]
    return f"geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='alpha(X,Y)*{mask}'"


def fmt(value: float) -> str:
    return f"{value:.6f}".rstrip("0").rstrip(".") or "0"


def clamp_duration(value: float | None, maximum: float, default: float) -> float:
    if value is None:
        value = default
    return max(0.0, min(float(value), max(0.0, maximum)))


def prepare_items(plan: dict[str, Any], project_dir: Path, library: Path, catalog: dict[str, dict[str, Any]], width: int, height: int, duration: float, temp_dir: Path) -> list[RenderItem]:
    items: list[RenderItem] = []
    order = 0

    for scene in plan.get("scenes", []):
        scene_start = float(scene["start_seconds"])
        scene_end = float(scene["end_seconds"])
        if scene_start < 0 or scene_end <= scene_start or scene_end > duration + 0.05:
            raise RenderError(f"Сцена {scene['id']} имеет некорректные тайминги.")

        elements = scene.get("elements", [])
        for index, element in enumerate(elements):
            element_id = element["id"]
            start = float(element["start_seconds"])
            end = float(element["end_seconds"])
            if start < 0 or end <= start or end > duration + 0.05:
                raise RenderError(f"Элемент {element_id}: тайминги должны быть в пределах 0–{duration:.3f} сек.")
            if start < scene_start - 0.05 or end > scene_end + 0.05:
                raise RenderError(f"Элемент {element_id}: его тайминги выходят за границы сцены {scene['id']}.")

            animation = element.get("animation", {}) or {}
            enter_data = animation.get("enter", {}) or {}
            exit_data = animation.get("exit", {}) or {}
            enter = enter_data.get("preset")
            if enter and enter not in ALLOWED_ENTER:
                raise RenderError(f"Элемент {element_id}: неизвестная анимация появления {enter}.")
            exit_preset = exit_data.get("preset")
            if exit_preset and exit_preset not in ALLOWED_EXIT:
                raise RenderError(f"Элемент {element_id}: неизвестная анимация исчезновения {exit_preset}.")

            delay = float(enter_data.get("delay_seconds", 0) or 0)
            stagger_seconds = float(enter_data.get("stagger_seconds", 0) or 0)
            if enter == "stagger":
                delay += index * stagger_seconds
                enter = "fade-in"

            effective_start = start + delay
            if effective_start >= end:
                raise RenderError(f"Элемент {element_id}: задержка анимации оставляет нулевую длительность.")
            clip_duration = end - effective_start
            enter_duration = clamp_duration(enter_data.get("duration_seconds"), clip_duration, 0.4)
            exit_duration = clamp_duration(exit_data.get("duration_seconds"), clip_duration, 0.3)

            png_path = temp_dir / f"overlay_{order:03d}_{element_id}.png"
            kind = element["kind"]
            if kind == "template":
                x, y, w, h = render_template(element, library, catalog, width, height, png_path)
            elif kind == "custom_svg":
                asset = safe_project_asset(project_dir, element["asset_path"])
                x, y, w, h = render_custom_svg(asset, element["placement"], width, height, png_path)
            elif kind == "image":
                asset = safe_project_asset(project_dir, element["asset_path"])
                x, y, w, h = render_image(asset, element["placement"], element["fit"], width, height, png_path)
            else:  # guarded by schema, kept as a defensive check
                raise RenderError(f"Элемент {element_id}: неизвестный kind={kind}.")

            if x < 0 or y < 0 or x + w > width or y + h > height:
                raise RenderError(
                    f"Элемент {element_id} выходит за границы кадра: x={x}, y={y}, w={w}, h={h}; "
                    f"размер кадра {width}x{height}."
                )

            items.append(RenderItem(
                element_id=element_id,
                source_png=png_path,
                start=effective_start,
                end=end,
                x=x,
                y=y,
                width=w,
                height=h,
                opacity=float(element.get("opacity", 1.0)),
                enter=enter,
                enter_duration=enter_duration,
                exit=exit_preset or "fade-out",
                exit_duration=exit_duration,
                delay=delay,
                stagger_seconds=stagger_seconds,
                z_index=int(element.get("z_index", 10)),
                order=order,
            ))
            order += 1

    return sorted(items, key=lambda x: (x.z_index, x.start, x.order))


def report_quality(items: list[RenderItem], duration: float) -> None:
    """Report diagnostics for SKILL.md hard rules 9 and 10.

    Warnings, not errors: inspect long gaps in the footage. Graphic-led scenes
    should stay covered, while a meaningful screencast may need free space.
    Item windows already include the resolved stagger delay.
    """
    if not items:
        return
    spans = sorted((item.start, item.end) for item in items)
    merged: list[list[float]] = []
    for start, end in spans:
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])

    gaps: list[tuple[float, float]] = []
    cursor = 0.0
    for start, end in merged:
        if start - cursor > 0.01:
            gaps.append((cursor, start))
        cursor = end
    if duration - cursor > 0.01:
        gaps.append((cursor, duration))

    covered = sum(end - start for start, end in merged)
    ratio = covered / duration if duration else 1.0
    print(f"Покрытие графикой: {covered:.2f} с из {duration:.2f} с ({100 * ratio:.1f}%)")
    starts = sorted(item.start for item in items)
    opening = min(8.0, duration)
    opening_count = sum(start < opening for start in starts)
    entrance_gaps = [b - a for a, b in zip([0.0, *starts], [*starts, duration])]
    print(
        f"Новых графических появлений: {len(starts)} за {duration:.2f} с; "
        f"в первые {opening:g} с: {opening_count}; "
        f"самый длинный интервал без нового появления: {max(entrance_gaps):.2f} с"
    )
    if gaps:
        print("Провалы без графики: " + ", ".join(
            f"{start:.2f}-{end:.2f} ({end - start:.2f} с)" for start, end in gaps))
    for start, end in gaps:
        if end - start > MAX_EMPTY_GAP_SECONDS:
            print(
                f"WARNING: кадр пустует {end - start:.2f} с на {start:.2f}-{end:.2f} с "
                f"(ориентир {MAX_EMPTY_GAP_SECONDS} с) — проверь: на меловом фоне добавь "
                f"элемент, на содержательном скринкасте оставь обзор (SKILL.md, rule 9).",
                file=sys.stderr,
            )
    if ratio < MIN_COVERAGE_RATIO:
        print(
            f"WARNING: графикой покрыто {100 * ratio:.1f}% длительности "
            f"(ориентир {100 * MIN_COVERAGE_RATIO:.0f}% для графических сцен) — "
            f"проверь пробелы по содержимому кадра (SKILL.md, rule 9).",
            file=sys.stderr,
        )

    for item in items:
        dwell = (item.end - item.start) - item.enter_duration - item.exit_duration
        if dwell < MIN_FULL_OPACITY_DWELL:
            print(
                f"WARNING: элемент {item.element_id} стоит на полной непрозрачности "
                f"{dwell:.2f} с (< {MIN_FULL_OPACITY_DWELL} с) — удлини окно или укороти "
                f"анимации, иначе текст не читается (SKILL.md, hard rule 10).",
                file=sys.stderr,
            )


def build_filter_graph(items: list[RenderItem], fps: float, width: int, height: int) -> str:
    chains: list[str] = []
    current = "0:v"

    for idx, item in enumerate(items):
        input_idx = idx + 1
        clip_duration = item.end - item.start
        ed = max(item.enter_duration, 0.001)
        xd = max(item.exit_duration, 0.001)
        fade_start = max(0.0, clip_duration - item.exit_duration)
        # Progress runs in the clip's own time inside filters and in the main
        # timeline inside the overlay expressions (t is also the local clock of
        # crop/pad/fade after setpts=PTS-STARTPTS, so those use it directly).
        # Each filter family gets its own spelling of the same progress: geq only
        # knows T, scale only knows n (and has no T), overlay expressions use t.
        enter_local = f"min(max(T/{fmt(ed)},0),1)"
        exit_local = f"min(max((T-{fmt(fade_start)})/{fmt(xd)},0),1)"
        enter_glob = f"min(max((t-{fmt(item.start)})/{fmt(ed)},0),1)"
        exit_glob = f"min(max((t-{fmt(item.end - item.exit_duration)})/{fmt(xd)},0),1)"
        enter_frames = f"min(1,n/{fmt(max(1.0, fps * ed))})"
        exit_frames = f"min(max((n-{fmt(fps * fade_start)})/{fmt(max(1.0, fps * xd))},0),1)"

        filters = ["format=rgba", f"trim=duration={fmt(clip_duration)}", "setpts=PTS-STARTPTS"]

        if item.enter in ALPHA_ENTER:
            if item.enter_duration > 0:
                filters.append(f"fade=t=in:st=0:d={fmt(item.enter_duration)}:alpha=1")

        # Mask reveals are built from crop+pad, not geq. geq is per-pixel and,
        # worse, chaining it after a scale with eval=frame corrupts the heap and
        # aborts ffmpeg ("malloc(): corrupted top size"). crop/pad evaluate per
        # frame, cost nothing, and give the same hard-edged wipe.
        enter_t = f"min(max(t/{fmt(ed)},0),1)"
        exit_t = f"min(max((t-{fmt(fade_start)})/{fmt(xd)},0),1)"
        for prog, kind in ((enter_local, item.enter), (exit_local, item.exit)):
            if kind in MASK_KINDS:
                filters.append(mask_geq(kind, prog))
        # `stagger` was converted to a per-element delay in prepare_items.

        enter_factor = {
            "scale-in": f"(0.90+0.10*{enter_frames})",
            "zoom-in": f"(1.15-0.15*{enter_frames})",
            # back-out easing: overshoots past 1.0 and settles, so the card lands
            "pop-in": (f"(0.80+0.20*(1+2.70158*pow({enter_frames}-1,3)"
                       f"+1.70158*pow({enter_frames}-1,2)))"),
        }.get(item.enter)
        exit_factor = f"(1+0.10*{exit_frames})" if item.exit == "zoom-out" else None
        factors = [f for f in (enter_factor, exit_factor) if f]
        if factors:
            product = "*".join(factors)
            filters.append(f"scale=w='max(1,iw*({product}))':h='max(1,ih*({product}))':eval=frame")

        if item.exit_duration > 0 and item.exit in ALPHA_EXIT:
            filters.append(f"fade=t=out:st={fmt(fade_start)}:d={fmt(item.exit_duration)}:alpha=1")

        if item.opacity < 0.999999:
            filters.append(f"colorchannelmixer=aa={fmt(item.opacity)}")

        filters.append(f"setpts=PTS+{fmt(item.start)}/TB")
        chains.append(f"[{input_idx}:v]{','.join(filters)}[ov{idx}]")

        if factors:
            # Center the animated scale inside the original placement rectangle.
            x_expr = f"{item.x}+({item.width}-overlay_w)/2"
            y_expr = f"{item.y}+({item.height}-overlay_h)/2"
        else:
            x_expr = str(item.x)
            y_expr = str(item.y)

        dx, dy = TRAVEL.get(item.enter or "", (0, 0))
        if dx:
            x_expr = f"({x_expr})+{dx}*(1-{enter_glob})"
        if dy:
            y_expr = f"({y_expr})+{dy}*(1-{enter_glob})"
        ex, ey = EXIT_TRAVEL.get(item.exit or "", (0, 0))
        if ex:
            x_expr = f"({x_expr})+{ex}*({exit_glob})"
        if ey:
            y_expr = f"({y_expr})+{ey}*({exit_glob})"

        next_label = f"v{idx}"
        chains.append(
            f"[{current}][ov{idx}]overlay="
            f"x='{x_expr}':y='{y_expr}':eval=frame:format=auto:"
            f"eof_action=pass:shortest=0:"
            f"enable='between(t,{fmt(item.start)},{fmt(item.end)})'[{next_label}]"
        )
        current = next_label

    chains.append(f"[{current}]format=yuv420p[vout]")
    return ";\n".join(chains)


def verify_project_metadata(plan: dict[str, Any], info: dict[str, Any], input_path: Path) -> None:
    project = plan["project"]
    expected_w, expected_h = int(project["width"]), int(project["height"])
    if (expected_w, expected_h) != (info["width"], info["height"]):
        raise RenderError(
            f"Размер видео не совпадает с animation-plan: в файле {info['width']}x{info['height']}, "
            f"в плане {expected_w}x{expected_h}. Обнови план по текущему очищенному видео."
        )
    expected_fps = float(project["fps"])
    if abs(expected_fps - info["fps"]) > 0.15:
        raise RenderError(
            f"FPS видео не совпадает с планом: файл {info['fps']:.3f}, план {expected_fps:.3f}. "
            "Обнови animation-plan по текущему очищенному видео."
        )
    expected_duration = float(project["duration_seconds"])
    if abs(expected_duration - info["duration"]) > 0.75:
        raise RenderError(
            f"Длительность видео не совпадает с планом: файл {info['duration']:.3f} сек, "
            f"план {expected_duration:.3f} сек. Проверь таймкоды и транскрипцию."
        )
    if not project.get("preserve_source_audio", False):
        raise RenderError("В animation-plan должно быть preserve_source_audio: true.")
    if not info["audio_streams"]:
        print("WARNING: в исходном видео не найдена аудиодорожка; будет сохранено видео без звука.", file=sys.stderr)


def validate_animation_plan(plan_path: Path, library: Path, input_override: Path | None, ffprobe: str) -> tuple[dict[str, Any], Path, dict[str, Any]]:
    project_dir = plan_path.resolve().parent
    plan = load_json(plan_path)
    validate_plan(plan, library / "schemas" / "animation-plan.schema.json")
    raw_input = str(input_override) if input_override else plan["project"]["source_video"]
    input_path = Path(raw_input).expanduser()
    if not input_path.is_absolute():
        input_path = (project_dir / input_path).resolve()
    if not input_path.is_file():
        raise RenderError(f"Исходное видео не найдено: {input_path}")
    info = ffprobe_info(input_path, ffprobe)
    verify_project_metadata(plan, info, input_path)
    return plan, input_path, info


def render(args: argparse.Namespace) -> Path:
    plan_path = args.plan.resolve()
    library = args.library.resolve()
    schema_path = library / "schemas" / "animation-plan.schema.json"
    if not schema_path.is_file():
        raise RenderError(f"Не найдена схема animation-plan: {schema_path}")
    if not (library / "templates" / "catalog.json").is_file():
        raise RenderError(f"Не найден каталог шаблонов: {library / 'templates' / 'catalog.json'}")

    plan, input_path, info = validate_animation_plan(plan_path, library, args.input, args.ffprobe)
    print(f"Исходное видео: {input_path}")
    print(f"Параметры: {info['width']}x{info['height']}, {info['fps']:.3f} FPS, {info['duration']:.2f} сек")
    print(f"Аудиодорожек: {len(info['audio_streams'])}")

    output = args.output.resolve() if args.output else input_path.with_name(input_path.stem + "_stereo-animation.mp4")
    if output == input_path:
        raise RenderError("Выходной файл не может совпадать с исходным.")
    output.parent.mkdir(parents=True, exist_ok=True)

    catalog = load_catalog(library)
    with tempfile.TemporaryDirectory(prefix="stereo-animation-", dir=str(output.parent)) as tmp_name:
        temp_dir = Path(tmp_name)
        items = prepare_items(
            plan, plan_path.resolve().parent, library, catalog,
            info["width"], info["height"], info["duration"], temp_dir
        )
        if not items:
            print("В плане нет визуальных элементов — копирую исходный файл без изменений.")
            shutil.copy2(input_path, output)
            return output

        report_quality(items, info["duration"])

        fps = info["fps"]
        graph = build_filter_graph(items, fps, info["width"], info["height"])
        graph_file = temp_dir / "filter_complex.txt"
        graph_file.write_text(graph, encoding="utf-8")

        # Many independent PNG inputs otherwise exhaust decoder/filter worker threads.
        cmd = [args.ffmpeg, "-hide_banner", "-y", "-threads", "1", "-i", str(input_path)]
        for item in items:
            clip_duration = item.end - item.start
            cmd += ["-threads", "1", "-loop", "1", "-framerate", fmt(fps), "-t", fmt(clip_duration), "-i", str(item.source_png)]
        cmd += [
            "-filter_complex_threads", "1",
            "-filter_complex_script", str(graph_file),
            "-map", "[vout]",
            "-map", "0:a?",
            "-map_metadata", "0",
            "-map_chapters", "0",
            "-c:v", args.video_codec,
            "-preset", args.preset,
            "-crf", str(args.crf),
            "-pix_fmt", "yuv420p",
            "-c:a", "copy",
            "-movflags", "+faststart",
            "-max_muxing_queue_size", "4096",
            str(output),
        ]
        print(f"Графических элементов: {len(items)}")
        if args.dry_run:
            print("\nFFmpeg command:\n" + subprocess.list2cmdline(cmd))
            print("\nFilter graph:\n" + graph)
            return output
        run_command(cmd, capture=not args.show_ffmpeg_log)

    # Verify that the result exists, has video, and retains the original audio streams.
    if not output.is_file() or output.stat().st_size == 0:
        raise RenderError("FFmpeg не создал выходной файл.")
    out_info = ffprobe_info(output, args.ffprobe)
    if (out_info["width"], out_info["height"]) != (info["width"], info["height"]):
        raise RenderError("После рендеринга изменилось разрешение видео.")
    if abs(out_info["duration"] - info["duration"]) > 1.0:
        raise RenderError(
            f"Длительность результата ({out_info['duration']:.2f} сек) отличается от исходника "
            f"({info['duration']:.2f} сек). Проверь результат."
        )
    if len(out_info["audio_streams"]) != len(info["audio_streams"]):
        raise RenderError("Количество аудиодорожек в результате не совпадает с исходником.")
    audio_keys = ("codec_name", "sample_rate", "channels", "channel_layout")
    for index, (source_audio, output_audio) in enumerate(zip(info["audio_streams"], out_info["audio_streams"]), start=1):
        for key in audio_keys:
            if source_audio.get(key) != output_audio.get(key):
                raise RenderError(f"Аудиодорожка {index}: параметр {key} изменился при сборке.")
    if abs(out_info["fps"] - info["fps"]) > 0.15:
        raise RenderError("После рендеринга изменилась частота кадров видео.")
    print(f"Готово: {output}")
    print(f"Размер: {output.stat().st_size / (1024 * 1024):.2f} MiB")
    print("Проверка: разрешение, длительность и количество аудиодорожек сохранены.")
    print("Примечание: это техническая проверка; визуальный просмотр кадров всё равно необходим.")
    return output


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Накладывает графику STEREO AI на уже очищенное видео, не перемонтируя исходник."
    )
    parser.add_argument("--plan", type=Path, required=True, help="Путь к animation-plan.json")
    parser.add_argument("--library", type=Path, default=DEFAULT_LIBRARY, help="Корневая папка библиотеки stereo-animation")
    parser.add_argument("--input", type=Path, help="Необязательная замена source_video из плана")
    parser.add_argument("--output", type=Path, help="Выходной MP4; по умолчанию рядом с исходником")
    parser.add_argument("--ffmpeg", default=os.environ.get("FFMPEG", "ffmpeg"), help="Путь к ffmpeg")
    parser.add_argument("--ffprobe", default=os.environ.get("FFPROBE", "ffprobe"), help="Путь к ffprobe")
    parser.add_argument("--video-codec", default="libx264", choices=["libx264", "libx265"], help="Видеокодек для визуального рендеринга")
    parser.add_argument("--preset", default="medium", choices=["ultrafast", "superfast", "veryfast", "faster", "fast", "medium", "slow", "slower", "veryslow"], help="Пресет кодирования")
    parser.add_argument("--crf", type=int, default=18, choices=range(0, 52), help="Качество кодирования: 0–51, меньше — выше качество")
    parser.add_argument("--dry-run", action="store_true", help="Проверить план и показать команду без рендеринга")
    parser.add_argument("--show-ffmpeg-log", action="store_true", help="Показывать полный вывод FFmpeg")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        render(args)
        return 0
    except RenderError as exc:
        print(f"ОШИБКА: {exc}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("Операция прервана пользователем.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
