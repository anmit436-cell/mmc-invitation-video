"""Generate verified live-URL QR codes (PNG + SVG) and printable A4 poster for Mishra Milk Center."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

LIVE_URL = "https://anmit436-cell.github.io/mmc-invitation-video/"


def verify_live_url(url: str) -> tuple[bool, str]:
    """Confirm the published GitHub Pages site responds with HTTP 200."""
    req = urllib.request.Request(url, method="GET", headers={"User-Agent": "MMC-Verifier/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            status = getattr(resp, "status", resp.getcode())
            body = resp.read().decode("utf-8", errors="ignore")
            if status == 200 and "MISHRA MILK CENTER" in body.upper():
                return True, f"HTTP {status} OK (verified MISHRA MILK CENTER page)"
            return False, f"Unexpected response: HTTP {status}"
    except urllib.error.HTTPError as exc:
        return False, f"HTTP {exc.code}: {exc.reason}"
    except Exception as exc:
        return False, str(exc)


def load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def build_qr_assets(url: str, dist_dir: Path) -> tuple[Path, Path]:
    try:
        import qrcode
        import qrcode.image.svg
    except ImportError as exc:
        raise RuntimeError(
            "The 'qrcode' package is required. Install with: python -m pip install qrcode"
        ) from exc

    # High error correction (30%), black modules on pure white, >= 6-module quiet zone
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=40,
        border=6,
    )
    qr.add_data(url)
    qr.make(fit=True)

    png_img = qr.make_image(fill_color="#000000", back_color="#FFFFFF").convert("RGB")
    png_img = png_img.resize((2048, 2048), Image.Resampling.NEAREST)
    png_path = dist_dir / "mmc-qr-code.png"
    png_img.save(png_path, format="PNG", dpi=(300, 300))

    svg_factory = qrcode.image.svg.SvgPathImage
    svg_qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=20,
        border=6,
        image_factory=svg_factory,
    )
    svg_qr.add_data(url)
    svg_qr.make(fit=True)
    svg_img = svg_qr.make_image(attrib={"fill": "#000000"})
    svg_path = dist_dir / "mmc-qr-code.svg"
    svg_bytes = svg_img.to_string(encoding="unicode")
    # Ensure explicit solid white background behind black modules
    svg_bytes = svg_bytes.replace(
        "<path ",
        '<rect width="100%" height="100%" fill="#FFFFFF"/><path ',
        1,
    )
    svg_path.write_text(svg_bytes, encoding="utf-8")
    return png_path, svg_path


def build_poster_png(root_dir: Path, qr_png: Path, dist_dir: Path, url: str) -> Path:
    # A4 at 300 DPI: 2480 x 3508 px
    w, h = 2480, 3508
    poster = Image.new("RGB", (w, h), "#fbf8f3")
    draw = ImageDraw.Draw(poster)

    # Subtle champagne-gold double border
    draw.rectangle([118, 118, w - 118, h - 118], outline="#b98f45", width=6)
    draw.rectangle([146, 146, w - 146, h - 146], outline="#e8d3a0", width=3)
    draw.rectangle([182, 182, w - 182, h - 182], outline="#dec89a", width=2)

    # Logo
    logo_path = root_dir / "assets" / "logo.jpg"
    y_cursor = 260
    if logo_path.exists():
        logo = Image.open(logo_path).convert("RGB")
        target_h = 390
        ratio = target_h / logo.height
        logo = logo.resize((int(logo.width * ratio), target_h), Image.Resampling.LANCZOS)
        lx, ly = (w - logo.width) // 2, y_cursor
        bg_crop = poster.crop((lx, ly, lx + logo.width, ly + logo.height))
        poster.paste(ImageChops.multiply(bg_crop, logo), (lx, ly))
        y_cursor += target_h + 75

    serif_bold = load_font(
        [
            r"C:\Windows\Fonts\georgiab.ttf",
            r"C:\Windows\Fonts\timesbd.ttf",
        ],
        118,
    )
    serif_kicker = load_font(
        [
            r"C:\Windows\Fonts\georgiab.ttf",
            r"C:\Windows\Fonts\timesbd.ttf",
        ],
        54,
    )
    serif_italic = load_font(
        [
            r"C:\Windows\Fonts\georgiai.ttf",
            r"C:\Windows\Fonts\timesi.ttf",
        ],
        86,
    )
    serif_small = load_font(
        [
            r"C:\Windows\Fonts\georgia.ttf",
            r"C:\Windows\Fonts\times.ttf",
        ],
        42,
    )

    def draw_centered(text: str, y: int, font: ImageFont.ImageFont, fill: str) -> int:
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        draw.text(((w - tw) // 2, y), text, font=font, fill=fill)
        return y + th

    y_cursor = draw_centered("MISHRA MILK CENTER", y_cursor, serif_bold, "#2b2218") + 65

    # Ornamental divider
    div_w = 720
    draw.line([(w - div_w) // 2, y_cursor, (w + div_w) // 2, y_cursor], fill="#b98f45", width=3)
    draw.polygon(
        [(w // 2, y_cursor - 14), (w // 2 + 14, y_cursor), (w // 2, y_cursor + 14), (w // 2 - 14, y_cursor)],
        fill="#b98f45",
    )
    y_cursor += 70

    y_cursor = draw_centered("SCAN TO WATCH OUR", y_cursor, serif_kicker, "#b98f45") + 18
    y_cursor = draw_centered("SPECIAL INVITATION", y_cursor, serif_kicker, "#b98f45") + 48
    y_cursor = draw_centered("A Special Celebration Awaits", y_cursor, serif_italic, "#6d5b45") + 95

    # Large white QR frame with gold border
    qr_size = 1320
    pad = 86
    box_left = (w - (qr_size + pad * 2)) // 2
    box_top = y_cursor
    box_right = box_left + qr_size + pad * 2
    box_bottom = box_top + qr_size + pad * 2
    draw.rectangle([box_left, box_top, box_right, box_bottom], fill="#ffffff", outline="#b98f45", width=5)

    qr_img = Image.open(qr_png).convert("RGB").resize((qr_size, qr_size), Image.Resampling.NEAREST)
    poster.paste(qr_img, (box_left + pad, box_top + pad))

    footer_y = box_bottom + 95
    footer_y = draw_centered("OPEN PHONE CAMERA & POINT AT QR CODE", footer_y, serif_small, "#2b2218") + 24
    draw_centered(url, footer_y, serif_small, "#6d5b45")

    poster_png = dist_dir / "mmc-invitation-poster.png"
    poster.save(poster_png, format="PNG", dpi=(300, 300))
    return poster_png


def build_poster_pdf(root_dir: Path, dist_dir: Path) -> Path | None:
    chrome = shutil.which("chrome") or r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if not Path(chrome).exists():
        return None
    pdf_path = dist_dir / "mmc-invitation-poster.pdf"
    poster_uri = (root_dir / "poster.html").resolve().as_uri()
    cmd = [
        str(chrome),
        "--headless=new",
        "--disable-gpu",
        f"--print-to-pdf={pdf_path}",
        "--no-pdf-header-footer",
        poster_uri,
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return pdf_path if pdf_path.exists() else None


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate verified QR codes and printable poster.")
    parser.add_argument("--url", default=LIVE_URL, help="Live public GitHub Pages URL")
    args = parser.parse_args()

    ok, detail = verify_live_url(args.url)
    if not ok:
        print(f"ERROR: Live site is not verified yet ({args.url}) -> {detail}", file=sys.stderr)
        print("Deploy to GitHub Pages first so the QR code only points to a verified live URL.", file=sys.stderr)
        return 2

    root_dir = Path(__file__).resolve().parent.parent
    dist_dir = root_dir / "dist"
    dist_dir.mkdir(parents=True, exist_ok=True)

    qr_png, qr_svg = build_qr_assets(args.url, dist_dir)
    poster_png = build_poster_png(root_dir, qr_png, dist_dir, args.url)
    poster_pdf = build_poster_pdf(root_dir, dist_dir)

    print(f"Verified URL : {args.url} ({detail})")
    print(f"QR PNG       : {qr_png}")
    print(f"QR SVG       : {qr_svg}")
    print(f"Poster PNG   : {poster_png}")
    if poster_pdf:
        print(f"Poster PDF   : {poster_pdf}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
