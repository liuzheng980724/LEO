"""Orthographic garment and character fitting for the original 1536 x 1024 sheet."""
import io, json, struct
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, distance_transform_edt
from scipy.interpolate import PchipInterpolator

def reconstruct(rgba,out):
    if rgba.shape!=(1024,1536,4): raise ValueError('Use the full Tan-transparent.png sheet')
    alpha=rgba[:,:,3]>127
    rgb=rgba[:,:,:3]
    # Extend colours past antialiased silhouettes before sampling the UV islands.
    nearest=distance_transform_edt(~alpha,return_distances=False,return_indices=True)
    extended=rgb[tuple(nearest)]
    def sample(x,y):
        return np.stack([map_coordinates(c,[y,x],order=1,mode='nearest') for c in extended.transpose(2,0,1)],axis=-1).astype('f')
    def edge(l,r):
        a=alpha[:,l:r]
        return np.array([a.argmax(1)+l,r-a[:,::-1].argmax(1)-1]).T
    front,side,back=edge(0,600),edge(600,935),edge(935,1536)
    model=[]
    def part(name,keys,mode='normal',mirror=False,power=.94,step=4,segments=72):
        # horizontal cross sections: row, min/max X, min/max Z in source pixels
        k=np.array(keys,float)
        if mirror:k[:,1:3]=-k[:,[2,1]]
        if np.any(k[:,1]>=k[:,2]) or np.any(k[:,3]>=k[:,4]):raise ValueError(name)
        curve=PchipInterpolator(k[:,0],k[:,1:],axis=0)
        def section(n,m):
            t=np.linspace(-np.pi,np.pi,m+1)[None,:]
            ys=np.linspace(k[0,0],k[-1,0],n+1)
            l,r,b,f=curve(ys).T[:,:,None]
            y=ys[:,None]+0*t
            def sp(a):return np.sign(a)*abs(a)**power
            x=(l+r+(r-l)*sp(np.where(abs(np.sin(t))<1e-9,0,np.sin(t))))/2
            z=(f+b+(f-b)*sp(np.where(abs(np.cos(t))<1e-9,0,np.cos(t))))/2
            if name=='Head':
                # Reshape the cheek to follow the drawn profile; leave the rounded crown intact.
                d=np.clip((y-106)/14,0,1)*np.clip((182-y)/22,0,1)*np.maximum(0,np.cos(t))**.6
                z+=d*4*(x/53)**2
                eyezone=np.clip((y-108)/16,0,1)*np.clip((154-y)/14,0,1)*np.clip((np.cos(t)-.40)/.25,0,1)
                z=(1-eyezone)*z+eyezone*(64.5-19*(x/40)**2+.004*(y-133)**2)
            if mode=='face':
                z+=4*np.exp(-(x/7)**2-((y-149)/5)**2)*np.maximum(np.cos(t),0)
                z+=2*np.exp(-((y-166)/9)**2-(x/14)**2)*np.maximum(np.cos(t),0)
            if mode=='body':
                z+=np.maximum(np.cos(t),0)*1.8*np.exp(-(x/2)**2)
            return x,y,z,t
        n=max(6,int(np.ceil((k[-1,0]-k[0,0])/step)))
        x,y,z,_=section(n,segments)
        vertices=np.stack([x,982-y,z],-1).reshape(-1,3)
        vs=np.vstack([vertices,vertices[:segments].mean(0),vertices[-segments:].mean(0)])
        idx=np.arange(n*(segments+1)).reshape(n,segments+1)[:,:-1].ravel()
        j=idx+segments+1
        a=np.arange(segments);b=a+n*(segments+1)
        faces=np.vstack([np.stack([idx,j,idx+1],1),np.stack([idx+1,j,j+1],1),
                         np.stack([a,a+1,np.full_like(a,len(vs)-2)],1),
                         np.stack([b+1,b,np.full_like(a,len(vs)-1)],1)])
        u,v=np.meshgrid(np.linspace(0,1,segments+1),np.linspace(0,1,n+1))
        uv=np.vstack([np.stack([u,v],-1).reshape(-1,2),[.5,0],[.5,1]])
        # The atlas is baked in cylindrical coordinates, retaining the source linework.
        hi=max(16,round(2*(k[-1,0]-k[0,0])))
        x,y,z,t=section(hi,1015)
        ca=np.cos(t)
        X=351+x;B=1186.5-x;S=757+z
        if mode=='leg':
            B-=np.interp(y,[535,860,902],[1,3,2])
        if mode=='shoe':
            S=np.clip(S,712,835)
        if mode=='body':
            S=np.where(S<756,np.minimum(S,715),np.maximum(S,805))
        cf=sample(X,y);cb=sample(B,y);cs=sample(S,y)
        if mode=='tail': cf=cb.copy()
        if name.startswith('Tuft'):
            cf=cb=cs=np.full_like(cf,[149,195,171])
        if name.startswith('Tip'):
            cf=cb=cs=np.full_like(cf,[145,192,165])
        if name=='Head':
            # Avoid wrapping the frontal ear onto the cheek and the eye onto the temple.
            mask=(y>108)&(y<168)&(abs(x)>44)
            cf=np.where(mask[:,:,None],sample(np.sign(x)*51+351,y),cf)
            # Local jaw contour, avoiding the neck and hair contaminating the chin.
            below=(y>186-.21*abs(x)-.0068*x**2)&(y>148)
            cf=np.where(below[:,:,None],[241,206,182],cf)
            cheek=(y>120)&(y<187)&(S<804)&(S>776)
            cs=np.where(cheek[:,:,None],[251,222,200],cs)
            cs=np.where(((y>154)&(z>10))[:,:,None],[247,215,189],cs)
            cs=np.where(((y>99)&(y<176)&(S<793)&(S>756))[:,:,None],[157,201,176],cs)
            shade=(y>142)&(z>18)&(abs(x)>34)&(cf[:,:,2]>cf[:,:,0])
            cf=np.where(shade[:,:,None],[247,217,195],cf)
        if mode=='ear':
            cf=cb=cs=sample(S,y)
        if mode=='leg':
            cf=np.where((y<540)[:,:,None],[70,62,65],cf)
            cb=np.where((y<540)[:,:,None],[70,62,65],cb)
        if mode=='rear':
            cf[:]=[169,203,213]
            cb=np.where(((cb[:,:,0]>cb[:,:,1])|(cb[:,:,1]<78))[:,:,None],[161,201,181],cb)
            cs=sample(np.minimum(S,752),np.minimum(y,205))
            cs=np.where(((y>116)&(S>735))[:,:,None],[175,206,216],cs)
        if mode=='body':
            cs=np.where((y<245)[:,:,None],[62,82,65],cs)
            cf=np.where(((y<250)&(abs(x)>33)&(cf[:,:,1]>121))[:,:,None],[58,81,62],cf)
            cf=np.where(((y<215)&(abs(x)>24))[:,:,None],[62,82,65],cf)
            cf=np.where(((y<248)&(cf[:,:,2]>cf[:,:,0]+12))[:,:,None],[64,87,67],cf)
            cb=np.where((y<223)[:,:,None],[62,82,65],cb)
        if mode=='sleeve':
            cs=sample(np.clip(S,710,783),y)
            for texture in (cf,cb,cs):
                texture[texture[:,:,0]>215]=[155,166,112]
        if mode=='lock':
            cb=cs.copy()
            if name.startswith('Tip'):cb=cf.copy()
            if name.startswith('Temple'):
                
                cf=sample(351+np.sign(x)*np.maximum(abs(x),50),y)
                cf=np.where((cf[:,:,0]>cf[:,:,1])[:,:,None],[157,200,175],cf)
                cs=sample(np.clip(S,762,789),np.minimum(y,208))
                cb=cs.copy()
        if mode=='neck':
            cf=cb=cs=np.full_like(cf,[247,213,188])
            cf=sample(X,y)
            cf=np.where((y<190)[:,:,None],[243,210,186],cf)
        if mode=='leg':
            # Side view hand occludes the top of the leggings.
            cs=np.where((y<571)[:,:,None],[73,66,69],cs)
        if mode=='hand':
            shade=np.broadcast_to(.74+.26*np.abs(ca),x.shape)
            cf=cb=cs=shade[:,:,None]*[255,223,201]
            if name.startswith('Finger'):
                cf=cb=cs=cf*(.84+.16*np.abs(ca)[:,:,None])
            cs=sample(np.clip(S,731,765),np.maximum(y,521))
        if mode=='face':
            # Keep iris texture on the anterior surface; don't repeat it at the temples.
            cs=np.where(((y>105)&(y<184)&(S>791))[:,:,None],[250,221,197],cs)
        lo,hiw=(.05,.28) if mode=='body' else (.09,.55)
        if mode=='sleeve':lo,hiw=.54,.75
        if mode=='shoe':lo,hiw=.78,.94
        if mode=='leg':lo,hiw=.50,.76
        if mode=='hand':lo,hiw=.07,.23
        if mode=='rear':lo,hiw=.35,.7
        if mode=='lock':lo,hiw=.25,.68
        if mode=='face':lo,hiw=.28,.59
        weight=np.clip((abs(ca)-lo)/(hiw-lo),0,1)
        weight=(weight**2*(3-2*weight))[:,:,None]
        if name.startswith('Tuft'):
            cf=cb=cs=cs*(.76+.24*abs(ca)[:,:,None])
        if mode=='tail' and name=='Tie':
            cs=np.full_like(cs,[50,44,47])
            cf=cb=cs
        if mode=='face' and name!='Head':
            cf=cb=cs=sample(X,y)
            if name.startswith('Bangs'):
                cf=cb=cs=sample(X,np.minimum(y,109))
        if mode=='lock' and name.startswith('Temple'):
            cs=sample(np.clip(S,763,788),np.minimum(y,206))
            # Prevent any stray facial details at the ends of the side locks.
            cs=np.where((cs[:,:,0]>cs[:,:,1])[:,:,None],[151,192,166],cs)
            cb=cs.copy()
        if name=='Head':
            # At the temples favour the profile. Along the cheeks avoid double eyes.
            weight=np.where(((ca>0)&(y>108)&(y<182))[:,:,None],np.clip((z-16)/12,0,1)[:,:,None],weight)
        col=np.where((ca>0)[:,:,None],cf,cb)*weight+cs*(1-weight)
        if name=='Head':
            # The side fringe is geometry. Remove the painted ear beneath it.
            region=np.clip((y-142)/6,0,1)*np.clip((z-8)/6,0,1)*np.clip((abs(x)-24)/7,0,1)
            skin=sample(np.sign(x)*24+351,np.clip(y,144,163))
            col=region[:,:,None]*skin+(1-region[:,:,None])*col
            col=np.where(((y>110)&(y<164)&(abs(x)>46)&(z>3))[:,:,None],[157,200,175],col)
            cheek=np.clip((y-151)/8,0,1)*np.clip((abs(x)-12)/6,0,1)*np.clip((z-2)/8,0,1)
            col=col*(1-cheek[:,:,None])+cheek[:,:,None]*sample(351+0*x+13,np.clip(y,157,179))
            faceBorder=np.clip((1-abs(ca))**8,0,1)*np.clip((y-152)/9,0,1)
            col=col*(1-.51*faceBorder[:,:,None])
            col=np.where(((y>145)&(abs(x)<14)&(z>43))[:,:,None],sample(X,np.minimum(y,180)),col)
            col*=1-.53*np.clip((y-185)/2,0,1)[:,:,None]
        if name.startswith('Temple'):
            hair=sample(X,y)
            clean=sample(351+np.sign(x)*56,np.minimum(y,190))
            hair=np.where(((hair[:,:,0]>hair[:,:,1]+5)|(hair[:,:,1]<56))[:,:,None],clean,hair)
            blend=np.clip((ca-.13)/.42,0,1)[:,:,None]
            col=hair*blend+cs*(1-blend)
            col=np.where(((ca<-.5)&(y>118))[:,:,None],[154,195,171],col)
        if name.startswith('Tip'):
            col[:]=[151,195,171]
        if name.startswith('Temple'):
            # Stabilize fine outer lock edges across views.
            col*=1-.24*(1-abs(ca))[:,:,None]**9
        if mode in ('sleeve','body'):
            # Work in cloth coordinates rather than blending stripes across camera views.
            def ramp(v):
                u=np.clip(v,0.,1.)
                return u*u*(3-2*u)
            def boundary(u,at):
                return ramp((u-at+.8)/1.6)
            if mode=='sleeve':
                # A ring perpendicular to the sloping arm, with a shallow curved drape.
                outer=np.sin(t)*(-1 if mirror else 1)
                u=y+10.4*outer-1.7*ca**2
                stripe=(boundary(u,286)-boundary(u,302)+boundary(u,314)-boundary(u,327)+boundary(u,343))
                # Shading follows the cylindrical cloth, including the underarm fold.
                light=.982+.04*outer-.23*np.maximum(-outer,0)**3+.019*ca
                light-=.15*np.exp(-((outer+.76)/.16)**2)
                light-=.035*np.exp(-((outer-.38)/.17)**2)
                cover=ramp((y-244)/22)*ramp((452-y)/64)
                dark=np.array([65.,87.,65.])
                pale=np.array([166.,178.,121.])
            else:
                u=y+.705*(np.sqrt(x*x+2)-1)
                stripe=boundary(u,358)-boundary(u,387)+boundary(u,401)
                light=.975+.032*abs(ca)-.32*(1-abs(ca))**2
                light-=.11*np.exp(-((abs(ca)-.32)/.15)**2)
                cover=ramp((u-320)/20)*ramp((418-y)/13)
                # Leave the zip, collar and the pocket openings in the source texture.
                cover*=np.where(ca>0,ramp((abs(x)-4-np.maximum(356-y,0)*.25)/3),1.)
                dark=np.array([64.,86.,65.])
                pale=np.array([171.,181.,124.])
            fabric=(dark+(pale-dark)*stripe[:,:,None])*light[:,:,None]
            col=col*(1-cover[:,:,None])+fabric*cover[:,:,None]
        if name.startswith('Slip-on'):
            cs=sample(np.clip(S,715,833),np.minimum(y,979))
        if name.startswith('Slip-on'):
            blend=np.clip((abs(ca)-.51)/.30,0,1)[:,:,None]
            col=np.where((ca>0)[:,:,None],cf,cb)*blend+cs*(1-blend)
        if mode=='body':
            col=np.where(((y<231)&(abs(x)>38)&(col[:,:,1]>105))[:,:,None],[60,82,65],col)
        if name=='Neck':
            col*=1-.25*np.clip((201-y)/14,0,1)[:,:,None]
        if name=='Tie':
            col=np.where((y<93)[:,:,None],[144,191,165],col)
            col=np.where(((abs(ca)<.55)&(y<90))[:,:,None],[53,43,46],col)
        model.append((name,vs,faces,uv,np.rint(col).astype('uint8')))
    # Crown, rounded jaw and tapered chin
    part('Head',[(27, -5,5,-4,27),(29,-21,21,-24,48),(40,-41,41,-43,58),(54,-54,54,-56,66),(70,-62,62,-63,74),(90,-66,66,-67,79),(101,-67,67,-68,80),(113,-65,65,-67,76),(122,-56,56,-62,65),(132,-53,53,-54,64),(145,-48,48,-44,68),(152,-45,45,-39,68),(163,-40,40,-28,65),(175,-26,26,-12,60),(184,-10,10,12,55),(187,-2,2,38,49)],'face',power=.91,step=1.6,segments=112)
    part('Neck',[(159,-24,24,-23,37),(178,-18,18,-22,34),(190,-17,17,-21,28),(212,-24,24,-23,26),(231,-34,34,-32,31)],'neck')
    part('Bob.inner',[(68,-49,49,-60,-12),(110,-65,65,-68,-14),(155,-72,72,-76,-14),(181,-68,68,-77,0),(198,-57,57,-64,-8),(210,-41,41,-44,-18),(219,-15,15,-34,-21)],'rear')
    for m in (False,True):
        suffix='.L' if not m else '.R'
        part('Temple'+suffix,[(44,34,39,18,27),(68,43,58,10,43),(101,47,68,4,46),(129,47,74,2,47),(158,46,77,3,39),(183,41,68,4,36),(202,38,57,11,36),(216,41,44,26,32)],'lock',m,step=2)
        part('Ear'+suffix,[(118,61,64,-9,-5),(127,56,70,-16,4),(138,57,71,-16,4),(148,56,69,-10,4),(154,56,60,-2,1)],'ear',m,step=2)
        part('Tip'+suffix,[(130,56,67,7,15),(165,52,71,6,19),(192,55,65,3,16),(207,62,66,2,9),(214,68,69,1,3)],'lock',m)
        part('Nape'+suffix,[(92,31,53,-59,-23),(159,36,70,-71,-9),(188,41,62,-67,-16),(204,36,50,-59,-25),(216,38,40,-46,-43)],'rear',m)
        part('Bangs'+suffix,[(40,10,16,48,53),(63,5,32,55,69),(92,4,30,68,79),(107,6,24,68,78),(114,9,11,64,73)],'face',m,step=2)
    part('Forelock',[(45,-13,8,51,58),(73,-24,16,62,78),(101,-18,12,68,81),(121,1,3,70,73)],'face',step=2)
    part('Tie',[(69,-4,4,-66,-59),(79,-6,6,-72,-60),(92,-7,7,-71,-58),(105,-4,4,-69,-58)],'tail')
    for i in range(-1,2):
        part('Tuft'+str(i),[(54+9*(i+1),i*9-1,i*9+1,-84,-83),(58+8*(i+1),i*9-4,i*9+4,-87,-77),(67+7*(i+1),i*7-5,i*7+4,-92,-68),(77+4*(i+1),i*5-4,i*5+4,-72,-61)],'tail')
    part('Ponytail',[(96,-9,9,-72,-60),(120,-19,19,-78,-59),(168,-19,19,-81,-62),(195,-9,9,-73,-56),(210,-1,1,-63,-58)],'tail')
    part('Track jacket',[(195,-23,23,-26,21),(206,-38,38,-32,27),(219,-56,56,-32,35),(236,-73,73,-39,47),(270,-72,72,-46,59),(325,-73,73,-51,68),(380,-81,81,-53,72),(432,-95,95,-56,78),(477,-102,101,-60,81),(498,-98,97,-60,79),(515,-88,88,-55,72),(534,-86,86,-52,69),(538,-66,66,-39,43)],'body',power=.88,step=3,segments=112)
    for m in (False,True):
        suffix='.L' if not m else '.R'
        keys=[]
        for y,inside,b,f in [(224,49,-18,27),(235,45,-29,32),(250,51,-36,34),(270,59,-37,37),(300,66,-40,39),(330,69,-43,40),(370,76,-48,41),(400,83,-54,41),(440,95,-64,44),(466,101,-68,46),(479,102,-68,44),(490,105,-65,39),(503,113,-57,27),(513,123,-44,16),(520,133,-38,11),(530,138,-35,9)]:
            inside-=3 if 308<=y<466 else 0
            outer=(front[y,1]-front[y,0]+back[y,1]-back[y,0])/4
            if y>516:outer=175-(y-516)*1.6
            keys.append((y,inside,outer,b,f))
        part('Sleeve'+suffix,keys,'sleeve',m,step=3)
        part('Thumb'+suffix,[(523,146,154,0,7),(532,148,155,4,11),(543,154,156,6,8)],'hand',m,segments=20)
        part('Palm'+suffix,[(511,149,169,-27,5),(524,150,174,-27,9),(536,155,177,-26,8),(544,164,178,-23,4)],'hand',m)
        for i in range(4):
            tip=[548,557,563,557][i]
            part('Finger'+suffix+str(i),[(527,151+i*6,158+i*6,-26+i*8,-17+i*8),(543,157+i*6,164+i*6,-25+i*8,-18+i*8),(tip-2,162+i*6,167+i*6,-24+i*8,-19+i*8),(tip,164+i*6,165+i*6,-23+i*8,-21+i*8)],'hand',m,segments=16,step=2)
        keys=[]
        for y in [536]+list(range(542,902,6))+[910,915]:
            row=max(y,540)
            xx=np.where(alpha[row,351:460])[0]
            l,r=xx.min()-.45,xx.max()+.25
            b,f=side[row]-757
            if y>898:b,f=-36,4
            keys.append((y,l,r,b,f))
        part('Leg'+suffix,keys,'leg',m,segments=48)
        part('Slip-on'+suffix,[(903,17,39,-25,12),(907,15,44,-32,17),(916,10,47,-39,25),(926,9,54,-43,44),(935,8,58,-45,69),(946,7,61,-46,78),(954,6,64,-45,79),(958,6,65,-46,79),(975,6,64,-45,78),(980,10,59,-33,68),(982,25,40,0,38)],'shoe',m,power=.68,step=2)
    return export(model,out,rgba)

