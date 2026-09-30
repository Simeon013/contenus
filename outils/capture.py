"""Capture d'écran d'une page web, pour commenter une actu ou un outil (avec la source en crédit).

    python outils/capture.py https://blog.google/technology/ai/ captures/google.png [--mobile]

Dans une session cloud, le trafic passe par un proxy qui présente son propre certificat :
Chromium doit faire confiance à ce certificat-là (et à lui seul), sinon toute page échoue.
Seuls les sites autorisés dans l'environnement répondent ; certaines images d'une page
peuvent manquer si elles viennent d'un autre domaine. Les sites protégés contre les robots
(openai.com par exemple) renvoient une page de vérification : la capture est refusée.
"""

import asyncio
import base64
import hashlib
import os
import subprocess
import sys
from pathlib import Path

CA = Path("/root/.ccr/agent-proxy-ca.crt")


def options_proxy():
    proxy = os.environ.get("HTTPS_PROXY")
    if not proxy or not CA.exists():
        return {}, []
    cle = subprocess.run(["openssl", "x509", "-in", str(CA), "-pubkey", "-noout"], capture_output=True, check=True).stdout
    der = subprocess.run(["openssl", "pkey", "-pubin", "-outform", "der"], input=cle, capture_output=True, check=True).stdout
    empreinte = base64.b64encode(hashlib.sha256(der).digest()).decode()
    return {"proxy": {"server": proxy}}, [f"--ignore-certificate-errors-spki-list={empreinte}"]


async def capturer(url, sortie, mobile=False):
    from playwright.async_api import async_playwright
    lancement, args = options_proxy()
    chrome = "/opt/pw-browsers/chromium"
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=chrome if Path(chrome).exists() else None, args=args, **lancement)
        taille = {"width": 390, "height": 844} if mobile else {"width": 1280, "height": 800}
        page = await b.new_page(viewport=taille, device_scale_factor=3 if mobile else 2)
        await page.goto(url, timeout=45000, wait_until="domcontentloaded")
        await page.wait_for_timeout(4000)
        titre = await page.title()
        if titre.startswith("Just a moment") or "captcha" in titre.lower():
            raise SystemExit(f"{url} : page de vérification anti-robots, pas de capture")
        Path(sortie).parent.mkdir(parents=True, exist_ok=True)
        await page.screenshot(path=sortie)
        await b.close()
    print(f"{sortie} ← {url} ({titre})")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    asyncio.run(capturer(sys.argv[1], sys.argv[2], "--mobile" in sys.argv))
