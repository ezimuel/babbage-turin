"""Reproduce the hypothetical arithmetic traces in the revised manuscript.
Uses exact rational arithmetic; not a mechanical Analytical Engine simulator.
Run: python reconstruct_traces.py (creates trace CSVs alongside this file).
"""
from fractions import Fraction as F
from decimal import Decimal, localcontext
from collections import Counter, deque
from pathlib import Path
import csv

PI=F('3.1415926535897932384')
KNOWN={1:'?',2:'-',3:'-',4:'-',5:'/',6:'+',7:'/',8:'/',9:'/',10:'-',11:'/',12:'+',13:'/',14:'/',15:'/',16:'/',17:'?',18:'/',19:'/',20:'+',21:'/',22:'-R',23:'?',27:'-R',28:'/'}
ASSIGNED={1:'-',17:'+',23:'+'}

def decimal(x, places=12):
    with localcontext() as c:
        c.prec=80
        return f'{Decimal(x.numerator)/Decimal(x.denominator):.{places}f}'

class Trace:
    def __init__(self,name,inputs):
        self.name=name; self.inputs={k:F(v) for k,v in inputs.items()}; self.store=self.inputs.copy(); self.rows=[]
        self.available={op:deque(k for k,v in KNOWN.items() if ASSIGNED.get(k,v) in (('-', '-R') if op=='-' else (op,))) for op in ('/','+','-')}
    def step(self,op,a,b,desc,card=None):
        if card is None: card=self.available[op].popleft()
        else: self.available[op].remove(card)
        assert ASSIGNED.get(card,KNOWN[card]) in (('-', '-R') if op=='-' else (op,))
        x,y=self.store[a],self.store[b]
        v={'/':lambda:x/y,'+':lambda:x+y,'-':lambda:x-y}[op]()
        dest=20+len(self.rows); assert dest not in self.store
        self.store[dest]=v
        self.rows.append(dict(step=len(self.rows)+1,card=card,operation=op,classification=KNOWN[card],left=a,right=b,destination=dest,result=v,description=desc))
        return dest
    def counts(self):return Counter(r['operation'] for r in self.rows)
    def result(self):return self.rows[-1]['result']
    def unused(self):return sorted(set(KNOWN)-{r['card'] for r in self.rows})
    def write(self,path):
        with path.open('w',newline='') as f:
            w=csv.writer(f); w.writerow(['step','card','observed_class','assumed_arithmetic','left_column','right_column','destination_column','exact_result','decimal_result','description'])
            for r in self.rows: w.writerow([r['step'],r['card'],r['classification'],r['operation'],f"V{r['left']}",f"V{r['right']}",f"V{r['destination']}",str(r['result']),decimal(r['result'],20),r['description']])
        with path.with_name(path.stem+'_inputs.csv').open('w',newline='') as f:
            w=csv.writer(f);w.writerow(['column','exact_initial_value']);w.writerows((f'V{k}',str(v)) for k,v in self.inputs.items())

