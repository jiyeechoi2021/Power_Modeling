"""Private build: public source read-only; objects and evidence outside repository."""
import hashlib,json,platform,subprocess,time
from datetime import datetime,timezone
from pathlib import Path
R=Path(__file__).resolve().parents[1];P=R.parent/'Power_Modeling'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
cmd=['make','-C',str(P/'NSCache_Experiment_DB/source'),'-j','2',f'target={R}/build/nsc',f'OUTDIR={R}/build/obj']
env=dict(platform=platform.platform(),machine=platform.machine(),python=platform.python_version(),compiler=subprocess.check_output(['g++','--version'],text=True),make=subprocess.check_output(['make','--version'],text=True),build_command=cmd,flags='-std=c++17 -Wall -O3 -mtune=native',source_commit='2fdcbf093f806bc9a28964aca8402c42738d58e5',repository_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=P,text=True).strip(),started_utc=datetime.now(timezone.utc).isoformat())
(R/'logs/build/environment.json').write_text(json.dumps(env,indent=2)+'\n')
start=time.monotonic()
with (R/'logs/build/stdout.log').open('wb') as out,(R/'logs/build/stderr.log').open('wb') as err:result=subprocess.run(cmd,stdout=out,stderr=err)
meta=dict(returncode=result.returncode,elapsed_seconds=time.monotonic()-start,command=cmd,finished_utc=datetime.now(timezone.utc).isoformat(),stdout_sha256=sha(R/'logs/build/stdout.log'),stderr_sha256=sha(R/'logs/build/stderr.log'))
if result.returncode==0:meta['binary_sha256']=sha(R/'build/nsc')
(R/'logs/build/metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
print('Build exit',result.returncode,'binary',meta.get('binary_sha256'));raise SystemExit(result.returncode)
