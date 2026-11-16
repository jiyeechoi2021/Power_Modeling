"""Public export inventory, SHA-256 and unchanged earlier-study checks."""
import argparse
from analyze import S,sha,verify
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args();verify()
 out=S/'provenance/SHA256SUMS.txt';inv=S/'provenance/file_inventory.txt'
 files=sorted(set([f for f in S.rglob('*') if f.is_file() and '__pycache__' not in f.parts]+[out,inv]))
 listing=''.join(str(f.relative_to(S))+'\n' for f in files)
 if a.check:assert inv.read_text()==listing,'stale inventory'
 else:inv.write_text(listing)
 sums=''.join(sha(f)+'  '+str(f.relative_to(S))+'\n' for f in files if f!=out)
 if a.check:assert out.read_text()==sums,'changed artifact'
 else:out.write_text(sums)
 print('Public inventory',len(files),'SHA256 entries',len(files)-1,'verified' if a.check else 'generated')
