import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F='/usr/share/fonts/opentype/inter/Inter-%s.otf'
def frame(i): return np.array(Image.open(f'f/{i:03d}.png').convert('RGB')).astype(np.float32)
def ink_bbox(crop, bg, thr=28):
    d=np.abs(crop-bg).sum(2); ys,xs=np.where(d>thr)
    return xs.min(),ys.min(),xs.max()+1,ys.max()+1
def render(runs, size, canvas_wh, origin, bg, ss=4, blur=0.55):
    """runs: [(text, weight, colour)], origin = (x of ink left, y of baseline) in canvas px"""
    W,H=canvas_wh; im=Image.new('RGB',(W*ss,H*ss),tuple(int(round(c)) for c in bg)); d=ImageDraw.Draw(im); x=origin[0]*ss
    for t,w,col in runs:
        f=ImageFont.truetype(F%w, size*ss); d.text((x,origin[1]*ss),t,font=f,fill=tuple(int(round(c)) for c in col),anchor='ls'); x+=f.getlength(t)
    im=im.resize((W,H),Image.LANCZOS)
    if blur: im=im.filter(ImageFilter.GaussianBlur(blur))
    return np.array(im).astype(np.float32)
def text_w(runs,size): return sum(ImageFont.truetype(F%w,size*8).getlength(t) for t,w,_ in runs)/8
def make(fi, box, orig_runs, new_runs, align='l', pad=3, blur=0.7):
    """box = rough bbox (x0,y0,x1,y1) around the ORIGINAL text in frame fi. Returns dict with template, patch, box."""
    fr=frame(fi); x0,y0,x1,y1=box; crop=fr[y0:y1,x0:x1]
    bg=np.median(crop.reshape(-1,3),0); ix0,iy0,ix1,iy1=ink_bbox(crop,bg)
    # fit size to ink width
    lo,hi=6.0,40.0
    for _ in range(30):
        m=(lo+hi)/2
        if text_w(orig_runs,m)>(ix1-ix0): hi=m
        else: lo=m
    size=(lo+hi)/2
    # baseline: bottom of ink of non-descender glyphs ~ estimate via rendering original and aligning ink tops
    W,H=x1-x0,y1-y0
    probe=render(orig_runs,size,(W,H+40),(ix0,H),bg,blur=0); pb=ink_bbox(probe,bg)
    base=H-(pb[1]-iy0)                      # shift so ink tops coincide
    ox=ix0-(pb[0]-ix0)
    # refine: sub-pixel shift, size tweak and ink darkness that best reproduce the original pixels
    best=(1e18,0,0,1.0,size)
    for sz in (size*0.985,size,size*1.015):
        for dk in (1.0,0.8,0.6,0.4):
            runs=[(t,w,tuple(c*dk for c in col)) for t,w,col in orig_runs]
            for dx in np.arange(-2,2.01,0.5):
                for dy in np.arange(-3,3.01,0.5):
                    r=render(runs,sz,(W,H),(ox+dx,base+dy),bg,blur=blur)
                    e=((r-crop)**2).sum()
                    if e<best[0]: best=(e,dx,dy,dk,sz)
    _,dx,dy,dk,size=best; ox+=dx; base+=dy
    dkf=lambda runs:[(t,w,tuple(c*dk for c in col)) for t,w,col in runs]
    orig_runs,new_runs=dkf(orig_runs),dkf(new_runs)
    re_orig=render(orig_runs,size,(W,H),(ox,base),bg,blur=blur)
    wn=text_w(new_runs,size); wo=text_w(orig_runs,size)
    nx=ox if align=='l' else (ox+(wo-wn) if align=='r' else ox+(wo-wn)/2)
    new=render(new_runs,size,(W,H),(nx,base),bg,blur=blur)
    # patch = original crop with the inked area wiped to bg, then new text composited (keep everything outside ink box untouched)
    patch=crop.copy(); a,b,c,d_=max(ix0-pad,0),max(iy0-pad,0),min(ix1+pad,W),min(iy1+pad,H)
    patch[b:d_,a:c]=new[b:d_,a:c]
    return dict(fi=fi,box=box,tmpl=crop,patch=patch,size=size,re_orig=re_orig,bg=bg,ox=ox,base=base,dk=dk,ink=(ix0,iy0,ix1,iy1),blur=blur)
def show(items, path, z=3):
    rows=[]
    for it in items:
        r=np.concatenate([it['tmpl'],np.full((it['tmpl'].shape[0],6,3),255.),it['re_orig'],np.full((it['tmpl'].shape[0],6,3),255.),it['patch']],1)
        rows.append(r)
    W=max(r.shape[1] for r in rows); out=[np.pad(r,((0,8),(0,W-r.shape[1]),(0,0)),constant_values=255) for r in rows]
    im=Image.fromarray(np.concatenate(out,0).clip(0,255).astype(np.uint8)); im.resize((im.width*z,im.height*z),Image.LANCZOS).save(path)
