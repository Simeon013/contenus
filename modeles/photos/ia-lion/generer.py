import sys,time,json,torch,numpy as np
from diffusers import StableDiffusionPipeline, EulerDiscreteScheduler
from PIL import Image
M="Lykon/dreamshaper-8"
torch.set_num_threads(4)
t=time.time()
p=StableDiffusionPipeline.from_pretrained(M,torch_dtype=torch.float32,variant="fp16",safety_checker=None,requires_safety_checker=False)
p.scheduler=EulerDiscreteScheduler.from_config(p.scheduler.config)
p.set_progress_bar_config(disable=True); print("charge",time.time()-t,flush=True)
def jet(nom,texte,graine,pas,garde=False,neg="text, watermark, person, people, deformed, blurry, low quality",cfg=7.0):
    t=time.time(); L=[]
    def cb(pi,i,ts,kw):
        if garde: L.append(kw["latents"].clone())
        return kw
    g=torch.Generator().manual_seed(graine)
    dep=torch.randn((1,4,64,64),generator=g)
    im=p(texte,negative_prompt=neg,latents=dep.clone(),num_inference_steps=pas,guidance_scale=cfg,callback_on_step_end=cb).images[0]
    im.save(f"{nom}.png"); print(nom,round(time.time()-t),"s",flush=True)
    if garde: torch.save(dict(dep=dep,L=L,sig=p.scheduler.sigmas,ts=p.scheduler.timesteps),f"{nom}.pt")
if __name__=="__main__":
    T=json.load(open(sys.argv[1]))
    for a in T: jet(**a)
