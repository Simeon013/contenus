"""Exemples de contenus dans la DA du site, un par format : post, carrousel, code,
opinion, stories, miniature et reel vidéo.

    python modeles/exemples.py            # tout
    python modeles/exemples.py reel       # un seul exemple (nom de fonction)

Sortie dans exemples/. La vidéo demande ffmpeg : celui du système, ou
celui de `pip install imageio-ffmpeg`.
"""

import random
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import (
    ASSETS, BLACK, FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, WHITE, Canvas,
)

OUT = ROOT / "exemples"
QE = ASSETS / "quickeat"


# ------------------------------------------------------------ 1. conseil ---
def post_conseil():
    """Visuel unique, 4:5 : un conseil concret, tiré d'un vrai projet."""
    c = Canvas(1080, 1350)
    c.header(70, "CONSEIL UX · 01")
    c.tag((c.m, 170), "conseil")
    y = c.para((c.m, 226), "Un statut, c’est un mot.\nPas juste une couleur.", c.display(70), fill=WHITE, leading=1.12, glitch=True, slice=0)

    y += 50
    half = (c.w - 2 * c.m - 30) / 2
    for i, (label, good) in enumerate([("AVANT", False), ("APRÈS", True)]):
        x = c.m + i * (half + 30)
        c.box(x, y, x + half, y + 360, fill=SURFACE, outline=GREEN if good else LINE)
        c.protect(x, y, x + half, y + 360, pad=6)
        (c.check if good else c.cross)(x + 30, y + 34, 24)
        c.text((x + 70, y + 32), label, c.display(30), GREEN if good else RED)
        yy = y + 110
        if good:
            for text, col in [("En cuisine", (255, 176, 32)), ("Prête", GREEN), ("À encaisser", (120, 170, 255))]:
                c.chip(x + 30, yy, text, color=col, size=22, dot=True)
                yy += 74
        else:
            for col in [(255, 176, 32), GREEN, (120, 170, 255)]:
                c.d.ellipse(c._p(x + 30, yy + 8, x + 66, yy + 44), fill=col)
                c.text((x + 90, yy + 26), "?", c.display(34), FAINT, anchor="lm")
                yy += 74
    y += 410
    y = c.para((c.m, y), "Environ 1 homme sur 12 distingue mal certaines couleurs. Et en plein service, personne n’a le temps de deviner.", c.mono(27), fill=TEXT)
    c.para((c.m, y + 20), "Mets les deux : la couleur pour repérer,\nle mot pour agir.", c.mono(27, 500), fill=GREEN)
    c.tear(640, 16, -24)
    c.tear(1150, 22, 30, color=GREEN, alpha=0.2)
    c.footer(1280, right="enregistre ce post")
    return c.save(OUT / "01-post-conseil.png")


