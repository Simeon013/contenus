"""La boîte de l'app : range dans le dépôt ce que Siméon a envoyé depuis l'app.

    python outils/boite.py

- les nouvelles idées vont dans idees.md, à la fin de leur section, cochables comme les autres ;
- les demandes (« change ce visuel », « programme cette idée ») vont dans boite/demandes.md,
  que la routine du dimanche (et Claude à chaque passage) lit et traite.
Lit Supabase avec la clé service (fonction boite_a_transmettre, qui marque aussi ce qu'elle rend).

Retour vers l'app : une demande cochée dans boite/demandes.md (« - [x] » faite, « - [-] » pas faite),
avec sa réponse sur la ligne suivante (« → … »), passe à « faite » / « pas faite » dans l'app.
"""

import re
from datetime import datetime
from pathlib import Path

import medias
import posts

ROOT = Path(__file__).resolve().parent.parent


def ranger_idee(texte_md: str, categorie: str, idee: str, note: str | None, date: str) -> str:
    ligne = f"- [ ] {idee.strip()}" + (f" — {note.strip()}" if note else "") + f" *(ajoutée depuis l'app le {date})*"
    sections = list(re.finditer(r"^## (?:\d+\.\s*)?(.+)$", texte_md, flags=re.M))
    for i, s in enumerate(sections):
        if s.group(1).strip().lower() == categorie.strip().lower():
            fin = sections[i + 1].start() if i + 1 < len(sections) else len(texte_md)
            bloc = texte_md[s.end():fin].rstrip()
            return texte_md[:s.end()] + bloc + "\n" + ligne + "\n\n" + texte_md[fin:]
    # catégorie inconnue : une section « Depuis l'app » avant les règles communes
    repere = texte_md.find("\n---\n\n## Règles communes")
    repere = repere if repere >= 0 else len(texte_md)
    return texte_md[:repere] + f"\n## Depuis l'app ({categorie})\n\n{ligne}\n" + texte_md[repere:]


def demandes_traitees(texte_md: str) -> list[tuple[int, str, str]]:
    """(n°, statut, réponse) des demandes cochées dans boite/demandes.md."""
    sortie = []
    for m in re.finditer(r"^- \[([xX-])\] .*?\(n° (\d+)[,)].*$((?:\n[ \t]+.*)*)", texte_md, flags=re.M):
        suite = [l.strip() for l in m.group(3).splitlines() if l.strip().startswith("→")]
        reponse = " ".join(l.lstrip("→").strip() for l in suite)
        sortie.append((int(m.group(2)), "refusee" if m.group(1) == "-" else "faite", reponse))
    return sortie


def main():
    lot = medias.rpc("boite_a_transmettre") or {}
    idees, demandes = lot.get("idees", []), lot.get("demandes", [])
    if idees:
        f = ROOT / "idees.md"
        texte = f.read_text(encoding="utf-8")
        for i in idees:
            date = datetime.fromisoformat(i["cree"]).astimezone(posts.FUSEAU).strftime("%d/%m/%Y")
            texte = ranger_idee(texte, i["categorie"], i["texte"], i.get("note"), date)
        f.write_text(texte, encoding="utf-8")
    if demandes:
        f = ROOT / "boite" / "demandes.md"
        f.parent.mkdir(exist_ok=True)
        entete = ("# Demandes envoyées depuis l'app\n\nÀ traiter par la routine du dimanche (ou par Claude à son "
                  "prochain passage) : appliquer, puis cocher et noter ce qui a été fait.\n\n")
        texte = f.read_text(encoding="utf-8") if f.exists() else entete
        for d in demandes:
            date = datetime.fromisoformat(d["cree"]).astimezone(posts.FUSEAU).strftime("%d/%m/%Y %H:%M")
            cible = f" · post `{d['dossier']}`" if d.get("dossier") else ""
            message = d["message"].strip().replace("\n", "\n  ")
            texte += f"- [ ] **{d['type']}** (n° {d['id']}, {date}{cible}) : {message}\n"
        f.write_text(texte, encoding="utf-8")
    f = ROOT / "boite" / "demandes.md"
    traitees = demandes_traitees(f.read_text(encoding="utf-8")) if f.exists() else []
    for n, statut, reponse in traitees:
        medias.rpc("noter_demande", p_id=n, p_statut=statut, p_reponse=reponse)
    print(f"{len(idees)} idée(s) rangée(s), {len(demandes)} demande(s) transmise(s), {len(traitees)} demande(s) traitée(s) signalée(s)")


if __name__ == "__main__":
    main()
