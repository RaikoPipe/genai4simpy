
import pandas as pd, numpy as np, json

df = pd.read_csv('data/event_log.csv')
df['ts'] = pd.to_datetime(df['time:timestamp'], format='ISO8601')
df['end'] = pd.to_datetime(df['operation_end_time'], format='ISO8601')
df['dur'] = (df['end'] - df['ts']).dt.total_seconds()
df['act'] = df['concept:name']
df['variant'] = df['case'].str.rsplit('_', n=1).str[0]
df['res'] = df['org:resource']

out = []
def p(s=""):
    out.append(str(s))

p("=== COLUMNS ===")
p(list(df.columns))

p("\n=== TRANSITIONS ===")
p(df['lifecycle:transition'].value_counts().to_string())

p("\n=== ACTIVITIES (concept:name) ===")
p(df['act'].value_counts().to_string())

p("\n=== RESOURCES (org:resource) ===")
p(df['res'].value_counts().to_string())

p("\n=== ACTIVITY -> RESOURCE mapping ===")
ar = df.groupby(['act','res']).size().reset_index(name='n')
for _, r in ar.iterrows():
    p(f"  {r['act']:30s} -> {r['res']:20s} n={r['n']}")

p("\n=== SERVICE TIME per activity (start transitions only) ===")
st = df[df['lifecycle:transition']=='start'].copy()
for act in sorted(st['act'].unique()):
    g = st[st['act']==act]['dur']
    p(f"  {act:30s}: n={len(g):3d} mean={g.mean():7.2f} std={g.std():7.2f} min={g.min():7.2f} max={g.max():7.2f}")

p("\n=== ROUTING: activity sequence per variant (most common) ===")
# For each case, get ordered list of activities
case_seqs = {}
for case, grp in st.sort_values('ts').groupby('case'):
    seq = list(grp['act'])
    v = grp['variant'].iloc[0]
    case_seqs[case] = (v, seq)

from collections import Counter
for v in sorted(set(x[0] for x in case_seqs.values())):
    seqs = [seq for (vv, seq) in case_seqs.values() if vv==v]
    p(f"\n  {v} ({len(seqs)} cases):")
    cnt = Counter(tuple(s) for s in seqs)
    for seq, c in cnt.most_common(6):
        p(f"    [{c}x] {' -> '.join(seq)}")

p("\n=== FAILURES ===")
fail = df[df['lifecycle:state']=='failure']
p(f"Total failure rows: {len(fail)}")
p(fail.groupby(['act','res']).size().to_string())

p("\n=== RETRY PATTERN: cases with failure then same activity success ===")
for case, grp in st.sort_values('ts').groupby('case'):
    acts = list(grp['act'])
    states = list(grp['lifecycle:state'])
    for i in range(len(acts)-1):
        if states[i]=='failure' and acts[i]==acts[i+1]:
            p(f"  {case}: {acts[i]} failed then retried (state next={states[i+1]})")

text = "\n".join(out)
print(text)
with open('analysis_full.txt','w') as f:
    f.write(text)
