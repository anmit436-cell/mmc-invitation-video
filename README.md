# MISHRA MILK CENTER — Shareable HTML Invitation & QR Code

Permanent, ₹0 public interactive HTML invitation hosted on **GitHub Pages** for `anmit436-cell`:

- **Repository:** `https://github.com/anmit436-cell/mmc-invitation-video`
- **Public Invitation Link (once deployed):** `https://anmit436-cell.github.io/mmc-invitation-video/`

---

## 1. How the Invitation Works

No external video file is needed — the entire invitation is the interactive HTML experience in `index.html`:
1. Guests choose **English** or **हिंदी (Hindi)** on the welcome pop-up.
2. Tapping the envelope shakes it for 3 seconds, pops it open, spins 360°, unties the ribbon, and launches fireworks while the invitation card opens full-screen.
3. Guests can tap **WE ARE COMING** (opens WhatsApp with `"Thank you for invitation, we are happy to come"`) or **FIND OUR SHOP** (opens Google Maps for `G-6 VACANZA BAZZAR PANDESRA SURAT GUJARAT`).

---

## 2. How to Edit Event Details or Update the HTML Later

### Method A: Using GitHub Website
1. Open `https://github.com/anmit436-cell/mmc-invitation-video/blob/main/index.html`.
2. Click the pencil (**Edit this file**) icon, update `CONFIG` (e.g., `eventDate`, `eventTime`, `whatsapp`), and click **Commit changes**.
3. GitHub Pages automatically updates `https://anmit436-cell.github.io/mmc-invitation-video/` within ~1–2 minutes.
4. All existing QR codes and printed posters continue working with zero changes.

### Method B: Using Git on Your Computer
```powershell
git add index.html
git commit -m "Update invitation details"
git push origin main
```

---

## 3. Generating Verified QR Codes & Printable Poster

After the site is live on GitHub Pages, run:

```powershell
python tools/generate_qr_and_poster.py
```

This verifies `https://anmit436-cell.github.io/mmc-invitation-video/` returns HTTP 200, then outputs:
- `dist/mmc-qr-code.png` (2048×2048px, black on white, Level H error correction)
- `dist/mmc-qr-code.svg` (crisp vector SVG)
- `dist/mmc-invitation-poster.png` (300 DPI A4 printable poster)
- `dist/mmc-invitation-poster.pdf` (A4 printable PDF via Chrome headless)
