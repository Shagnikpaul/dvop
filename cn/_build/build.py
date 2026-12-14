import os,re,glob,html,sys
from topics import TOPICS
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC=os.path.join(ROOT,"_build","src")
TR=r"E:\fruit\transcripts"
# video map
vids={}
for f in os.listdir(TR):
    m=re.match(r"(\d+) - (.*?) - CompTIA Network\+ N10-009 - ([\d.]+)\.txt$",f)
    if m: vids[int(m.group(1))]=(m.group(2),m.group(3),f)
N=len(TOPICS)
def fn(i): return f"{i+1:02d}-{TOPICS[i][0]}.html"
def vidbox(i):
    slug,title,kind,vs,desc=TOPICS[i]
    if kind=="S":
        return '<div class="videos supp"><b>Supplementary topic</b> — not part of Professor Messer\'s playlist. Added because it is important for DevOps and cloud work.</div>'
    rows="; ".join(f'<b>Video {v}</b>: {html.escape(vids[v][0])} <span class="badge">Objective {vids[v][1]}</span>' for v in vs)
    return f'<div class="videos"><b>Professor Messer videos covered:</b> {rows}</div>'
def build_page(i):
    slug,title,kind,vs,desc=TOPICS[i]
    p=os.path.join(SRC,fn(i))
    if not os.path.exists(p): return False
    body=open(p,encoding="utf-8").read()
    # auto ids for h2 and toc
    toc=[];cnt=[0]
    def h2(m):
        t=m.group(1); cnt[0]+=1; id_=f"s{cnt[0]}"
        toc.append((id_,re.sub("<.*?>","",t))); return f'<h2 id="{id_}">{t}</h2>'
    body=re.sub(r"<h2>(.*?)</h2>",h2,body,flags=re.S)
    tochtml='<nav class="toc" aria-label="On this page"><b>On this page</b><ol>'+"".join(f'<li><a href="#{a}">{html.escape(b)}</a></li>' for a,b in toc)+'</ol></nav>'
    prev=f'<a href="{fn(i-1)}"><small>← Previous topic</small>{TOPICS[i-1][1]}</a>' if i>0 else '<a href="../index.html"><small>← Start</small>Back to index</a>'
    nxt=f'<a class="next" href="{fn(i+1)}"><small>Next topic →</small>{TOPICS[i+1][1]}</a>' if i<N-1 else '<a class="next" href="../index.html"><small>Finished →</small>Back to index</a>'
    badge='<span class="badge s">Supplementary</span>' if kind=="S" else '<span class="badge o">Professor Messer</span>'
    out=f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(re.sub("<.*?>","",title))} — Computer Networking Notes</title>
<link rel="stylesheet" href="../style.css"></head><body>
<div class="topbar"><a href="../index.html">☰ Index</a><span class="mid">Topic {i+1} of {N}</span><span><a href="{fn(i-1) if i>0 else '../index.html'}">‹ Prev</a> &nbsp; <a href="{fn(i+1) if i<N-1 else '../index.html'}">Next ›</a></span></div>
<main>
<div class="eyebrow">Topic {i+1:02d} {badge}</div>
<h1>{title}</h1>
{vidbox(i)}
{tochtml}
{body}
<div class="pager">{prev}{nxt}</div>
</main></body></html>'''
    open(os.path.join(ROOT,"topics",fn(i)),"w",encoding="utf-8").write(out)
    return True
def build_index():
    o=sum(1 for t in TOPICS if t[2]=="O"); s=N-o
    rows=""
    for i,t in enumerate(TOPICS):
        slug,title,kind,vs,desc=t
        vtxt=", ".join(map(str,vs)) if vs else "—"
        cat='<span class="cat-o">Original</span>' if kind=="O" else '<span class="cat-s">Supplementary</span>'
        rows+=f'<tr><td>{i+1}</td><td><a href="topics/{fn(i)}">{title}</a><br><span style="color:var(--muted)">{desc}</span></td><td>{vtxt}</td><td>{cat}</td><td><a href="topics/{fn(i)}">Open notes →</a></td></tr>\n'
    page=f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Computer Networking Notes for DevOps</title><link rel="stylesheet" href="style.css"></head><body>
<main>
<div class="hero"><div class="eyebrow">Revision notes</div><h1>Computer Networking Notes for DevOps &amp; Cloud Engineers</h1>
<p>Beginner-friendly revision notes built from Professor Messer's CompTIA Network+ (N10-009) playlist, expanded with the networking knowledge a DevOps or cloud engineer needs: subnet design, DNS, TLS, load balancing, cloud firewalls and Linux troubleshooting. Every page is self-contained and works offline.</p></div>
<div class="stats"><div><b>{N}</b><span>topic pages</span></div><div><b>{len(vids)}</b><span>playlist videos covered</span></div><div><b>{o}</b><span>original topic pages</span></div><div><b>{s}</b><span>supplementary pages</span></div></div>
<h2>How to use these notes</h2>
<p>Follow the pages in order the first time; later, jump to a topic and read its <em>Quick revision summary</em>. Pages marked <span class="cat-o">Original</span> follow the Professor Messer videos listed in the table (several related videos are merged into one page). Pages marked <span class="cat-s">Supplementary</span> are additions for DevOps relevance and sit after the original material they build on.</p>
<h2>All topics</h2>
<table class="idx"><thead><tr><th>No.</th><th>Topic</th><th>Professor Messer Videos</th><th>Category</th><th>Notes</th></tr></thead><tbody>
{rows}</tbody></table>
<p style="color:var(--muted);font-size:.9rem">The full video-to-page mapping, with transcript filenames, is in <a href="content-map.md">content-map.md</a>.</p>
</main></body></html>'''
    open(os.path.join(ROOT,"index.html"),"w",encoding="utf-8").write(page)
def build_map():
    L=["# Content Map","","Mapping between Professor Messer videos (transcripts), topic pages and supplementary pages.","",
       "| Page | Topic | Kind | Video No. | Video title | Objective | Transcript file |","|---|---|---|---|---|---|---|"]
    for i,t in enumerate(TOPICS):
        slug,title,kind,vs,desc=t
        if not vs: L.append(f"| topics/{fn(i)} | {title} | Supplementary | — | — | — | — |")
        for v in vs: L.append(f"| topics/{fn(i)} | {title} | Original | {v} | {vids[v][0]} | {vids[v][1]} | {vids[v][2]} |")
    used=sorted(v for t in TOPICS for v in t[3])
    L+=["",f"Coverage check: {len(used)} videos mapped, {len(vids)} transcripts found, missing = {sorted(set(vids)-set(used))}, duplicates = {len(used)-len(set(used))}."]
    open(os.path.join(ROOT,"content-map.md"),"w",encoding="utf-8").write("\n".join(L)+"\n")
if __name__=="__main__":
    built=[i for i in range(N) if build_page(i)]
    build_index();build_map()
    print("built",len(built),"of",N,"missing:",[fn(i) for i in range(N) if i not in built])
