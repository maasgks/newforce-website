import sys; sys.path.insert(0,'.')
from fit import *
import cv2, numpy as np, json, os
G=(107,114,128); D=(17,24,39); WH=(255,255,255); F5=(55,65,81)
BL=float(sys.argv[1]) if len(sys.argv)>1 else .45
def tgt(fi,box,pre,old,new,post,align='l',cands=None,dy=0.):
    """text = pre+old+post (lists of runs). Only `old` is erased and replaced by `new` inside its own slot."""
    it=make(fi,box,pre+old+post,pre+old+post); sz,ox,base,dk,bg=it['size'],it['ox'],it['base'],it['dk'],it['bg']
    W,H=box[2]-box[0],box[3]-box[1]; x0=ox+text_w(pre,sz); wo=text_w(old,sz)
    if cands:  # choose the replacement closest in width
        w_=old[0][1]; c=old[0][2]; new=min(([(n,w_,c)] for n in cands),key=lambda r:abs(text_w(r,sz)-wo))
    wn=text_w(new,sz); nx=x0 if align=='l' else x0+(wo-wn) if align=='r' else x0+(wo-wn)/2
    dkf=[(t,w,tuple(c*dk for c in col)) for t,w,col in new]
    layer=render(dkf,sz,(W,H),(nx,base),bg,blur=it['blur'])-bg
    ix0,iy0,ix1,iy1=it['ink']; t=it['tmpl']
    col=(np.abs(t-bg).sum(2)>28)[iy0:iy1].sum(0).astype(float)
    def gap(xp):
        c=[(col[i]+.01*abs(i-xp),i) for i in range(max(int(xp)-3,0),min(int(xp)+4,W))]; return min(c)[1]
    bl=gap(x0)+.0 if pre else ix0-1.5; br=gap(x0+wo)+1. if post else ix1+1.5
    fit_=min(1.,(br-bl-2.)/wn) if (pre and post) else 1.
    wn*=fit_; nx=bl+1 if (align=='l' or not pre and align!='c' and align!='r') else br-1-wn if align=='r' else (bl+br-wn)/2
    if not pre and not post and align=='l': nx=x0
    dk2=1. if sum(new[0][2])>600 else min(1.,dk+.25); print('dk',round(dk,2),'size',round(sz,2))
    dkf=[(t_,w,tuple(c*dk2 for c in col_)) for t_,w,col_ in new]
    layer=render(dkf,sz*fit_,(W,H),(nx,base+dy),bg,blur=BL)-bg
    it.update(layer=layer,ebox=(max(bl,0),max(iy0-1.5,0),min(br,W),min(iy1+1.5,H)),new=''.join(t_ for t_,_,_ in new),dw=wn-wo); return it