def export(model,out,rgba):
    # Pack four columns with duplicated gutters. No external texture dependencies.
    shelves=[0]*4
    tiles=[]
    for name,vs,faces,uv,col in model:
        j=int(np.argmin(shelves))
        tiles.append((j*1024+4,shelves[j]+4))
        shelves[j]+=len(col)+8
    atlas=np.zeros((max(shelves),4096,3),'uint8')
    raw=bytearray()
    g=dict(asset=dict(version='2.0',generator='LEO three-view reconstruction'),scene=0,
           scenes=[dict(nodes=[])],nodes=[],meshes=[],bufferViews=[],accessors=[],
           materials=[dict(name='Tan • projected colour',extensions={'KHR_materials_unlit':{}},
                           pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.86))],
           extensionsUsed=['KHR_materials_unlit'],textures=[dict(source=0)])
    def view(data):
        i=len(g['bufferViews'])
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(raw),byteLength=len(data)))
        raw.extend(data);raw.extend(bytes(-len(raw)%4))
        return i
    def acc(values,ty):
        a=np.asarray(values,dtype='<u4' if ty=='SCALAR' else '<f4')
        d=dict(bufferView=view(a.tobytes()),componentType=5125 if ty=='SCALAR' else 5126,count=len(a),type=ty)
        if ty=='VEC3':d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        g['accessors'].append(d)
        return len(g['accessors'])-1
    for i,((name,vs,faces,uv,col),(x,y)) in enumerate(zip(model,tiles)):
        h,w=col.shape[:2]
        atlas[y-4:y+h+4,x-4:x+w+4]=np.pad(col,[(4,4),(4,4),(0,0)],mode='edge')
        coords=(uv*[w-1,h-1]+[x+.5,y+.5])/atlas.shape[1::-1]
        normals=np.zeros_like(vs)
        a,b,c=vs[faces].transpose(1,0,2)
        face_normal=np.cross(b-a,c-a)
        for column in faces.T:np.add.at(normals,column,face_normal)
        normals/=np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1e-9)
        attrs=dict(POSITION=acc(vs/600,'VEC3'),NORMAL=acc(normals,'VEC3'),TEXCOORD_0=acc(coords,'VEC2'))
        g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=acc(faces.ravel(),'SCALAR'),material=0)]))
        g['nodes'].append(dict(name=name,mesh=i));g['scenes'][0]['nodes'].append(i)
    png=io.BytesIO();Image.fromarray(atlas).save(png,format='PNG')
    g['images']=[dict(bufferView=view(png.getvalue()),mimeType='image/png')]
    g['buffers']=[dict(byteLength=len(raw))]
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    blob=struct.pack('<4s4I',b'glTF',2,28+len(js)+len(raw),len(js),0x4E4F534A)+js+struct.pack('<I4s',len(raw),b'BIN\0')+raw
    (out/'Tan-fitted.glb').write_bytes(blob)
    return comparison(model,out,rgba)

