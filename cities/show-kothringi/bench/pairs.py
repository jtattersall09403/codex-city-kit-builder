# the study and our own picture side by side
import sys
from PIL import Image

M={'hill-outside':'hill-1','hill-house':'hill-5','deep-mouth':'deep-1','chime-gallery':'deep-7','cairn-hall':'deep-8','pool-outside':'pool-1','relic-smith':'pool-5','wet-cellar':'pool-6','guest-house':'pool-7','rope-weaver':'pool-8','swords':'knights-2','barracks':'knights-5','captains-tomb':'knights-6','seam-street':'seam-1','founder-house':'seam-5','mine':'seam-6'}
import os; D='cities/show-kothringi/progress/pairs'; os.makedirs(D,exist_ok=True)
W=sys.argv[1:]
for k,v in M.items():
    if W and k not in W: continue
    a=Image.open(f'docs/identities/kothringi/studies/{k}.jpg').convert('RGB').resize((960,540)); b=Image.open(f'work/explore/show-kothringi/pictures/{v}.jpg').convert('RGB').resize((960,540))
    s=Image.new('RGB',(1920,540)); s.paste(a,(0,0)); s.paste(b,(960,0)); s.save(f'{D}/{k}.jpg',quality=84)
