#!/usr/bin/env python3
"""Build with Quantum C INSIDE a running QNX fileserver; export native binary.
Requires a logged-in fileserver (slot 0). Replaces its mounted floppy with a
new scratch diskette and updates /tmp/qdemo* on the task development disk.
"""
import argparse,pathlib,subprocess
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--icon-ci',required=True)
p.add_argument('--socket',default='/tmp/wrbg-qnx2.sock')
a=p.parse_args(); here=pathlib.Path(__file__).resolve().parent
ci=[a.icon_ci,'--socket',a.socket]
def call(*args):
 result=subprocess.check_output(ci+list(args),text=True); print(result,end='');return result
call('floppy-new')
for name in ('qdemo.c','hw.a','font.h','voice.h','qrun'):
 call('put','fd',str(here/name),'/'+name,'--text')
 call('run','--timeout','15','copy 2:/'+name+' /tmp/'+name)
result=call('run','--timeout','120','cc /tmp/qdemo.c /tmp/hw.a c=/tmp/qdemo')
if 'Total size is' not in result or any(x in result for x in ('multiply defined','undefined','Too many','Error')):
 raise SystemExit('Compiler output needs review; no binary exported.')
call('run','--timeout','15','copy /tmp/qdemo 2:/qdemo')
call('get','fd','/qdemo',str(here/'qdemo'))
(here/'evidence').mkdir(exist_ok=True)
(here/'evidence/build.txt').write_text(result)