# ---------------------------------------------------------- 2. carrousel ---
def carrousel_client():
    """Carrousel pédagogique pour les clients (pas pour les devs) : 3 slides d'exemple sur 7."""
    total = 7
    pages = []

    c = Canvas(1080, 1350)
    c.header(70, "GUIDE · AVANT DE SE LANCER", f"01/{total:02d}")
    c.tag((c.m, 190), "guide")
    c.glitch_slice((c.m - 4, 250), "5", c.display(260), dx=22, band=(0.5, 0.6), offset=8)
    y = c.para((c.m + 170, 300), "questions à te poser avant de faire développer ton appli", c.display(58), width=c.w - 2 * c.m - 170, fill=WHITE, leading=1.12)
    c.para((c.m, max(y, 560) + 60), "Et qui t’éviteront de payer deux fois le même projet.", c.mono(28), fill=MUTED)
    c.globe(c.w - 60, 1060, 260, spin=20)
    c.tear(980, 22, -30)
    c.tear(1090, 10, 24, color=GREEN, alpha=0.2)
    c.footer(1280, right="glisse", arrow=True)
    pages.append(c.save(OUT / "02-carrousel-01.png"))

    c = Canvas(1080, 1350)
    c.header(70, "GUIDE · AVANT DE SE LANCER", f"02/{total:02d}")
    c.glitch_slice((c.m, 170), "01", c.display(120), fill=VIOLET, dx=16, offset=0)
    y = c.para((c.m, 330), "Qui va l’utiliser, et sur quel téléphone ?", c.display(60), fill=WHITE, leading=1.12, glitch=True)
    y = c.para((c.m, y + 30), "Un serveur debout, pressé, sur une tablette. Un client sur un petit Android en 3G. Ce ne sont pas les mêmes écrans.", c.mono(28), fill=TEXT)
    c.box(c.m, y + 50, c.w - c.m, y + 250, fill=SURFACE)
    c.bar(c.m, y + 50, y + 250)
    c.text((c.m + 36, y + 80), "CE QUE ÇA CHANGE", c.mono(20), FAINT)
    c.para((c.m + 36, y + 124), "La taille des boutons, le poids des images, et parfois le choix entre un site et une appli.", c.mono(27, 500), width=c.w - 2 * c.m - 70, fill=GREEN)
    c.protect(c.m, y + 50, c.w - c.m, y + 250, pad=6)
    c.tear(y + 100, 14, -22)
    c.tear(1120, 24, 28, color=GREEN, alpha=0.18)
    c.footer(1280, right="glisse", arrow=True)
    pages.append(c.save(OUT / "02-carrousel-02.png"))

    c = Canvas(1080, 1350)
    c.header(70, "GUIDE · AVANT DE SE LANCER", f"{total:02d}/{total:02d}")
    c.tag((c.m, 170), "récap")
    y = 250
    for i, q in enumerate([
        "Qui va l’utiliser, et sur quoi ?",
        "Quel problème précis ça règle ?",
        "Qu’est-ce qui doit marcher le jour 1 ?",
        "Qui la fera vivre après la livraison ?",
        "Comment saura-t-on que ça marche ?",
    ], 1):
        c.text((c.m, y), f"0{i}", c.display(40), VIOLET)
        c.para((c.m + 90, y + 4), q, c.mono(30, 500), width=c.w - 2 * c.m - 90, fill=WHITE)
        y += 110
    c.hline(y + 10)
    c.para((c.m, y + 50), "Tu as les réponses ? Écris-moi, on en parle.", c.display(40, 500), fill=GREEN, protect=True)
    c.tear(470, 14, -26)
    c.tear(1100, 26, 30, color=GREEN, alpha=0.18)
    c.footer(1280)
    pages.append(c.save(OUT / "02-carrousel-07.png"))
    return pages


# --------------------------------------------------------------- 3. code ---
def code_astuce():
    """Astuce de code avant / après : le format qui circule chez les devs."""
    c = Canvas(1080, 1350)
    c.header(70, "ASTUCE · TYPESCRIPT")
    c.tag((c.m, 170), "astuce")
    y = c.para((c.m, 226), "Arrête d’écrire tes types d’API à la main.", c.display(64), fill=WHITE, leading=1.12, glitch=True, slice=1)

    y += 36
    c.cross(c.m, y + 4, 22)
    c.text((c.m + 40, y), "À la main : ils mentent dès que l’API change", c.mono(22), RED)
    y = c.code(c.m, y + 50, [
        "type Order = {",
        "  id: string",
        "  status: string   // lequel déjà ?",
        "  total: number",
        "}",
    ], size=24)

    y += 40
    c.check(c.m, y + 2, 22)
    c.text((c.m + 40, y), "Générés depuis le schéma OpenAPI", c.mono(22), GREEN)
    y = c.code(c.m, y + 50, [
        "$ npx openapi-typescript openapi.json -o schema.d.ts",
        "",
        "import type { components } from './schema'",
        "type Order = components['schemas']['Order']",
    ], size=22)
    c.para((c.m, y + 40), "Un champ renommé côté serveur casse la compilation, pas l’écran d’un client.", c.mono(26, 500), fill=TEXT)
    c.tear(600, 14, -24)
    c.tear(1160, 22, 28, color=GREEN, alpha=0.18)
    c.footer(1280, right="partage à ton équipe back")
    return c.save(OUT / "03-code-astuce.png")


