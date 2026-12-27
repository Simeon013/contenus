import torch,gc
from transformers import AutoTokenizer
from diffusers import Flux2KleinPipeline as P
T={"lion":"un lion en lunettes de soleil, sur la plage","elephant":"un éléphant en lunettes de soleil, sur la plage","bus":"un bus rouge, sur la plage","tigre":"un chat en lunettes de soleil, sur la plage","photo":"une photo d'un oiseau blanc","vide":""}
M="black-forest-labs/FLUX.2-klein-base-4B"
p=P.from_pretrained(M,transformer=None,vae=None,torch_dtype=torch.bfloat16)
with torch.no_grad(): torch.save({k:p.encode_prompt(t)[0].clone() for k,t in T.items()},"emb.pt")
print("ok")
