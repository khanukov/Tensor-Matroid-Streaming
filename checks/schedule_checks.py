"""Exact local checks and numerical constants for the order arguments."""
from itertools import product, combinations
from fractions import Fraction as F
from math import exp, log, ceil, log2
if not __debug__: raise SystemExit("Assertions required")

def restrictions():
    tested=0
    for k in range(1,4):
        for f in range(256):
            mass=F(f.bit_count(),8)
            outcome=[]
            for subset in combinations(range(3),k):
                mask=sum(1<<x for x in subset)
                for value in range(8):
                    if value & ~mask:continue
                    hits=sum((f>>x)&1 for x in range(8) if (x&mask)==value)
                    outcome.append(F(hits,2**(3-k)))
            assert sum(outcome)==mass*len(outcome)
            assert sum((p-mass)**2 for p in outcome)<=len(outcome)*F(k,3)*mass*(1-mass)
            tested+=1
    print("Uniform restrictions on the binary 3-cube:",tested,"exact variance comparisons")

def fiber_and_flags():
    # All binary linear surjections 3 -> 1, 3 chunks, q=2.
    # Two values of the padding bit give up to 2 visits with arbitrary overlap.
    js=[(),(0,),(1,),(2,),(0,1),(0,2),(1,2)]
    checked=restored=0
    for color in product(range(2),repeat=3):
        def weights(x,b,c):
            J=js[(3*x+b+x*b)%7]
            return F(2**len(J),4)*all(color[i]==c for i in J)
        pts=list(product(range(8),range(2)))
        D={z:[weights(*z,c) for c in range(2)] for z in pts}
        base=[sum(D[z][c] for z in pts)/16 for c in range(2)]
        dev=[F(0),F(0)]
        for P in range(1,8):
            fibers=[[z for z in pts if ((z[0]&P).bit_count()%2)==u] for u in range(2)]
            means=[[sum(D[z][c] for z in f)/len(f) for c in range(2)] for f in fibers]
            w=list(map(min,zip(*means)))
            assert sum(w)<=1
            for c in range(2):dev[c]+=max(abs(m[c]-base[c]) for m in means)/7
            for f,p in zip(fibers,means):
                weights_by_outcome=[]
                for z in f:
                    d=[w[c]*D[z][c]/p[c] if p[c] else F(0) for c in range(2)]
                    d.append(1-sum(d))
                    assert min(d)>=0 and sum(d)==1
                    weights_by_outcome.append(d)
                    restored+=1
                assert [sum(v)/len(f) for v in zip(*weights_by_outcome)]==w+[1-sum(w)]
                checked+=1
        assert max(dev)**2<=F(1,2)
    print("Flag laws:",checked,"fibers and",restored,"restored atom densities")

def constants():
    assert (F(31,32)-F(2,3))**2/(2*F(31,32))>F(1,22)
    assert 192*576**2 < 2**96
    assert F(1,3)-F(265,1000)-F(1,16)>0
    assert F(1143,10000)/F(1166,10000)+F(4,10000)<1
    assert F(14,100)>F(5,36)
    assert F(1,2)*4**2*F(8,25)**3 < 4*(2-6*F(8,25))*(1-F(3,2)*F(8,25)**2)
    # Floating checks below only reproduce the numerical estimates in Appendix C.
    t=19129; k=1728; b=k//3; sig=log(10/7)/(2*log(25/8))
    assert t==11*(k+ceil(log2(k+1))) and b==576
    assert exp(-t/2420)<.0004 and (2**20)**(-sig)<.1143
    error=2**(-192)+2*exp(-b/132)+2**(-30)
    assert error<1/32
    print("Triangle: t=%d, k=%d, b=%d, sigma=%.10f, L^(-sigma)=%.10f, TV <= %.10f"%(t,k,b,sig,(2**20)**(-sig),error))

if __name__=="__main__":
    restrictions()
    fiber_and_flags()
    constants()
