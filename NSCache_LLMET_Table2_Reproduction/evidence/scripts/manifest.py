"""Private SHA-256 inventory; no repository writes."""
import argparse,hashlib,json
from pathlib import Path
from analyze import load
R=Path(__file__).resolve().parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def manifest(check=False):
 load()
 meta=json.loads((R/'logs/build/metadata.json').read_text())
 if (R/'build/nsc').exists():assert sha(R/'build/nsc')==meta['binary_sha256'],'binary changed'
 cached=R/'runtime/config/New_Configs/SRAM_cell_3nm.cell'
 if cached.exists():assert sha(cached)==json.loads((R/'provenance/input_provenance.json').read_text())['cell_sha256'],'runtime cell changed'
 out=R/'provenance/SHA256SUMS.txt';inv=R/'provenance/file_inventory.txt'
 files=sorted(set([p for p in R.rglob('*') if p.is_file() and p.relative_to(R).parts[0] not in ('build','runtime') and '__pycache__' not in p.relative_to(R).parts]+[out,inv]))
 assert not any(p.is_symlink() for p in files)
 inventory=''.join(str(p.relative_to(R))+'\n' for p in files)
 if check:assert inv.read_text()==inventory,'stale inventory'
 else:inv.write_text(inventory)
 sums=''.join(sha(p)+'  '+str(p.relative_to(R))+'\n' for p in files if p!=out)
 if check:assert out.read_text()==sums,'hash mismatch'
 else:out.write_text(sums)
 print('PRIVATE inventory',len(files),'SHA-256 entries',len(files)-1,'verified' if check else 'generated')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args();manifest(a.check)
