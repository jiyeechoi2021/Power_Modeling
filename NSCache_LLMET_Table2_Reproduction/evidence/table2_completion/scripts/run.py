"""Six real executions; two per case, cases strictly A then B then C. PRIVATE."""
import hashlib,json,os,platform,signal,subprocess,time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from pathlib import Path
N=Path(__file__).resolve().parents[1];R=N.parent;P=R.parent/'Power_Modeling'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def verify():
 for name,h in json.loads((N/'provenance/protected_private.json').read_text()).items():assert sha(R/name)==h,'old private file changed '+name
 for name,h in json.loads((R/'provenance/protected_repository.json').read_text())['sha256'].items():assert sha(P/name)==h,'repository changed '+name
 assert sha(R/'build/nsc')==json.loads((R/'logs/build/metadata.json').read_text())['binary_sha256']
def run(c,repeat,timeout=1800):
 cfg=N/c['config'];cell=Path(c['cell']);assert sha(cfg)==c['config_sha256'] and sha(cell)==c['cell_sha256']
 case=N/'cases'/c['case'];attempt=case/'logs'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S.%fZ');attempt.mkdir();(attempt/'executed.cfg').write_bytes(cfg.read_bytes())
 env=dict(platform=platform.platform(),python=platform.python_version(),build_environment=str(R/'logs/build/environment.json'),build_environment_sha256=sha(R/'logs/build/environment.json'),source_commit='2fdcbf093f806bc9a28964aca8402c42738d58e5')
 (attempt/'environment.json').write_text(json.dumps(env,indent=2)+'\n')
 cmd=['/usr/bin/prlimit','--as=4294967296','--',str(R/'build/nsc'),str(attempt/'executed.cfg')]
 meta=dict(c,repeat=repeat,command=cmd,cwd=str(case/'runtime'),started_utc=datetime.now(timezone.utc).isoformat(),timeout_seconds=timeout,address_space_limit_bytes=4294967296,binary_sha256=sha(R/'build/nsc'),environment_sha256=sha(attempt/'environment.json'),status='RUNNING',independent_execution=True)
 (attempt/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n');start=time.monotonic();timed=False
 with (attempt/'stdout.log').open('wb') as out,(attempt/'stderr.log').open('wb') as err:
  proc=subprocess.Popen(cmd,cwd=case/'runtime',stdout=out,stderr=err,start_new_session=True)
  while True:
   pid,status,usage=os.wait4(proc.pid,os.WNOHANG)
   if pid:break
   if time.monotonic()-start>timeout and not timed:os.killpg(proc.pid,signal.SIGKILL);timed=True
   time.sleep(.2)
  proc.returncode=os.waitstatus_to_exitcode(status)
 raw=(attempt/'stdout.log').read_text(errors='replace');meta.update(returncode=proc.returncode,elapsed_seconds=time.monotonic()-start,max_rss_kib=usage.ru_maxrss,user_cpu_seconds=usage.ru_utime,system_cpu_seconds=usage.ru_stime,finished_utc=datetime.now(timezone.utc).isoformat(),stdout_sha256=sha(attempt/'stdout.log'),stderr_sha256=sha(attempt/'stderr.log'),status='TIMEOUT' if timed else 'FINISHED' if proc.returncode==0 and 'Finished!' in raw else 'FAILED')
 (attempt/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n');print(c['case'],repeat,meta['status'],round(meta['elapsed_seconds'],2),flush=True);return meta
if __name__=='__main__':
 import fcntl
 with (N/'runner.lock').open('w') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX);verify();cases=json.loads((N/'provenance/cases.json').read_text());assert [c['case'] for c in cases]==['A','B','C']
  for c in cases:
   assert not list((N/'cases'/c['case']/'logs').glob('*/metadata.json')),'already attempted; no implicit resume or extra run'
   with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(lambda i:run(c,i),(1,2)))
  verify()