# ------------------------------------------------------------ 4. opinion ---
def opinion():
    """Carré 1:1, une phrase forte : fait réagir en commentaires."""
    c = Canvas(1080, 1080)
    c.header(70, "RÉALITÉ TERRAIN")
    c.tag((c.m, 180), "avis")
    f = c.display(60, 500)
    c.text((c.m, 260), "« Ça marche sur mon PC. »", f, MUTED)
    c.strike(c.m - 10, c.m + c.length("« Ça marche sur mon PC. »", f) + 10, 300)
    y = c.para((c.m, 390), "Ça doit marcher sur un petit Android, en 3G, en plein soleil.", c.display(72), fill=WHITE, leading=1.1, glitch=True, slice=1)
    c.tear(345, 12, -24)
    c.tear(870, 24, 30, color=GREEN, alpha=0.18)
    c.para((c.m, y + 40), "C’est là que vivent tes utilisateurs. Teste là-bas d’abord.", c.mono(28), fill=GREEN)
    c.footer(1010, right="d’accord ou pas ?")
    return c.save(OUT / "04-opinion.png")


# ------------------------------------------------------------ 5. stories ---
def story_sondage():
    """Story 9:16 avec une zone réservée au sticker Sondage d'Instagram."""
    c = Canvas(1080, 1920)
    c.header(170, "SONDAGE")
    c.tag((c.m, 330), "question_du_jour", size=34)
    y = c.para((c.m, 400), "Pour ton resto, tu choisirais…", c.display(84), fill=WHITE, leading=1.1, glitch=True, slice=0)
    y += 60
    for i, (label, sub) in enumerate([("Une appli à télécharger", "Store, compte, mises à jour"), ("Un QR code sur la table", "La carte s’ouvre, rien à installer")]):
        yy = y + i * 250
        c.box(c.m, yy, c.w - c.m, yy + 210, fill=SURFACE, outline=GREEN if i else VIOLET)
        c.protect(c.m, yy, c.w - c.m, yy + 210, pad=6)
        c.text((c.m + 40, yy + 40), "A" if i == 0 else "B", c.display(60), GREEN if i else VIOLET)
        c.text((c.m + 130, yy + 52), label, c.display(42, 500), WHITE)
        c.text((c.m + 130, yy + 122), sub, c.mono(26), MUTED)
    y += 540
    c.box(c.m + 80, y, c.w - c.m - 80, y + 230, outline=FAINT, dashed=True)
    c.text((c.w / 2, y + 115), "sticker Sondage ici", c.mono(24), FAINT, anchor="mm")
    c.text((c.w / 2, 1640), "Réponse et explication demain en story.", c.mono(24), MUTED, anchor="mm")
    c.tear(820, 18, -26)
    c.tear(1500, 26, 30, color=GREEN, alpha=0.18)
    return c.save(OUT / "05-story-sondage.png")


def story_coulisses():
    """Story 9:16 « en ce moment sur mon écran » : coulisses d'un projet."""
    c = Canvas(1080, 1920)
    c.header(170, "COULISSES")
    c.tag((c.m, 330), "sur_mon_écran", size=34)
    y = c.para((c.m, 400), "Cette semaine : l’écran de salle des serveurs.", c.display(70), fill=WHITE, leading=1.1, glitch=True, slice=0)
    y = c.shot(QE / "salle-tablette.png", c.m, y + 40, c.w - 2 * c.m, h=720, radius=18)
    c.tear(y - 420, 18, -24)
    c.tear(1420, 22, 30, color=GREEN, alpha=0.18)
    c.para((c.m, y + 40), "Boutons de 52 px : on le tient debout, d’une main, en plein service.", c.mono(28), fill=TEXT)
    c.box(c.m + 80, 1500, c.w - c.m - 80, 1680, outline=FAINT, dashed=True)
    c.text((c.w / 2, 1590), "sticker « Pose-moi ta question »", c.mono(24), FAINT, anchor="mm")
    return c.save(OUT / "06-story-coulisses.png")


# ---------------------------------------------------------- 6. miniature ---
def miniature():
    """Miniature 16:9 pour YouTube ou une vidéo LinkedIn."""
    c = Canvas(1280, 720, margin=64)
    c.globe(1040, 360, 330, spin=-8)
    c.shot(QE / "client-suivi.png", 860, 110, 250, h=500, radius=22)
    c.tear(250, 24, -34)
    c.tag((c.m, 90), "build_in_public", size=30)
    c.glitch((c.m, 150), "J’ai codé", c.display(110), offset=6)
    c.glitch((c.m, 270), "le suivi de", c.display(110), offset=6)
    c.glitch_slice((c.m, 390), "commande", c.display(110), fill=GREEN, dx=18, offset=6, color=WHITE)
    c.tear(520, 12, 26, color=GREEN, alpha=0.2)
    c.chip(c.m, 560, "Next.js · FastAPI · temps réel", size=24, dot=True)
    return c.save(OUT / "07-miniature.png")


