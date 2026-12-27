import torch,time,json,sys,numpy as np
from diffusers import Flux2KleinPipeline as P
from PIL import Image
M="black-forest-labs/FLUX.2-klein-base-4B"; torch.set_num_threads(4)
p=P.from_pretrained(M,text_encoder=None,tokenizer=None,torch_dtype=torch.bfloat16); p.set_progress_bar_config(disable=True); p.vae.to(torch.float32)
E=torch.load("emb.pt")
def dec(z,n):
    """z : (1, n², 128), les latents du modèle -> image"""
    with torch.no_grad():
        x=z.float().transpose(1,2).reshape(1,128,n,n); m=p.vae.bn.running_mean.view(1,-1,1,1).float(); s=torch.sqrt(p.vae.bn.running_var.view(1,-1,1,1).float()+p.vae.config.batch_norm_eps)
        y=p.vae.decode(p._unpatchify_latents(x*s+m),return_dict=False)[0]
    return Image.fromarray(((y[0].permute(1,2,0).clamp(-1,1)+1)*127.5).byte().numpy())
def depart(g,n): return torch.randn((1,128,n,n),generator=torch.Generator().manual_seed(g))
def jet(nom,texte,graine,pas,cote=512,garde=False,cfg=4.0):
    t=time.time(); n=cote//16; L=[]
    def cb(pi,i,ts,kw):
        if garde: L.append(kw["latents"].clone().float())
        return kw
    d=depart(graine,n)
    z=p(prompt_embeds=E[texte],negative_prompt_embeds=E["vide"],height=cote,width=cote,latents=d.to(torch.bfloat16),num_inference_steps=pas,guidance_scale=cfg,callback_on_step_end=cb,output_type="latent").images
    with torch.no_grad(): y=p.vae.decode(z.float(),return_dict=False)[0]
    im=Image.fromarray(((y[0].permute(1,2,0).clamp(-1,1)+1)*127.5).byte().numpy()); im.save(nom+".png"); print(nom,round(time.time()-t),"s",flush=True)
    if garde: torch.save(dict(dep=d.flatten(2).transpose(1,2),L=L,sig=p.scheduler.sigmas),nom+".pt")
if __name__=="__main__":
    for a in json.load(open(sys.argv[1])): jet(**a)
    print("FINI")
