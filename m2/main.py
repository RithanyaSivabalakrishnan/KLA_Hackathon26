import json
import math
from pathlib import Path

R3=math.sqrt(3)

def load_data():
    file=Path(__file__).resolve().parent/"Milestone2_input.json"
    with open(file,"r") as f:
        return json.load(f)


def write_out(out):
    file=Path(__file__).resolve().parent/"output.json"
    with open(file,"w") as f:
        json.dump(out,f,indent=2)


def overlaps(cx,cy,a,x,y,w,h):
    rx,ry=x+w/2,y+h/2
    c=R3/2
    for ax,ay,hr in ((1,0,a),(0,1,c*a),(c,0.5,c*a),(c,-0.5,c*a)):
        if abs((rx-cx)*ax + (ry-cy)*ay) >= hr+w/2 * abs(ax)+h/2 * abs(ay) - 1e-9:
            return False
    return True


def centres_for(a,rects,ox,oy):
    found=set()
    for x,y,w,h in rects:
        for i in range(math.floor((x-a-ox)/(1.5*a)),math.ceil((x+w+a-ox)/(1.5*a))+1):
            cx=ox+1.5*a*i
            shift=(i%2)*R3/2*a
            for j in range(math.floor((y-a-oy-shift)/(R3*a)),math.ceil((y+h+a-oy-shift)/(R3*a))+1):
                cy=oy+shift+R3*a*j
                if overlaps(cx,cy,a,x,y,w,h):
                    found.add((round(cx,6),round(cy,6)))
    return found


def shots(a,rects,K=30):
    best=None
    for p in range(K):
        for q in range(K):
            ox=3*a*p/K
            oy=R3*a*q/K
            c=centres_for(a,rects,ox,oy)
            if best is None or len(c)<len(best):
                best=c
    return [list(pt) for pt in sorted(best)]


if __name__=="__main__":
    data=load_data()
    res=[]
    for die in data:
        res.append(shots(die["side"]-die["stage_error"],die["care_areas"]))
    write_out(res)