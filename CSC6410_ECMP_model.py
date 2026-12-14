"""
AI-assisted mathematical model for ECMP traffic distribution.

Purpose: Calculate expected busiest-link share and path usage.
Logic: Evaluate possible flow allocations using multinomial probabilities.
Assumptions: Equal-sized flows and independent uniform path selection.
Testing: I ran the model in Ubuntu and verified the CSV results.
Limitations: Does not measure queue delays, packet loss, congestion
control or failover convergence time.
Fallback: Manually check simple cases with one flow or one path.

"""
from math import factorial
from fractions import Fraction
import csv
from pathlib import Path

def vectors(n,m):
    if m==1:
        yield (n,)
    else:
        for a in range(n+1):
            for rest in vectors(n-a,m-1):
                yield (a,)+rest

def expected(n,m):
    total=0; weighted=0; all_used=0
    for counts in vectors(n,m):
        denominator=1
        for c in counts: denominator *= factorial(c)
        weight=factorial(n)//denominator
        total+=weight
        weighted+=weight*max(counts)
        if min(counts)>0: all_used+=weight
    assert total==m**n
    return Fraction(weighted,total*n),Fraction(all_used,total)

if __name__=='__main__':
    assert expected(16,1)==(1,1)
    assert expected(1,4)==(1,0)
    out=Path(__file__).with_name('ECMP_model_results.csv')
    with out.open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['flows','eligible_paths','expected_busiest_percent','probability_all_used_percent','classification'])
        for n in [4,8,16,32]:
            for m in [1,2,3,4]:
                a,b=expected(n,m)
                row=[n,m,f'{float(a)*100:.4f}',f'{float(b)*100:.4f}','exact theoretical model']
                w.writerow(row); print(*row,sep=', ')
