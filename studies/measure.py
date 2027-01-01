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
                hi=max(x for x,y,k in cells if y==fixed and k==57 and cells[x,y,k]==47)+1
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



def comparison(parts, name):
    """Selected full-scale metres. Baseline grid counts are from 87aab9d.

    Read the new values directly from physical parts. x/y locate unobstructed
    vertical probes on the plinth. The top of course 2 is the ground datum.
    """
    def column(i,j):
        return sorted(z+h-3 for x,y,z,w,d,h,c,*_ in parts
                      if x<=i<x+w and y<=j<y+d and z>=3 and c==15)

    if name=='kemper':
        spans={r['feature']:r for r in readout(parts,name)}
        for key,label,old in [
            ('service wing width',('Wirtschaftsflügel','Service wing'),26),
            ('north wing width',('Nordflügel oben','Upper north wing'),20)]:
            row=spans[key]
            yield label, row['reference']*.4, old*.4, row['measured']*.4
        # The two layers of each slab are sampled away from walls and furniture.
        pavilion=column(35,50)
        _,cross,_,roof=column(68,47)
        _,north,_,top=column(41,19)
        yield ('Wohnpavillon bis Dach','Living pavilion to roof'),3.24,19*.16,pavilion[-1]*.16
        yield ('Querflügel EG','Cross wing, ground'),2.70,20*.16,cross*.16
        yield ('Querflügel OG','Cross wing, upper'),2.73,18*.16,(roof-cross)*.16
        yield ('Nordflügel EG','North wing, ground'),2.88,18*.16,north*.16
        yield ('Nordflügel OG','North wing, upper'),2.73,18*.16,(top-north)*.16
    elif name=='lovell':
        # The ends are the outer pool wall and the east bridge abutment.
        west=min(x for x,y,z,*_ in parts if z>=3)
        east=max(x+w for x,y,z,w,*_ in parts if z>=3)
        _,living,_,entry,*_=column(28,11)
        north=max(column(21,4))
        south=max(column(22,35))
        yield ('Gesamtlänge','Overall length'),130*.3048,98*.4,(east-west)*.4
        yield ('Wohnebene','Living level'),(12+5/12)*.3048,24*.16,living*.16
        yield ('Eingangsebene','Entry level'),23*.3048,44*.16,entry*.16
        yield ('Attika Nord','North parapet'),35*.3048,67*.16,north*.16
        yield ('Dachrand Nord − Süd','North − south roof edge'),2.25*.3048,0,(north-south)*.16
    else:
        raise ValueError(name)


if __name__=='__main__':
    from . import build
    for name in ('kemper','lovell'):
        print(name)
        for r in readout(getattr(build,name)(terrain=False),name):
            print(f"{r['feature']:34s} {r['reference']:6.2f} {r['measured']:3d} {r['residual']:+6.2f}")
        print('Reference / previous / current / residual (m)')
        for label,ref,old,new in comparison(getattr(build,name)(terrain=False),name):
            print(f"{label[1]:34s} {ref:7.3f} {old:7.3f} {new:7.3f} {new-ref:+7.3f}")
