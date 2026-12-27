from generer import *
L="a lion wearing sunglasses, relaxing on a tropical beach, palm trees, sunny, detailed photograph"
jet("lion",L,6,30,garde=True)
def dec(x):
    with torch.no_grad(): y=p.vae.decode(x/p.vae.config.scaling_factor).sample
    return Image.fromarray(((y[0].permute(1,2,0).clamp(-1,1)+1)*127.5).byte().numpy())
d=torch.load("lion.pt"); s=d["sig"]
dec(d["dep"]).save("lion-00.png")
for i,x in enumerate(d["L"]): dec(x/(s[i+1]**2+1)**.5).save(f"lion-{i+1:02d}.png")
print("decode",flush=True)
# l'exercice : la vraie photo, bruitée, puis nettoyée en une fois par le modèle
from diffusers import DDPMScheduler
sch=DDPMScheduler.from_config(p.scheduler.config)
ph=Image.open("../aigrette-nasa-2019.jpg").convert("RGB"); w=1500
ph=ph.crop((1000,250,2500+0,1750)).resize((512,512),Image.LANCZOS); ph.save("aig.png")
x=torch.tensor(np.asarray(ph)/127.5-1,dtype=torch.float32).permute(2,0,1)[None]
with torch.no_grad(): z=p.vae.encode(x).latent_dist.mean*p.vae.config.scaling_factor
eps=torch.randn(z.shape,generator=torch.Generator().manual_seed(11))
emb=p.encode_prompt("a photograph of a white bird",  "cpu",1,False)[0]
for t in (60,150,260,380,520,680,850,999):
    tt=torch.tensor([t]); xt=sch.add_noise(z,eps,tt); dec(xt).save(f"aig-b{t:03d}.png")
    if t in (150,260,380,520):
        with torch.no_grad(): e=p.unet(xt,tt,encoder_hidden_states=emb).sample
        a=sch.alphas_cumprod[t]; dec((xt-(1-a)**.5*e)/a**.5).save(f"aig-n{t:03d}.png")
print("exercice",flush=True)
for g in (7,8,9,10): jet(f"autre{g}",L,g,16)
jet("mot1","an elephant wearing sunglasses, relaxing on a tropical beach, palm trees, sunny, detailed photograph",6,16)
jet("mot2","a red vintage bus parked on a tropical beach, palm trees, sunny, detailed photograph",6,16)
jet("mot3","a robot reading a book on a snowy mountain, detailed photograph",6,16)
print("FINI",flush=True)
