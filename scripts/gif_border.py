"""Detect stable padding before GIF encoding or verify a lossless crop of an existing GIF."""
import argparse
from pathlib import Path
import re
import struct
import subprocess
import tempfile


def input_format(path):
    with Path(path).open("rb") as src:
        magic = src.read(6)
    if magic in (b"GIF89a", b"GIF87a"):
        return "gif"
    if magic.startswith(b"wxgf"):
        return "hevc"
    raise ValueError("仅支持 GIF 和 FFmpeg 可直接读取的 WXGF")


def crop_option(value):
    if value in ("auto", "off") or re.fullmatch(r"[1-9]\d{0,4}:[1-9]\d{0,4}:\d{1,5}:\d{1,5}", value):
        return value
    raise argparse.ArgumentTypeError("裁边参数请填 auto、off 或 宽:高:左:上")


def _run(ffmpeg, src, *opts):
    cmd = [ffmpeg, "-nostdin", "-v", "error", "-xerror", "-filter_threads", "1",
           "-protocol_whitelist", "file,pipe", "-f", "gif", "-i", str(src), "-map", "0:v:0", *opts]
    proc = subprocess.run(cmd, capture_output=True, timeout=180)
    if proc.returncode:
        msg = proc.stderr.decode("utf-8", "replace").strip().splitlines()
        raise ValueError(msg[-1][:200] if msg else "FFmpeg 转换失败")
    return proc.stdout


def _header(path):
    with path.open("rb") as stream:
        header = stream.read(65536)
    if len(header) < 13 or header[:6] not in (b"GIF87a", b"GIF89a"):
        raise ValueError("文件头不是 GIF")
    canvas = struct.unpack_from("<HH", header, 6)
    loop = re.search(rb"\x21\xff\x0b(?:NETSCAPE2\.0|ANIMEXTS1\.0)\x03\x01(..)\x00", header, re.S)
    return canvas, int.from_bytes(loop[1], "little") if loop else -1


def _detect(ffmpeg, path):
    # Look at every frame separately. bbox also catches small details that
    # cropdetect's row/column averages can miss, e.g. a moving subtitle.
    probe = ("format=gray,cropdetect=limit=12:round=2:skip=0:reset=1,"
             "bbox=min_val=32,metadata=mode=print:file=-,showinfo=checksum=0")
    proc = subprocess.run([ffmpeg, "-nostdin", "-nostats", "-v", "info", "-filter_threads", "1",
                           "-protocol_whitelist", "file,pipe", "-f", input_format(path), "-i", str(path), "-map", "0:v:0", "-vf", probe, "-f", "null", "-"],
                          capture_output=True, timeout=180)
    sizes = re.findall(rb"Parsed_showinfo[^\n]*\bs:(\d+)x(\d+)\b", proc.stderr)
    blocks = proc.stdout.decode("ascii", "ignore").split("frame:")[1:]
    if proc.returncode or len(set(sizes)) != 1 or len(blocks) != len(sizes):
        raise ValueError("FFmpeg 未能稳定读取全片尺寸和边界")
    canvas = tuple(map(int, sizes[0]))
    width, height = canvas
    boxes = []
    for block in blocks:
        values = dict(re.findall(r"lavfi\.(\w+\.\w+)=(-?\d+)", block))
        def rect(name):
            return tuple(int(values[name + "." + k]) for k in ("x1", "y1", "x2", "y2"))
        try:
            left, top, right, bottom = rect("cropdetect")
            ax, ay, bx, by = rect("bbox")
        except KeyError:
            return canvas, None, len(blocks)
        boxes.append((min(left, ax), min(top, ay), max(right, bx), max(bottom, by)))
    # Never trim into the union of all observed content. Only remove opposite
    # borders when they are stationary, near-symmetric and at least 4px wide.
    def margin(axis, size):
        before = [b[axis] for b in boxes]
        after = [size - 1 - b[axis + 2] for b in boxes]
        edges = before + after
        pad = min(edges)
        if pad < 4 or max(edges) - pad > 2 or size - 2 * pad < 16:
            return 0
        return pad
    x, y = margin(0, width), margin(1, height)
    rect = (width - x * 2, height - y * 2, x, y) if x or y else None
    return canvas, rect, len(blocks)


def plan_crop(ffmpeg, path, option):
    """Decide on a single rectangle for the entire animation before quantization."""
    if option == "off":
        return {"status": "off"}
    try:
        canvas, rect, count = _detect(ffmpeg, path)
        if option != "auto":
            rect = tuple(map(int, option.split(":")))
        if not rect:
            return {"status": "unchanged", "canvas": canvas}
        w, h, x, y = rect
        if min(w, h) < 1 or min(x, y) < 0 or w + x > canvas[0] or h + y > canvas[1]:
            raise ValueError("裁边矩形超出画布")
        return {"status": "cropped", "canvas": canvas, "crop": "%d:%d:%d:%d" % rect, "frames": count}
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        return {"status": "failed", "note": "裁边检测失败，保留原图。%s" % exc}


def _frames(ffmpeg, path, vf):
    # FFmpeg emits one row per decoded RGBA frame (time in hundredths,
    # duration, size, checksum). Comparison covers changes to the last delay.
    data = _run(ffmpeg, path, "-vf", vf + ",format=rgba", "-fps_mode", "passthrough",
                "-enc_time_base", "1/100", "-f", "framehash", "-")
    rows = [row.split(b",") for row in data.splitlines() if row.startswith(b"0,")]
    if not rows:
        raise ValueError("GIF 没有可读帧")
    return rows


def trim_export(path, ffmpeg, option="auto"):
    """Process only a newly created file. An error keeps the original bytes."""
    if option == "off":
        return {"status": "off"}
    if not ffmpeg:
        return {"status": "unavailable", "note": "缺少 FFmpeg，保留原图"}
    path = Path(path)
    try:
        canvas, loops = _header(path)
        info = plan_crop(ffmpeg, path, option)
        if "crop" not in info:
            return info
        spec = info["crop"]
        w, h = map(int, spec.split(":")[:2])
        vf = "crop=" + spec + ":exact=1"
        frames = _frames(ffmpeg, path, vf)
        delay = int(frames[-1][3])
        if not 0 <= delay <= 65535:
            raise ValueError("末帧时长超出 GIF 范围")
        with tempfile.TemporaryDirectory(prefix=".gif-trim-", dir=path.parent) as tmp:
            dest = Path(tmp) / "trim.gif"
            # Global palette first. Try per-frame palettes for changing colors.
            for palette, use in [("palettegen", "paletteuse"),
                                 ("palettegen=stats_mode=single:reserve_transparent=0", "paletteuse=new=1")]:
                filters = vf + ",split[a][b];[a]" + palette + "[p];[b][p]" + use
                _run(ffmpeg, path, "-y", "-vf", filters, "-fps_mode", "passthrough",
                     "-enc_time_base", "1/100", "-loop", str(loops), "-final_delay", str(delay), str(dest))
                if _header(dest) == ((w, h), loops) and _frames(ffmpeg, dest, "null") == frames:
                    dest.replace(path)
                    return {"status": "cropped", "canvas": canvas, "crop": spec, "frames": len(frames)}
        raise ValueError("裁后像素、帧时长或循环次数不一致")
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        return {"status": "failed", "note": "裁边失败，已保留完整 GIF。%s" % exc}