def render(model,angle):
    # Orthographic z-buffer rasterization with barycentric texture sampling.
    zbuf=np.full((1024,450),-1e5)
    im=np.full((1024,450,3),247,dtype='uint8')
    sa,ca=np.sin(np.radians(angle)),np.cos(np.radians(angle))
    for name,vs,faces,uv,col in model:
        x,y,z=vs.T
        pts=np.stack([225.001+x*ca+z*sa,982.001-y,z*ca-x*sa,uv[:,0]*(col.shape[1]-1),uv[:,1]*(col.shape[0]-1)],1)
        trip=pts[faces]
        for start in range(0,len(trip),1500):
            chunk=trip[start:start+1500]
            a,b,c=chunk.transpose(1,0,2)
            e=b-a;f=c-a
            det=e[:,0]*f[:,1]-e[:,1]*f[:,0]
            lower=np.ceil(chunk[:,:,:2].min(1)).astype(int)
            size=np.floor(chunk[:,:,:2].max(1)).astype(int)-lower+1
            counts=np.where(det<-.0001,size[:,0]*size[:,1],0)
            idx=np.repeat(np.arange(len(det)),counts)
            if len(idx)==0:continue
            off=np.arange(len(idx))-(counts.cumsum()-counts)[idx]
            xx=lower[idx,0]+off%size[idx,0];yy=lower[idx,1]+off//size[idx,0]
            dx=xx-a[idx,0];dy=yy-a[idx,1]
            s=(dx*f[idx,1]-dy*f[idx,0])/det[idx]
            t=(dy*e[idx,0]-dx*e[idx,1])/det[idx]
            ok=(s>=-1e-6)&(t>=-1e-6)&(s+t<=1.000001)
            ii=idx[ok];xx=xx[ok];yy=yy[ok]
            zz,u,v=(a[ii,2:]+s[ok,None]*e[ii,2:]+t[ok,None]*f[ii,2:]).T
            np.maximum.at(zbuf,(yy,xx),zz)
            keep=zz>=zbuf[yy,xx]
            if keep.any():
                im[yy[keep],xx[keep]]=np.stack([map_coordinates(ch,[v[keep],u[keep]],order=1,mode='nearest') for ch in col.transpose(2,0,1)],1)
    return im,zbuf>-1e4

def comparison(model,out,rgba):
    panels=[];stats={}
    for angle,centre in [(0,351),(90,757),(180,1186)]:
        im,mask=render(model,angle)
        ref=rgba[:,centre-225:centre+225]
        source=ref[:,:,3]>127
        target=np.where(source[:,:,None],ref[:,:,:3],247)
        stats[str(angle)]=round(float((mask&source).sum()/(mask|source).sum()),5)
        panels.append(np.hstack([target,im]))
    print('Tan silhouette IoU',stats)
    (out/'Tan-metrics.json').write_text(json.dumps(stats,indent=2))
    Image.fromarray(np.hstack([v[:,450:] for v in panels])).save(out/'Tan-turnaround.png')
    return np.hstack(panels)
