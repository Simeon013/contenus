from gen import *
import os
N=40; C=640
def suite(nom,texte,graine,pas):
    jet(nom,texte,graine,pas,C,garde=True); d=torch.load(nom+".pt")
    dec(d["dep"],N).save(f"{nom}-00.png")
    for i,x in enumerate(d["L"]): dec(x,N).save(f"{nom}-{i+1:02d}.png")
suite("lion","lion",2,30); print("lion decode",flush=True)
# l'exercice, sur la vraie photo : bruitée comme le fait cette famille (x = (1-s) photo + s grains), puis nettoyée en une fois
ph=Image.open("../aigrette-nasa-2019.jpg").convert("RGB").crop((1000,250,2500,1750)).resize((C,C),Image.LANCZOS); ph.save("aig.png")
x=torch.tensor(np.asarray(ph)/127.5-1,dtype=torch.float32).permute(2,0,1)[None]
with torch.no_grad():
    z=p._patchify_latents(p.vae.encode(x).latent_dist.mode()); m=p.vae.bn.running_mean.view(1,-1,1,1).float(); s=torch.sqrt(p.vae.bn.running_var.view(1,-1,1,1).float()+p.vae.config.batch_norm_eps)
    z=((z-m)/s).flatten(2).transpose(1,2)
eps=depart(11,N).flatten(2).transpose(1,2)
_,ids=p.prepare_latents(1,32,C,C,torch.bfloat16,torch.device("cpu"),torch.Generator().manual_seed(0),None)
txt=p._prepare_text_ids(E["photo"])
for k in (0,15,30,45,60,72,84,92,100):
    a=k/100; xt=(1-a)*z+a*eps; dec(xt,N).save(f"aig-b{k:03d}.png")
    if k in (45,60,72):
        with torch.no_grad(): v=p.transformer(hidden_states=xt.to(torch.bfloat16),timestep=torch.tensor([a],dtype=torch.bfloat16),guidance=None,encoder_hidden_states=E["photo"],txt_ids=txt,img_ids=ids,return_dict=False)[0].float()
        dec(xt-a*v,N).save(f"aig-n{k:03d}.png")
print("exercice",flush=True)
jet("elephant","elephant",2,18,C)
for nom,g in (("e1",1),("e3",3),("e4",4)): jet(nom,"lion",g,12)      # les trois autres lions, en 512
print("FINI",flush=True)
