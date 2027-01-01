"""Measure registered strips on individual model courses, in stud units."""
import csv
from pathlib import Path

HERE=Path(__file__).parent


def readout(parts,name):
    cells={(x+i,y+j,z+k): c for x,y,z,w,d,h,c,*_ in parts
           for i in range(w) for j in range(d) for k in range(h)}
    with (HERE/'targets.csv').open(encoding='utf8') as stream:
        for record in csv.DictReader(stream):
            if record['house']!=name:
                continue
            key=record['color']
            fixed,z=int(record['along']),int(record['slice'])
            def hit(p):
                pair=(p,fixed) if record['axis']=='x' else (fixed,p)
                c=cells.get((*pair,z))
                if key=='porch':
                    return c==15 and (21,p,z) not in cells
                if key=='window':
                    return c in (72,47)
                return (c is None if key=='empty' else c is not None if key=='any'
                        else c==int(key))
            anchor=int(record['at'])
            if key=='balcony':
                # Clear length between the room glazing and the outer deck edge.
                lo=max(x for x,y,k in cells if y==fixed and k==32 and cells[x,y,k]==47)+1
                hi=max(x for x,y,k in cells if y==fixed and k==z)+1
            elif key=='dining':
                # The stair opening breaks the floor. Measure the envelope between
                # dining facade and stair glazing, without the open east patio.
                lo=min(x for x,y,k in cells if y==fixed and k==z)
                # Patio paving continues east. Use the actual glazed return above.
                hi=max(x for x,y,k in cells if y==fixed and k==34 and cells[x,y,k]==47)+1
            else:
                if not hit(anchor):
                    raise ValueError(f"No match at {record['feature']}")
                lo=anchor
                if key!='empty':
                    while hit(lo-1):
                        lo-=1
                hi=anchor+1
                while hi<120 and hit(hi):
                    hi+=1
            ref=(float(record['px1'])-float(record['px0']))*float(record['stud_per_pixel'])
            yield dict(record,measured=hi-lo,reference=ref,residual=hi-lo-ref)


if __name__=='__main__':
    from . import build
    for name in ('kemper','lovell'):
        print(name)
        for r in readout(getattr(build,name)(),name):
            print(f"{r['feature']:34s} {r['reference']:6.2f} {r['measured']:3d} {r['residual']:+6.2f}")
