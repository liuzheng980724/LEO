import numpy as np
import torch
from PIL import Image
from pathlib import Path
import folder_paths

class TanViews:
    CATEGORY='LEO/3D'
    FUNCTION='run'
    RETURN_TYPES=('IMAGE','IMAGE','IMAGE')
    RETURN_NAMES=('front','left','back')
    @classmethod
    def INPUT_TYPES(cls):
        return {'required':{'image':('IMAGE',),'mask':('MASK',)}}

    def run(self,image,mask):
        rgba = torch.cat([image[0],1-mask[0,:,:,None]],-1).cpu().numpy()
        if rgba.shape[:2]!=(1024,1536): raise ValueError('请使用 1536×1024 的 Tan-transparent.png')
        views=[]
        for l,r in [(0,600),(600,935),(935,1536)]:
            tile=rgba[:,l:r]
            y,x=np.where(tile[:,:,3]>.5)
            if not len(x): raise ValueError('未找到人像轮廓')
            tile=tile[y.min():y.max()+1,x.min():x.max()+1]
            tile=tile[:,:,:3]*tile[:,:,3:]+.98*(1-tile[:,:,3:])
            canvas=np.full((1080,1080,3),.98,np.float32)
            h,w=tile.shape[:2];i,j=(1080-h)//2,(1080-w)//2
            canvas[i:i+h,j:j+w]=tile
            views.append(torch.from_numpy(canvas)[None])
        return tuple(views)

class TanFit:
    CATEGORY='LEO/3D'
    FUNCTION='run'
    RETURN_TYPES=('STRING','IMAGE')
    RETURN_NAMES=('GLB','comparison')
    @classmethod
    def INPUT_TYPES(cls):
        return {'required':{'image':('IMAGE',),'mask':('MASK',)}}
    @classmethod
    def IS_CHANGED(cls,**kwargs):return float('nan')
    def run(self,image,mask):
        from .fit import reconstruct
        rgba=torch.cat([image[0],1-mask[0,:,:,None]],-1).cpu().numpy()
        out=Path(folder_paths.get_output_directory())
        preview=reconstruct(np.rint(rgba*255).astype('uint8'),out)
        return ('Tan-fitted.glb',torch.from_numpy(preview.astype(np.float32)/255)[None])

NODE_CLASS_MAPPINGS={'LEOTanViews':TanViews,'LEOTanFit':TanFit}
