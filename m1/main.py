import json
from pathlib import Path
import math

def load_data():
    inp_d = Path(__file__).resolve().parent
    file = inp_d / "Milestone1_input.json"
    with open(file, "r") as f:
        data = json.load(f)
    return data

def write_out(out):
    out_d = Path(__file__).resolve().parent
    file = out_d / "output.json"
    with open(file, "w") as f:
        json.dump(out,f,indent=2)

def group(rects,a):
    parent=list(range(len(rects)))
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]
            x=parent[x]
        return x
    m=2*a
    for x in range(len(rects)):
        xa,ya,wa,ha=rects[x]
        for b in range(x+1,len(rects)):
            xb,yb,wb,hb=rects[b]
            if (xa-m < xb+wb+m and xb-m < xa+wa+m and ya-m < yb+hb+m and yb-m < ya+ha+m):
                parent[find(x)]=find(b)
    grps={}
    for k in range(len(rects)):
        grps.setdefault(find(k),[]).append(rects[k])
    return list(grps.values())

def hex_rect_overlap(cx,cy,s,x,y,w,h,eps=1e-9):
    rx,ry=x + w/2, y + h/2
    c30=math.sqrt(3)/2
    for ax,ay,hr in ((1,0,s),(0,1,c30*s),
                       (c30,0.5,c30*s), (c30,-0.5,c30*s)):
        d = abs((rx-cx)*ax + (ry-cy)*ay)
        rr = w/2 * abs(ax) + h / 2 * abs(ay)
        if d >= hr + rr - eps:
            return False
    return True


def cells_for(rects, s, ox, oy):
    r3 = math.sqrt(3)
    cells = set()
    for x, y, w, h in rects:
        i0 = math.floor((x - s - ox) / (1.5 * s))
        i1 = math.ceil((x + w + s - ox) / (1.5 * s))
        for i in range(i0, i1 + 1):
            cx = ox + 1.5 * s * i
            base = oy + r3 / 2 * s * i
            j0 = math.floor((y - r3 / 2 * s - base) / (r3 * s))
            j1 = math.ceil((y + h + r3 / 2 * s - base) / (r3 * s))
            for j in range(j0, j1 + 1):
                if (i, j) in cells:
                    continue
                cy = base + r3 * s * j
                if hex_rect_overlap(cx, cy, s, x, y, w, h):
                    cells.add((i, j))
    return cells

def offset(grp,s,K=24,refine=3):
    r3=math.sqrt(3)
    W,H=1.5*s,r3*s
    cand=[(W*a/K, H*b/K) for a in range(K) for b in range(K)]
    scored=sorted((len(cells_for(rects, s, ox, oy)), ox, oy) for ox, oy in cand)
    best=scored[0]
    step_x,step_y=W/K, H/K
    seeds=scored[:5]
    for _ in range(refine):
        step_x/=4
        step_y/=4
        new=[]
        for p,ox,oy in seeds:
            for dx in range(-4,5):
                for dy in range(-4,5):
                    nx=(ox+dx * step_x)%W
                    ny=(oy+dy * step_y)%H
                    new.append((len(cells_for(rects,s,nx,ny)),nx,ny))
        new.sort()
        seeds=new[:5]
        best=min(best,new[0])
    return best    

def shots(a,rects):  
    r3=math.sqrt(3)
    centres=[]
    for grp in group(rects,a):
        p,ox,oy=offset(grp,a)
        for i, j in sorted(cells_for(grp,a,ox,oy)):
            centres.append((round(ox + 1.5*a*i,6),round(oy + r3/2*a*i + r3*a*j,6)))
    return centres

if __name__ == "__main__":
    data = load_data()
    res=[]
    for die in data:
        a=die["side"]
        rects=die["care_areas"]
        centres=shot(a,rects)
        res.append(centres)
    write_out(res)    