# --------------------------------------------------------------- 7. reel ---
FPS = 30
SCRAMBLE = "!<>-_\\/[]{}=+*^?#01"


def scramble(text, p, seed):
    """Le texte se révèle comme les titres du site (data-scramble)."""
    rnd = random.Random(seed)
    n = int(len(text) * min(1, p))
    return text[:n] + "".join(" " if ch == " " else rnd.choice(SCRAMBLE) for ch in text[n:])


def reel_frame(t, total):
    c = Canvas(1080, 1920, s=1)
    c.d.rectangle([0, 0, int(1080 * t / total), 8], fill=GREEN)  # barre de progression
    c.text((c.m, 190), "</SD>", c.mono(26), GREEN)
    c.text((c.w - c.m, 190), "3 RÉFLEXES MOBILE", c.mono(24), MUTED, anchor="ra")
    f = c.display(96)
    cues = [0, 2.6, 5.4, 8.8, total]
    scene = max(i for i, v in enumerate(cues) if t >= v)
    local = t - cues[scene]
    frame = int(t * FPS)

    if scene == 0:
        c.tag((c.m, 640), "réalité_terrain", size=40)
        c.para((c.m, 720), scramble("Ton appli marche sur ton PC.", local / 0.7, frame), f, fill=WHITE, leading=1.1, glitch=True)
    elif scene == 1:
        c.para((c.m, 640), scramble("Et sur un petit Android, en 3G, en plein soleil ?", local / 0.8, frame), f, fill=WHITE, leading=1.1, glitch=True)
    elif scene == 2:
        c.tag((c.m, 520), "3_réflexes", size=40)
        items = ["Images en WebP, à la bonne taille", "Zones tactiles de 44 px minimum", "Un contraste lisible au soleil"]
        y = 620
        for i, item in enumerate(items):
            if local >= i * 0.9:
                c.text((c.m, y), f"0{i + 1}", c.display(80), VIOLET)
                y2 = c.para((c.m + 130, y + 10), scramble(item, (local - i * 0.9) / 0.5, frame + i), c.display(58, 500), width=c.w - 2 * c.m - 130, fill=WHITE, leading=1.15)
                y = max(y2, y + 110) + 60
    else:
        c.globe(540, 760, 360, spin=-8 + local * 12)
        c.glitch((c.w / 2, 1240), "Siméon Daouda", c.display(80), anchor="ma")
        c.text((c.w / 2, 1350), "Mercenaire du développement", c.display(46, 500), GREEN, anchor="ma")
        c.text((c.w / 2, 1450), "Abonne-toi pour la suite", c.mono(32), MUTED, anchor="ma")

    # Déchirures aux changements de scène.
    for cue in cues[1:-1]:
        if 0 <= t - cue < 0.2 or 0 <= cue - t < 0.07:
            rnd = random.Random(frame)
            c.protected.clear()  # transition de 0,2 s : le glitch peut tout traverser
            for _ in range(4):
                c.tear(rnd.randint(300, 1600), rnd.randint(10, 60), rnd.randint(-60, 60), color=rnd.choice([VIOLET, GREEN]), alpha=0.3)
    return c.render()


def reel():
    """Reel / TikTok / Short 9:16 de 10 s, sans voix : le texte porte le message."""
    total = 10.4
    try:
        import imageio_ffmpeg
        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        print("reel : ffmpeg introuvable, vidéo sautée")
        return
    out = OUT / "08-reel.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.Popen(
        [ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart", str(out)],
        stdin=subprocess.PIPE,
    )
    for i in range(int(total * FPS)):
        proc.stdin.write(reel_frame(i / FPS, total).tobytes())
    proc.stdin.close()
    proc.wait()
    reel_frame(1.5, total).save(OUT / "08-reel-couverture.png", optimize=True)


EXAMPLES = [post_conseil, carrousel_client, code_astuce, opinion, story_sondage, story_coulisses, miniature, reel]

if __name__ == "__main__":
    wanted = set(sys.argv[1:])
    for fn in EXAMPLES:
        if not wanted or fn.__name__ in wanted:
            fn()
            print(f"ok  {fn.__name__}")