N1=['Lena Braun','Lena Bauer','Jonas Weber','Mila Krause','Lina Kraus','Nora Lange','Emil Braun','Jan Becker','Lea Brandt','Finn Krause','Ida Becker','Maja Kuhn']
T={}
T['shiv']=tgt(50,(252,246,724,268),[('Hire ','Medium',D)],[('Shiv Kumar','Medium',D)],None,[(' for Helix Marine in Germany as Director of Engineering','Medium',D)],align='c',cands=N1,dy=1.3)
name=T['shiv']['new']
T['feb_a']=tgt(325,(104,176,332,202),[('Active · next pay ','Regular',(100,104,112))],[('Feb 28, 5','Regular',(100,104,112))],[('Feb 28','Regular',(100,104,112))],[],align='l')
T['feb_b']=tgt(325,(730,332,884,360),[],[('from ','Regular',G),('Feb 28, 5','Bold',D),('.','Regular',G)],[('from ','Regular',G),('Feb 28','Bold',D),('.','Regular',G)],[],align='c')
T['feb_c']=tgt(325,(756,470,858,498),[],[('Feb 28, 5','Bold',D)],[('Feb 28','Bold',D)],[],align='c')
T['mail_form']=tgt(90,(770,414,910,444),[('anika@','Regular',F5)],[('testemp','Regular',F5)],[('example','Regular',F5)],[('.com','Regular',F5)],align='c')
T['mail_card']=tgt(90,(138,218,266,244),[('anika@','SemiBold',D)],[('testemp','SemiBold',D)],[('example','SemiBold',D)],[('.com','SemiBold',D)],align='c')
T['badge']=tgt(75,(114,29,198,47),[('STEP 1 OF ','ExtraBold',WH)],[('9','ExtraBold',WH)],[('8','ExtraBold',WH)],[],align='l')
b=T['badge']; W_,H_=b['tmpl'].shape[1],b['tmpl'].shape[0]; b['ebox']=(b['ebox'][0],3,W_-6,H_-3); b['fill']='dark'
T['l_shiv']=tgt(348,(36,331,152,355),[],[('Shiv Kumar','SemiBold',D)],[(name,'SemiBold',D)],[])
T['l_test']=tgt(348,(36,429,180,453),[],[('TestEmp Antar','SemiBold',D)],[('Sanne de Vries','SemiBold',D)],[])
T['l_rashi']=tgt(348,(36,507,154,532),[],[('Rashi Singh','SemiBold',D)],None,[],cands=['Daan Smit','Ruben Smit','Bram Visser','Tess Bakker','Noor Smit','Daan Bos','Lars Mulder'])
def rs(a,s):
    h,w=a.shape[:2]; nw,nh=max(4,int(round(w*s))),max(4,int(round(h*s)))
    return cv2.resize(a,(nw,nh),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
def apply(fr,out,t,s,x,y):
    tw=rs(t['tmpl'],s); lw=rs(t['layer'],s); h,w=tw.shape[:2]
    ix,iy=int(np.floor(x)),int(np.floor(y)); M=np.float32([[1,0,x-ix+1],[0,1,y-iy+1]])
    tw=cv2.warpAffine(tw,M,(w+2,h+2),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    lw=cv2.warpAffine(lw,M,(w+2,h+2),flags=cv2.INTER_LINEAR,borderValue=0)
    x0,y0=ix-1,iy-1; X0,Y0,X1,Y1=max(x0,0),max(y0,0),min(x0+w+2,1280),min(y0+h+2,562)
    if X1-X0<8 or Y1-Y0<6: return 0
    sl=(slice(Y0-y0,Y1-y0),slice(X0-x0,X1-x0)); reg=fr[Y0:Y1,X0:X1]
    a_=reg-reg.mean((0,1)); b_=tw[sl]-tw[sl].mean((0,1)); al=float(np.clip((a_*b_).sum()/max((b_*b_).sum(),1e-6),0,1.0))
    if al<.06: return al
    e=t['ebox']; ex0,ey0=int(np.floor(x+s*e[0])),int(np.floor(y+s*e[1])); ex1,ey1=int(np.ceil(x+s*e[2])),int(np.ceil(y+s*e[3]))
    ex0,ey0,ex1,ey1=max(ex0,0),max(ey0,0),min(ex1,1280),min(ey1,562)
    if ex1-ex0<2 or ey1-ey0<2: return al
    strips=[out[max(ey0-2,0):ey0,ex0:ex1].reshape(-1,3),out[ey1:min(ey1+2,562),ex0:ex1].reshape(-1,3)]
    strips=np.concatenate([q for q in strips if len(q)]) if any(len(q) for q in strips) else out[ey0:ey1,ex0:ex1].reshape(-1,3)
    out[ey0:ey1,ex0:ex1]=np.median(strips,0) if t.get('fill')!='dark' else np.percentile(out[ey0:ey1,ex0:ex1].reshape(-1,3),20,axis=0)
    out[Y0:Y1,X0:X1]+=al*lw[sl]; return al
if __name__=='__main__':
    print({k:(v['new'],round(v['dw'],1)) for k,v in T.items()})
    trk=json.load(open('log.json'))['trk']; os.makedirs('o',exist_ok=True); al_={n:{} for n in T}
    for fi in range(1,383):
        fr=frame(fi); out=fr.copy()
        for name,t in T.items():
            k=str(fi)
            if k in trk[name]:
                m,s,x,y=trk[name][k]; al_[name][fi]=apply(fr,out,t,s,x,y)
        Image.fromarray(out.clip(0,255).astype(np.uint8)).save(f'o/{fi:03d}.png')
    json.dump(al_,open('al.json','w'))
