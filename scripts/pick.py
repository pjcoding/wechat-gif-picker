"""Numbered local previews and selective, non-overwriting GIF export."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from gif_border import crop_option, input_format, plan_crop, trim_export

PAGE = 8
PALETTE = "split[a][b];[a]palettegen[p];[b][p]paletteuse"


def digest(path):
    checksum = hashlib.sha256()
    with path.open("rb") as src:
        for block in iter(lambda: src.read(131072), b""):
            checksum.update(block)
    return checksum.hexdigest()


def ffmpeg_run(exe, args, target):
    result = subprocess.run([exe, "-nostdin", "-v", "error", "-n",
                             "-filter_complex_threads", "2", *args, "-loop", "0", str(target)],
                            capture_output=True, timeout=180)
    if result.returncode or not target.is_file() or not target.stat().st_size:
        err = result.stderr.decode("utf-8", "replace").strip()
        raise ValueError(err[-350:] or "FFmpeg 无法生成动图")


def input_args(path):
    return ["-protocol_whitelist", "file,pipe", "-f", input_format(path),
            "-threads", "1", "-i", str(path)]


def sheet(exe, tiles, target):
    fonts = ["C:/Windows/Fonts/arialbd.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
    font = next((f for f in fonts if Path(f).is_file()), None)
    face = "fontfile='" + font.replace(":", r"\:") + "'" if font else "font='Sans'"
    inputs, parts, tags, slots = [], [], [], []
    columns = min(4, len(tiles))
    for i, (number, path) in enumerate(tiles):
        inputs.extend(input_args(path))
        tag = f"[tile{i}]"
        tags.append(tag)
        slots.append(f"{(i % columns) * 192}_{(i // columns) * 224}")
        parts.append(
            f"[{i}:v]setpts=PTS-STARTPTS,fps=8,scale=164:164:force_original_aspect_ratio=decrease,"
            "setsar=1,format=rgb24,pad=184:178:(ow-iw)/2:(oh-ih)/2:color=0xf0f4f6,"
            "pad=184:216:0:0:color=0x143447,"
            f"drawtext={face}:text='{number:02d}':fontcolor=white:fontsize=22:x=(w-tw)/2:y=189,"
            "pad=192:224:4:4:color=white,tpad=stop_mode=clone:stop_duration=3,"
            f"trim=duration=3,setpts=PTS-STARTPTS{tag}")
    stack = "null" if len(tiles) == 1 else f"xstack=inputs={len(tiles)}:layout={'|'.join(slots)}:fill=white"
    parts.append("".join(tags) + stack + "," + PALETTE)
    ffmpeg_run(exe, inputs + ["-filter_complex", ";".join(parts), "-t", "3"], target)


def preview(args, exe):
    directory = args.source.resolve(strict=True)
    if not directory.is_dir() or args.page < 1:
        raise ValueError("请提供本地文件夹和从 1 开始的页码")
    paths = sorted((p for p in directory.iterdir() if not p.is_symlink() and p.is_file()
                    and p.suffix.lower() in (".gif", ".wxgf")),
                   key=lambda p: (-p.stat().st_mtime_ns, p.name.casefold(), p.name))
    start = (args.page - 1) * PAGE
    if start >= len(paths):
        raise ValueError("本页没有 GIF 或 WXGF 文件")
    session = Path(tempfile.mkdtemp(prefix="preview-", dir=args.out))
    items, tiles, warnings = {}, [], []
    for n, path in enumerate(paths[start:start + PAGE], start + 1):
        try:
            input_format(path)
            items[str(n)] = {"name": path.name, "sha256": digest(path)}
            tiles.append((n, path))
        except (ValueError, OSError) as exc:
            warnings.append(f"{path.name} · {exc}")
    if not items:
        raise ValueError("本页没有可预览的文件。" + " ".join(warnings))
    contact = session / "preview.gif"
    try:
        sheet(exe, tiles, contact)
    except (ValueError, subprocess.TimeoutExpired) as exc:
        warnings.append(f"预览失败，请按本页文件名选择。{exc}")
        contact = None
    index = session / "selection.json"
    index.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"preview": str(contact) if contact else None, "index": str(index),
            "page": args.page, "pages": (len(paths) + PAGE - 1) // PAGE,
            "items": {k: v["name"] for k, v in items.items()}, "warnings": warnings}


def selection(args):
    root = args.source.resolve(strict=True)
    if root.is_file():
        if args.index or args.pick:
            raise ValueError("单文件直接导出，无需编号")
        input_format(root)
        return [(root, digest(root))]
    if not args.index or not args.pick:
        raise ValueError("目录导出需要之前预览的 --index 和 --pick 编号")
    entries = json.loads(args.index.read_text(encoding="utf-8"))
    selected = []
    for n in dict.fromkeys(args.pick):
        item = entries.get(str(n)) if isinstance(entries, dict) else None
        if not isinstance(item, dict) or not isinstance(item.get("name"), str):
            raise ValueError(f"第 {n} 张不在这次预览中，请核对页码和编号")
        name = item["name"]
        if not name or Path(name).name != name or "/" in name or "\\" in name or ":" in name:
            raise ValueError("清单中的文件名无效")
        path = root / name
        if (path.is_symlink() or not path.is_file() or path.resolve().parent != root or
                path.suffix.lower() not in (".gif", ".wxgf") or digest(path) != item.get("sha256")):
            raise ValueError(f"第 {n} 张已改变或不在该文件夹，请重新预览")
        input_format(path)
        selected.append((path, item["sha256"]))
    return selected


def save_copy(draft, directory, stem):
    for i in range(1, 10001):
        dest = directory / (stem + ("" if i == 1 else f"_{i}") + ".gif")
        try:
            stream = dest.open("xb")
        except FileExistsError:
            continue
        try:
            with stream, draft.open("rb") as fp:
                shutil.copyfileobj(fp, stream)
        except OSError:
            dest.unlink(missing_ok=True)
            raise
        return dest
    raise ValueError("同名文件过多，请选择其他输出目录")


def export(args, exe):
    results = []
    for path, expected in selection(args):
        with tempfile.TemporaryDirectory(prefix=".pick-", dir=args.out) as tmp:
            source = Path(tmp) / "source"
            shutil.copyfile(path, source)
            if digest(source) != expected:
                raise ValueError("源文件在处理期间发生变化，请重新预览")
            if input_format(source) == "gif":
                draft = source
                info = trim_export(draft, exe, args.crop)
            else:
                info = plan_crop(exe, source, args.crop)
                vf = ("crop=" + info["crop"] + ":exact=1,") if "crop" in info else ""
                draft = Path(tmp) / "converted.gif"
                ffmpeg_run(exe, input_args(source) + ["-vf", vf + PALETTE], draft)
            output = save_copy(draft, args.out, path.stem)
            results.append({"source": path.name, "file": str(output), **info})
    return {"files": results}


def main():
    parser = argparse.ArgumentParser(description="在聊天里预览和挑选本地微信动图")
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("preview", "export"):
        cmd = commands.add_parser(action)
        cmd.add_argument("source", type=Path)
        cmd.add_argument("--out", type=Path, required=True)
        if action == "preview":
            cmd.add_argument("--page", type=int, default=1)
        else:
            cmd.add_argument("--index", type=Path)
            cmd.add_argument("--pick", nargs="+", type=int)
            cmd.add_argument("--crop", type=crop_option, default="auto")
    args = parser.parse_args()
    exe = shutil.which(os.environ.get("FFMPEG") or "ffmpeg")
    if not exe:
        parser.error("请安装 FFmpeg 并加入 PATH，或设置 FFMPEG 为程序路径")
    try:
        args.out = args.out.resolve()
        args.out.mkdir(parents=True, exist_ok=True)
        data = (preview if args.action == "preview" else export)(args, exe)
        print(json.dumps(data, ensure_ascii=False))
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
