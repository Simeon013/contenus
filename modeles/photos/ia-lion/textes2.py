import torch
from diffusers import Flux2KleinPipeline as P
T={"oiseau":"photo animalière en gros plan d'une aigrette blanche, de profil, tournée vers la gauche, bec noir, œil jaune, eau sombre et verte derrière, lumière du soleil","rue":"photo prise au téléphone d'une rue de quartier inondée après la pluie, une voiture bloquée dans l'eau, maisons basses, ciel gris, personne","maison":"photo prise au téléphone d'une maison blanche à un étage avec une cour et un portail noir, un manguier devant, ciel bleu, fin d'après-midi","vide":""}
p=P.from_pretrained("black-forest-labs/FLUX.2-klein-base-4B",transformer=None,vae=None,torch_dtype=torch.bfloat16)
with torch.no_grad(): torch.save({k:p.encode_prompt(t)[0].clone() for k,t in T.items()},"emb2.pt")
print("ok")
