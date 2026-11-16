"""Only one authorized RAM condition, independent repeat; no resume or sweeps."""
import argparse,hashlib,json,os,signal,subprocess,time
from datetime import datetime,timezone
from pathlib import Path
R=Path(__file__).resolve().parents[1];P=R.parent/'Power_Modeling'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def run(timeout=1800):
 import fcntl
 with (R/'runtime/runner.lock').open('w') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  cfg=R/'configs/author_transcribed_3nm_64MiB_RAM.cfg';cell=P/'NSCache_Experiment_DB/configs/New_Configs/SRAM_cell_3nm.cell';binary=R/'build/nsc'
  target=R/'runtime/config/New_Configs/SRAM_cell_3nm.cell'
  if target.exists():assert target.read_bytes()==cell.read_bytes()
  else:target.write_bytes(cell.read_bytes())
  text=cfg.read_text();assert '-DesignTarget: RAM' in text and '-Capacity (MB): 64' in text and '-WordWidth (bit): 16384' in text and '-ProcessNode: 3' in text and '-OptimizationTarget: ReadLatency' in text
  assert '-ForceBank' not in text and '-ViewQuantization' not in text
  source=json.loads((R/'provenance/source_identity.json').read_text())
  for f in source['files']:assert sha(P/'NSCache_Experiment_DB'/f['file'])==f['sha256']
  attempt=R/'logs'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S.%fZ');attempt.mkdir()
  (attempt/'executed.cfg').write_bytes(cfg.read_bytes());(attempt/'environment.json').write_bytes((R/'logs/build/environment.json').read_bytes())
  cmd=[str(binary),str(attempt/'executed.cfg')]
  meta=dict(command=cmd,cwd=str(R/'runtime'),started_utc=datetime.now(timezone.utc).isoformat(),source_commit=source['upstream_commit'],repository_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=P,text=True).strip(),config_sha256=sha(cfg),cell_sha256=sha(cell),binary_sha256=sha(binary),environment_sha256=sha(attempt/'environment.json'),timeout_seconds=timeout,status='RUNNING',provenance='user transcription of non-public author correspondence; original attachment/source revision unavailable',cell_path=str(target),configuration='3nm 64MiB RAM 16384bit ReadLatency; no forced bank geometry')
  (attempt/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n');start=time.monotonic();timed=False
  with (attempt/'stdout.log').open('wb') as out,(attempt/'stderr.log').open('wb') as err:
   proc=subprocess.Popen(cmd,cwd=R/'runtime',stdout=out,stderr=err,start_new_session=True)
   while True:
    pid,status,usage=os.wait4(proc.pid,os.WNOHANG)
    if pid:break
    if time.monotonic()-start>timeout and not timed:os.killpg(proc.pid,signal.SIGKILL);timed=True
    time.sleep(.2)
   code=os.waitstatus_to_exitcode(status);proc.returncode=code
  raw=(attempt/'stdout.log').read_text(errors='replace')
  meta.update(returncode=code,elapsed_seconds=time.monotonic()-start,max_rss_kib=usage.ru_maxrss,user_cpu_seconds=usage.ru_utime,system_cpu_seconds=usage.ru_stime,finished_utc=datetime.now(timezone.utc).isoformat(),stdout_sha256=sha(attempt/'stdout.log'),stderr_sha256=sha(attempt/'stderr.log'),status='TIMEOUT' if timed else 'FINISHED' if code==0 and 'Finished!' in raw else 'FAILED')
  (attempt/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n');print(meta['status'],meta['elapsed_seconds'],'s',attempt.name,flush=True);return meta
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--timeout',type=float,default=1800);a=p.parse_args();assert a.timeout>0
 raise SystemExit(0 if run(a.timeout)['status']=='FINISHED' else 1)
