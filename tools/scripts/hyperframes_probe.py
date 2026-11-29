"""Official Skills launcher, local renderer only, one worker, measured process tree."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import time
import psutil
from tools.common import ROOT, atomic_json, executable

def run(action):
    out = ROOT/'artifacts/batch01'
    if action=='render' and (out/'hyperframes-vi.mp4').exists():
        raise FileExistsError('P1-R render already exists; preserve it and use a new approved run directory')
    env = os.environ.copy()
    env.update({'HYPERFRAMES_NO_TELEMETRY':'1','DO_NOT_TRACK':'1',
        'HYPERFRAMES_NO_UPDATE_CHECK':'1','HYPERFRAMES_SKIP_SKILLS':'1',
        'HYPERFRAMES_FFMPEG_PATH':executable('ffmpeg'),
        'HYPERFRAMES_FFPROBE_PATH':executable('ffprobe'),
        'PUPPETEER_EXECUTABLE_PATH':r'C:\Program Files\Google\Chrome\Application\chrome.exe'})
    command = [shutil.which('node'),str(ROOT/'.agents/skills/hyperframes/scripts/plugin-cli.mjs'),
        '--cli-version','0.9.106', action]
    if action in ('check','render','snapshot','preview'):
        command += [str(out/'hyperframes')]
    if action=='render':
        command += ['--workers','1','--fps','30','--quality','standard','--output',str(out/'hyperframes-vi.mp4')]
    elif action=='snapshot':
        command += ['--at','0.5,3,5.5','--json']
    elif action=='preview':
        command += ['--background','--json']
    else:
        command += ['--json']
    start = time.perf_counter()
    peak = 0
    cpu_by_pid = {}
    with (out/f'hyperframes-{action}.stdout.log').open('w',encoding='utf-8') as stdout, \
         (out/f'hyperframes-{action}.stderr.log').open('w',encoding='utf-8') as stderr:
        process = subprocess.Popen(command,env=env,stdout=stdout,stderr=stderr)
        observer = psutil.Process(process.pid)
        while process.poll() is None:
            rss = 0
            try:
                members = [observer]+observer.children(recursive=True)
            except psutil.Error:
                members = []
            for member in members:
                try:
                    rss += member.memory_info().rss
                    cpu = member.cpu_times()
                    cpu_by_pid[member.pid] = cpu.user+cpu.system
                except psutil.Error:
                    pass
            peak = max(peak,rss)
            if time.perf_counter()-start>300:
                for member in reversed(members):
                    try: member.terminate()
                    except psutil.Error: pass
                raise TimeoutError('HyperFrames probe exceeded five minutes; logs retained')
            time.sleep(.1)
    elapsed = time.perf_counter()-start
    metrics={'action':action,'command':command,'exit_code':process.returncode,
        'wall_seconds':elapsed,'peak_tree_rss_bytes_sampled':peak,
        'tree_cpu_seconds_sampled':sum(cpu_by_pid.values()),'sampling_seconds':.1,
        'cpu_percent_one_core_equivalent_approx':100*sum(cpu_by_pid.values())/elapsed,
        'note':'100ms sampling may miss short-lived processes/spikes; excludes agent CPU.'}
    atomic_json(out/f'hyperframes-{action}-metrics.json',metrics)
    print(json.dumps(metrics))
    return process.returncode

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['doctor','check','render','snapshot','preview'])
    raise SystemExit(run(p.parse_args().action))
