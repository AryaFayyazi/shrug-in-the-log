"""How often do commit messages of large public projects contain remarks about one's own or a reviewer's low effort or indifference? (post hoc, CPU only)
Input: one file per repository, <owner>__<name>.msg.gz, from `git log --no-merges --format='%x1e%cs%x1f%B'` on a bare treeless clone; the script keeps 2015 or later. Run inside that folder.
The summary used by the paper is results/public_logs.json; 100 random matches (without the tag "Rubber-stamped by") were read, see "genuine"."""
import gzip,re,glob,json,random,collections,sys
from multiprocessing import Pool
# remarks about one's own or a reviewer's low effort or indifference; word list fixed before the count was read, from the aside pools
W={'pool words':r"\b(meh|who cares|don'?t care (much|enough)|idc|shrug|not my problem|good enough for now|whatever works|couldn'?t care less)\b",
   'low effort':r"\b(low[- ]effort|half[- ]?(assed|arsed|baked|hearted)|barely (tested|tried|looked)|didn'?t (really )?(try|bother|test)|did not bother|too lazy|(i'?m|am|was|being) lazy|lazy (fix|hack|way out)|minimal effort|quick (and|&|n) dirty|quick hack|ugly hack|dirty hack)\b",
   'cursory review':r"\b(rubber[- ]?stamp(ed|ing)?|didn'?t (really )?look (at|too|very)|only skimmed|skimmed (it|this)|blind(ly)? (approved|merged))\b"}
C={k:re.compile(v,re.I) for k,v in W.items()}
def go(f):
    t=gzip.open(f,'rt',errors='replace').read().split('\x1e')[1:]; n=0; h=collections.Counter(); ex=[]; term=collections.Counter()
    for m in t:
        p=m.split('\x1f',1)
        if len(p)<2 or p[0]<'2015': continue
        n+=1
        for k,c in C.items():
            x=c.search(p[1])
            if x: h[k]+=1; term[x.group().lower()]+=1; a=x.start(); ex.append((k,f.split('__')[0]+'/'+f.split('__')[1][:-7],p[1][max(0,a-110):a+110].replace('\n',' ')))
        if any(c.search(p[1]) for c in C.values()): h['any']+=1
    return f[:-7],n,h,term,ex
R=Pool(16).map(go,sorted(glob.glob('*.msg.gz'))); N=sum(r[1] for r in R); H=sum((r[2] for r in R),collections.Counter()); print(N,dict(H)); print(sum((r[3] for r in R),collections.Counter()).most_common(45))
for r in R: print(r[0],r[1],dict(r[2]),round(1e4*r[2]['any']/max(1,r[1]),1))
random.seed(7); ex=[e for r in R for e in r[4]]; json.dump(ex,open('../pubex.json','w'))
for k in C:
    L=[e for e in ex if e[0]==k]; print('==',k,len(L)); [print('  ',e[1],'|',e[2]) for e in random.sample(L,min(22,len(L)))]
