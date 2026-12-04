"""Read-only verification of published media, not Instagram publishing."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from zoneinfo import ZoneInfo
import requests, hashlib, json

R=Path(__file__).resolve().parents[2]
TASKS=[(n,i) for n in (319,320,321) for i in range(1,12)]+[(318,11)]

def check(item):
    n,i=item;p=next((R/'render/posts').glob(f'{n}-*'))/f'{i:02d}.jpg'
    u=f'https://week-ends.github.io/hypefi-media/hypefi-{n}/{i:02d}.jpg'
    expected=hashlib.sha256(p.read_bytes()).hexdigest()
    result=dict(post=n,slide=i,url=u,local_sha256=expected,checked=datetime.now(ZoneInfo('Asia/Seoul')).isoformat(timespec='seconds'))
    try:
        response=requests.get(u,timeout=30)
        actual=hashlib.sha256(response.content).hexdigest()
        result.update(status=response.status_code,remote_sha256=actual,match=response.status_code==200 and actual==expected)
    except Exception as exc:result.update(match=False,error=str(exc))
    return result

if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=6) as pool: results=list(pool.map(check,TASKS))
    dest=R/'research/hypefi-premium-evidence-2026-12-05/remote-checks.json'
    dest.write_text(json.dumps(results,ensure_ascii=False,indent=2))
    for n in (319,320,321,318):
        subset=[r for r in results if r['post']==n]
        print(n,'PASS',sum(bool(r['match']) for r in subset),'/',len(subset), 'HTTP',sorted(set(r.get('status',0) for r in subset)))
    raise SystemExit(0 if all(r['match'] for r in results) else 1)
