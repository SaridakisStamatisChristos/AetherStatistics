from fractions import Fraction as Q
from itertools import combinations
from math import comb, erfc, exp, isclose, log, sqrt


def mean(x):
    return sum(map(Q, x), Q(0)) / len(x)


def var(x, ddof=1):
    m = mean(x)
    return sum((Q(v)-m)**2 for v in x) / (len(x)-ddof)


def close(a, b, rel=1e-12, abs_=1e-14):
    assert isclose(a, b, rel_tol=rel, abs_tol=abs_), (a,b)


def verify():
    x=[1,2,3,4]
    assert mean(x)==Q(5,2) and var(x)==Q(5,3) and var(x,0)==Q(5,4)
    close(erfc(8/sqrt(2))/2, 6.2209605742718e-16, abs_=0)
    close(exp(-2), .1353352832366127)
    assert [comb(3,k)*Q(1,4)**k*Q(3,4)**(3-k) for k in range(4)] == [Q(i,64) for i in [27,27,9,1]]
    a,b=[1,2,3],[2,4,6]
    v1,v2=var(a)/len(a),var(b)/len(b)
    assert mean(a)-mean(b)==-2 and v1+v2==Q(5,3)
    assert (v1+v2)**2/(v1*v1/2+v2*v2/2)==Q(50,17)
    close(float(mean(a))/sqrt(float(var(a)/3)), 2*sqrt(3))
    assert sum(Q(comb(10,k),2**10) for k in range(11) if comb(10,k)<=comb(10,8))==Q(7,64)
    assert sum(Q((v-15)**2,15) for v in [10,20,20,10])==Q(20,3)
    # Fisher fixed margins: X=top-left cell, row and column totals are 30.
    fisher=sum(Q(comb(30,k)**2,comb(60,30)) for k in range(31) if comb(30,k)**2<=comb(30,10)**2)
    assert 0 < fisher < 1
    groups=[[0,1,2],[2,3,4]]; grand=mean([v for group in groups for v in group])
    ssb=sum(len(g)*(mean(g)-grand)**2 for g in groups)
    ssw=sum(sum((Q(v)-mean(g))**2 for v in g) for g in groups)
    assert (ssb,ssw,ssb/(ssw/4),ssb/(ssb+ssw))==(6,4,6,Q(3,5))
    p=[Q(1,100),Q(4,100),Q(3,100),Q(20,100)]
    idx=sorted(range(len(p)),key=lambda i:p[i]); m=len(p)
    holm=[Q(0)]*m; bh=[Q(0)]*m; running=Q(0)
    for j,i in enumerate(idx):
        running=max(running,min(Q(1),(m-j)*p[i])); holm[i]=running
    running=Q(1)
    for j in range(m-1,-1,-1):
        i=idx[j]; running=min(running,m*p[i]/(j+1)); bh[i]=running
    assert holm==[Q(4,100),Q(9,100),Q(9,100),Q(20,100)]
    assert bh==[Q(4,100),Q(4,75),Q(4,75),Q(20,100)]
    x,y=[0,1,2,3],[1,3,2,4]
    slope=sum((Q(i)-mean(x))*(Q(j)-mean(y)) for i,j in zip(x,y))/sum((Q(i)-mean(x))**2 for i in x)
    intercept=mean(y)-slope*mean(x)
    sse=sum((Q(j)-intercept-slope*i)**2 for i,j in zip(x,y))
    assert (intercept,slope,sse)==(Q(13,10),Q(4,5),Q(9,5))
    assert intercept+slope*Q(3,2)==Q(5,2)
    assert Q(1,5)-Q(1,3)**2==Q(4,45)
    assert mean([0,Q(1,4),1])==Q(5,12) and var([0,Q(1,4),1])==Q(13,48)
    assert Q(9,15)==Q(3,5) and Q(9*6,15*15*16)==Q(3,200)
    assert Q(8,6)==Q(4,3) and Q(8,36)==Q(2,9)
    assert 1/(Q(1,4)+3)==Q(4,13) and Q(4,13)*6==Q(24,13)
    assert Q(4,13)+1==Q(17,13)
    data=[1,2,3,4]; exceed=0; total=0
    for ids in combinations(range(4),2):
        left=[data[i] for i in ids]; right=[data[i] for i in range(4) if i not in ids]
        exceed+=abs(mean(left)-mean(right))>=2; total+=1
    assert (exceed,total)==(2,6)
    close(log(3),1.0986122886681098)
    assert Q(2+4,1+2)==2
    surv=Q(1); vals=[]
    for risk,event in [(3,1),(2,0),(1,1)]:
        surv*=1-Q(event,risk); vals.append(surv)
    assert vals==[Q(2,3),Q(2,3),0]
    weights=[Q(1),Q(1,4)]
    assert sum(w*y for w,y in zip(weights,[1,2]))/sum(weights)==Q(6,5)
    assert 1/sum(weights)==Q(4,5)
    assert Q(1,2)**2*2==Q(1,2) and 1+Q(1,2)**2==Q(5,4)
    assert 1/(1-Q(1,2)**2)==Q(4,3)
    print('Reference arithmetic: PASS; Fisher two-sided =',float(fisher))

if __name__=='__main__':
    verify()
