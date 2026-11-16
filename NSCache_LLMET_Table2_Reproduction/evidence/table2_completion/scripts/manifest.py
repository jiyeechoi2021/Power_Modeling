"""Private completion inventory; earlier manifest and files remain frozen."""
import argparse,hashlib,json
from pathlib import Path
from analyze import verify
N=Path(__file__).resolve().parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def snapshot(check=False):
 verify();out=N/'provenance/SHA256SUMS.txt';inv=N/'provenance/file_inventory.txt'
 files=sorted(set([p for p in N.rglob('*') if p.is_file() and '__pycache__' not in p.parts]+[out,inv]))
 listing=''.join(str(p.relative_to(N))+'\n' for p in files)
 if check:assert inv.read_text()==listing,'inventory changed'
 else:inv.write_text(listing)
 sums=''.join(sha(p)+'  '+str(p.relative_to(N))+'\n' for p in files if p!=out)
 if check:assert out.read_text()==sums,'artifact changed'
 else:out.write_text(sums)
 print('PRIVATE completion inventory',len(files),'digests',len(files)-1,'verified' if check else 'generated')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args();snapshot(a.check)
