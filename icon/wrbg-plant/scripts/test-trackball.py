#!/usr/bin/env python3
"""Drive real ICON trackball counts and ACTION clicks through the school game."""
import pathlib,subprocess,tempfile,time,json,shutil,struct,argparse
p=argparse.ArgumentParser();p.add_argument('disk',type=pathlib.Path);p.add_argument('out',type=pathlib.Path);p.add_argument('--smoke',action='store_true');p.add_argument('--extras-only',action='store_true');p.add_argument('--core',action='store_true');p.add_argument('--workstation',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True);slot=1 if a.workstation else 0
tools=pathlib.Path.home()/'code/icon-emu/target/release';rom=pathlib.Path.home()/'Applications/ICON Emulator.app/Contents/Resources/icon1_rom_rel2.11_combined.bin';mfs=pathlib.Path.home()/'code/icon-elks/os/elks/elks/tools/bin/mfs'
with tempfile.TemporaryDirectory(prefix='plant-ball-') as td:
 td=pathlib.Path(td);sock=td/'control.sock';disk=td/'play.img';shutil.copyfile(a.disk,disk)
 log=(a.out/'emulator.log').open('w');srv=subprocess.Popen([str(tools/'icon-cli'),'serve','--socket',str(sock),'--ram-kb','512','--rom',str(rom),'--hd',str(disk)],stdout=log,stderr=log)
 def ci(*args):
  q=subprocess.run([str(tools/'icon-ci'),'--socket',str(sock),*map(str,args)],capture_output=True,text=True,timeout=240)
  if q.returncode:raise RuntimeError(q.stderr+q.stdout)
  return q.stdout
 def idle(n=1):ci('idle',n)
 def type_(s):
  if s.startswith('./plant'):
   # Do not type a new launch while the previous graphics process is exiting.
   idle(4)
  ci('type',slot,s);idle(3)
  if s.startswith('./plant '):
   idle(8);pos[:]=[160,120];shot("title-start");idle(2);shot("title-animation");click(160,214)
 def shot(n):ci('screenshot',slot,a.out/(n+'.ppm'))
 pos=[160,120]
 def move(x,y):
  ci('mouse',slot,(x-pos[0])*2,y-pos[1]);pos[:]=[x,y];idle(1)
 def click(x=None,y=None):
  if x is not None:move(x,y)
  ci('click',slot);idle(2)
 def visit(n):click(24,228);click(44+n*76,90)
 def use(n):click(40+n*77,185)
 def lesson():click(150,195)
 def inspect(healthy,prefix):
  for x in (80,160,240):move(x,103)
  shot(prefix+'-inspect')
  click(150,170) if healthy else click(160,103)
  shot(prefix+'-lesson');lesson()
 def sample(prefix,miss=False):
  if miss:
   click(38,120);move(279,120);shot(prefix+'-retry')
  click(38,120);move(110,120);move(110,80);shot(prefix+'-sample-carry')
  move(215,80);move(215,120);click(279,120);lesson()
 def repair(prefix):
  click(40,143);click(90,111);click(160,83);shot(prefix+'-repair');click(230,111);lesson()
 def set_gauge(value,prefix):
  click(60+2*value,125);shot(prefix+'-gauge');click(150,171);lesson()
 def verify(value,prefix):
  for x in (80,160,240):click(x,172-value)
  shot(prefix+'-graph');click(70,189);lesson()
 names=[]
 try:
  for _ in range(100):
   if sock.exists():break
   time.sleep(.1)
  ci('power',0,'--no-wait');idle(30 if a.workstation else 100)
  if a.workstation:ci('power',1,'--no-wait');idle(90)
  type_('root\\r')
  runs=[] if a.extras_only else ([(0,0)] if a.smoke else [(0,0),(1,0),(2,0),(0,1),(1,1),(2,1)])
  for scenario,level in runs:
   name=f'run-{scenario}-grade{level}';names.append(name)
   type_(f'./plant {scenario} > /root/{name}.txt\\r');idle(3)
   if level:click(145,228)
   shot(name+'-map');visit(0)
   if scenario==0 and level==0:
    # Impossible repair must not spend resources or open a challenge.
    use(1);shot(name+'-blocked')
   use(0);inspect(scenario!=0,name)
   visit(1);use(0);sample(name,scenario==0)
   if scenario==0:visit(0);use(1);repair(name)
   else:visit(2);use(0);set_gauge(100,name)
   if scenario==2:visit(1);use(1);set_gauge(73,name+'-match')
   visit(0);use(2);verify([49,85,73][scenario],name)
   visit(3);use(2);use(3);shot(name+'-reward')
   # Everything in the game, including exit, uses the pointer.
   click(290,228);idle(2)
   (a.out/(name+'-console.txt')).write_text(ci('screen',slot))
   type_('sync\\r');idle(2)
   print('Captured',name,flush=True)
  if not a.smoke:
   # Cancel an activity and prove no resource/time cost.
   names.append('cancel');type_('./plant 0 > /root/cancel.txt\\r')
   visit(1);use(0);click(38,120);click(24,228);click(290,228)
  if not a.smoke:
   names.append('keyboard');type_('./plant 0 > /root/keyboard.txt\\r')
   move(160,120);type_('i');ci('key',slot,'2f');idle(.2)
   def tap(code):
    ci('key',slot,format(code,'x'));idle(.08);ci('key',slot,format(code|128,'x'));idle(.25)
   for code,count in [(0x5c,4),(0x5f,20),(0x61,40),(0x5f,20)]:
    for _ in range(count):tap(code)
   type_(' ');shot('keyboard-inspection');type_(' ')
   type_('s');ci('click',slot,'right');idle(2);shot('right-cancel');type_('q')
   ci('key',slot,'af');idle(.2)
   names.append('tour');type_('./plant 0 > /root/tour.txt\\r')
   click(78,228);click(42,195);shot('help-sound-off');click(250,195);shot('water-tour');click(290,228)
  if a.workstation and not a.smoke:
   names.append('voices');type_('./plant 0 > /root/voices.txt\\r')
   click(78,228);click(50,147);shot('voices-off')
   visit(1);use(0);click(290,228)
  if a.core:
   names.append('core-test');type_('./plant-test > /root/core-test.txt\\r');idle(900)
  type_('sync\\r');idle(4)
  if a.workstation:
   ci('type',0,'root\\r');idle(3);ci('type',0,'sync\\r');idle(4)
  (a.out/'final-console.txt').write_text(ci('screen',slot));saved=a.out/'guest-after.img';ci('hd-save',saved);ci('quit');srv.wait(timeout=10)
  data=saved.read_bytes();base,count=struct.unpack_from('<II',data,80);fs=td/'root.img';fs.write_bytes(data[base*512:(base+count)*512])
  if a.workstation:
   ws=td/'workstation.img';subprocess.run([str(mfs),'-f',str(fs),'extract','/ws/16/fd.img',str(ws)],check=True,capture_output=True);fs=ws
  receipts={}
  for name in names:
   dest=a.out/(name+'.txt');subprocess.run([str(mfs),'-f',str(fs),'extract','/root/'+name+'.txt',str(dest)],check=True,capture_output=True);receipts[name]=dest.read_text()
  (a.out/'results.json').write_text(json.dumps(receipts,indent=2))
  if a.core:assert 'PASS 86518 checks' in receipts['core-test'],receipts['core-test']
  for scenario,level in runs:
   name=f'run-{scenario}-grade{level}';s=receipts[name]
   assert 'ended=1 verified=1 handoff=1' in s,s
   assert f'tick={[9,8,10][scenario]} attention={[8,8,6][scenario]} supply={[1,2,1][scenario]} crew={[7,8,7][scenario]}' in s,s
   assert f'LEARNING grade={"6-8" if level else "4-5"} won={5 if scenario==2 else 4}' in s,s
   assert 'pending=-1' in s,s
   if a.workstation:assert 'SPEECH chip=1 enabled=1' in s and 'faults=0 bank=1' in s,s
  if not a.smoke:assert 'tick=0 attention=14 supply=4 crew=12' in receipts['cancel'],receipts['cancel']
  if not a.smoke:
   assert 'tick=1 attention=13' in receipts['keyboard'],receipts['keyboard']
   assert 'won=1' in receipts['keyboard'] and 'pending=-1' in receipts['keyboard'],receipts['keyboard']
   assert 'SOUND enabled=0' in receipts['tour'],receipts['tour']
  if a.workstation and not a.smoke:assert 'SPEECH chip=1 enabled=0 clips=1 faults=0 bank=1' in receipts['voices'],receipts['voices']
  print('PASS extra controls: keyboard, cancellation, mute and water tour' if a.extras_only else ('PASS actual trackball: all missions, both grades, keyboard and extra controls' if not a.smoke else 'PASS trackball smoke playthrough'))
 finally:
  if srv.poll() is None:
   try:ci('quit');srv.wait(timeout=10)
   except Exception:srv.terminate();srv.wait(timeout=10)
  log.close()