def build():
    # H1: separate reciprocal terms; V14 is a second copy of unity.
    a=Trace('H1_direct',{0:1,1:4,2:PI,**{j+2:2*j+1 for j in range(1,12)},14:1})
    s=a.step('/',0,14,'First reciprocal')
    for j in range(1,12):
        t=a.step('/',0,j+2,f'Reciprocal {j+1}')
        s=a.step('-' if j%2 else '+',s,t,f'Partial sum {j+1}')
    ref=a.step('/',2,1,'Reference pi/4'); a.step('-',ref,s,'Signed reference discrepancy')
    S=a.store[s]
    assert S==sum((F((-1)**j,2*j+1) for j in range(12)),F(0))
    # H2: six terms per arctangent, with tabulated denominators.
    b=Trace('H2_split',{0:1,1:4,2:PI,**{3+6*m+j:(2*j+1)*q**(2*j+1) for m,q in enumerate((2,3)) for j in range(6)}})
    sums=[]
    for m,q in enumerate((2,3)):
        t=b.step('/',0,3+6*m,f'First term for arctan(1/{q})'); p=t
        for j in range(1,6):
            t=b.step('/',0,3+6*m+j,f'Term {j+1} for arctan(1/{q})')
            p=b.step('-' if j%2 else '+',p,t,f'Partial sum for arctan(1/{q})')
        sums.append(p)
    t=b.step('+',*sums,'Combine two arctangent sums'); ref=b.step('/',2,1,'Reference pi/4'); b.step('-',ref,t,'Signed reference discrepancy')
    T=b.store[t]
    assert T==sum((F((-1)**j,(2*j+1)*q**(2*j+1)) for q in (2,3) for j in range(6)),F(0))
    # H3: pair terms, scaled to pi, preserving current card-number order.
    c=Trace('H3_ordered_pairs',{0:2,1:4,2:8,3:PI,**{4+j:4*j+3 for j in range(6)}})
    def st(card,op,x,y,desc):return c.step(op,x,y,desc,card)
    d1=st(1,'-',4,0,'Denominator 1');d2=st(2,'-',5,0,'Denominator 5');d3=st(3,'-',6,0,'Denominator 9');d4=st(4,'-',7,0,'Denominator 13')
    u1=st(5,'/',2,d1,'First division of pair 1');d5=st(6,'+',7,0,'Denominator 17');p1=st(7,'/',u1,4,'Pair 1');u2=st(8,'/',2,d2,'First division of pair 2');p2=st(9,'/',u2,5,'Pair 2');d6=st(10,'-',9,0,'Denominator 21')
    u3=st(11,'/',2,d3,'First division of pair 3');p12=st(12,'+',p1,p2,'Sum of pairs 1 and 2');p3=st(13,'/',u3,6,'Pair 3');u4=st(14,'/',2,d4,'First division of pair 4');p4=st(15,'/',u4,7,'Pair 4');u5=st(16,'/',2,d5,'First division of pair 5');p123=st(17,'+',p12,p3,'Sum of pairs 1 to 3');p5=st(18,'/',u5,8,'Pair 5');u6=st(19,'/',2,d6,'First division of pair 6');p1234=st(20,'+',p123,p4,'Sum of pairs 1 to 4');p6=st(21,'/',u6,9,'Pair 6');res=st(22,'-',3,p1234,'Reference less first four pairs');p56=st(23,'+',p5,p6,'Sum of pairs 5 and 6');e=st(27,'-',res,p56,'Signed discrepancy on pi scale');st(28,'/',e,1,'Signed discrepancy on pi/4 scale')
    assert c.result()==a.result()
    assert [r['card'] for r in c.rows]==list(KNOWN)
    # H4: Wallis, six factors, two divisions per factor; deliberately incomplete fit.
    d=Trace('H4a_wallis_preloaded',{0:2,1:1,2:4,3:PI,**{4+j:4*(j+1)**2 for j in range(6)}})
    w=0
    for j in range(6):
        denom=d.step('-',4+j,1,f'Wallis denominator {j+1}')
        q=d.step('/',denom,4+j,f'Reciprocal Wallis factor {j+1}')
        w=d.step('/',w,q,f'Wallis product through factor {j+1}')
    W=d.store[w]; e=d.step('-',3,w,'Signed discrepancy on pi scale');d.step('/',e,2,'Signed discrepancy on pi/4 scale')
    expected=F(2)
    for j in range(1,7):expected*=F(4*j*j,4*j*j-1)
    assert W==expected
    # H4b: Wallis, generating squared numerators from tabulated first differences.
    f=Trace('H4b_wallis_differences',{0:2,1:1,2:4,3:PI,**{j+2:8*j-4 for j in range(2,7)}})
    w=0; square=2
    for j in range(1,7):
        if j>1:
            square=f.step('+',square,j+2,f'Generate square {j} from first difference')
            assert f.store[square]==4*j*j
        denom=f.step('-',square,1,f'Wallis denominator {j}')
        q=f.step('/',denom,square,f'Reciprocal Wallis factor {j}')
        w=f.step('/',w,q,f'Wallis product through factor {j}')
    assert f.store[w]==W
    e=f.step('-',3,w,'Signed discrepancy on pi scale');f.step('/',e,2,'Signed discrepancy on pi/4 scale')
    assert f.result()==d.result()
    for tr in (a,b,c,f):assert tr.counts()==Counter({'/':13,'+':5,'-':7}) and not tr.unused()
    assert d.counts()==Counter({'/':13,'-':7}) and d.unused()==[6,12,17,20,23]
    return (a,b,c,d,f),(S,T,W)

if __name__=='__main__':
    traces,values=build();root=Path(__file__).resolve().parent
    for t in traces:
        t.write(root/(t.name+'.csv'))
        print(t.name, t.counts(), 'unused', t.unused(), 'error',decimal(t.result(),20))
    for x in values:print(x,decimal(x,20))
