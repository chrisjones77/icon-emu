#!/usr/bin/env python3
"""Legacy pre-challenge images only. Use test-trackball.py for the school edition."""
import argparse, pathlib, subprocess, tempfile, time, struct, shutil, json
p=argparse.ArgumentParser()
p.add_argument('--ui-only', action='store_true', help='Skip previously verified core stress test')
p.add_argument('disk', type=pathlib.Path)
p.add_argument('out', type=pathlib.Path)
p.add_argument('--tools',type=pathlib.Path,default=pathlib.Path.home()/'code/icon-emu/target/release')
p.add_argument('--rom',type=pathlib.Path,default=pathlib.Path.home()/'Applications/ICON Emulator.app/Contents/Resources/icon1_rom_rel2.11_combined.bin')
p.add_argument('--mfs',type=pathlib.Path,default=pathlib.Path.home()/'code/icon-elks/os/elks/elks/tools/bin/mfs')
a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory(prefix='plant-guest-') as td:
 td=pathlib.Path(td); sock=td/'control.sock'; disk=td/'game.img'; shutil.copyfile(a.disk,disk)
 log=(a.out/'emulator.log').open('w')
 srv=subprocess.Popen([str(a.tools/'icon-cli'),'serve','--socket',str(sock),'--ram-kb','512','--rom',str(a.rom),'--hd',str(disk)],stdout=log,stderr=log)
 def ci(*args):
  r=subprocess.run([str(a.tools/'icon-ci'),'--socket',str(sock),*map(str,args)],text=True,capture_output=True,timeout=300)
  if r.returncode: raise RuntimeError(r.stderr+r.stdout)
  return r.stdout
 def type_(s): ci('type',0,s);ci('idle',3)
 def shot(name): ci('screenshot',0,a.out/(name+'.ppm'))
 try:
  for _ in range(100):
   if sock.exists(): break
   if srv.poll() is not None: raise RuntimeError('Emulator exited')
   time.sleep(.1)
  ci('power',0,'--no-wait');ci('idle',100);type_('root\\r');ci('idle',3)
  routes=[(0,'ispvdh',9,8,1,7),(1,'iscvdh',8,8,2,8),(2,'isckvdh',10,6,1,7)]
  for scenario,keys,t,att,sup,crew in routes:
   type_(f'./plant {scenario} > /root/result{scenario}.txt\\r');ci('idle',3)
   shot(f'scenario{scenario}-start')
   if scenario==0:
    ci('idle',2);shot('map-animation')
   if scenario==0:
    for page in '1a3462': type_(page);shot('page-'+page)
   for key in keys: type_(key)
   shot(f'scenario{scenario}-handoff');type_('q');ci('idle',2)
  type_('./plant 2 > /root/deferral.txt\\r');ci('idle',2)
  for key in 'zpisefdh': type_(key)
  shot('deferral');type_('q');ci('idle',2)
  # Workstation-only playthrough: walk, visit, choose tool, use it.
  type_('./plant 0 > /root/workstations.txt\\r');ci('idle',3)
  station=0
  for dest,tool in [(0,0),(1,0),(0,1),(0,2),(3,2),(3,3)]:
   type_('2')
   for _ in range((dest-station)%4): type_(']')
   type_(' ')
   for _ in range(tool): type_(']')
   shot('workstation-'+str(dest)+'-tool-'+str(tool))
   type_(' ');station=dest
   if dest==1: shot('lab-after-sample')
  shot('workstation-reward');type_('q')
  # A full session earns all badges; restart preserves the collection.
  type_('./plant > /root/campaign.txt\\r');ci('idle',3)
  for key in 'ispvdhniscvdhnisckvdh': type_(key)
  shot('three-badges');type_('r');type_('m');shot('motion-off')
  ci('idle',2);shot('motion-off-later')
  assert (a.out/'motion-off.ppm').read_bytes()==(a.out/'motion-off-later.ppm').read_bytes(), 'Paused scene moved'
  type_('m');shot('motion-on')
  moved=False
  for _ in range(4):
   ci('idle',1);shot('motion-on-later')
   if (a.out/'motion-on.ppm').read_bytes()!=(a.out/'motion-on-later.ppm').read_bytes(): moved=True;break
  assert moved, 'Animation did not change the guest display'
  type_('q')
  # Unknown and rejected actions, scenario cycling, reset, quit restoration.
  type_('./plant > /root/navigation.txt\\r');ci('idle',2)
  for key in 'zpnnirq': type_(key)
  # Music advances during idle, while game time stays fixed; T is independent of B.
  type_('./plant > /root/music.txt\\r');ci('idle',38)
  type_('t');shot('music-off');type_('t');ci('idle',2);type_('q')
  type_('./plant > /root/music-off.txt\\r');type_('t')
  for key in 'ispvdhq': type_(key)
  # Muting must preserve the entire successful game route.
  type_('./plant > /root/muted.txt\\r');ci('idle',3)
  for key in 'bispvdhq': type_(key)
  type_('./plant-sound-test > /root/sound-test.txt\\r');ci('idle',5)
  type_('echo CONSOLE_RESTORED\\r');shot('console-restored')
  if not a.ui_only:
   type_("./plant-test > /root/core-test.txt\\r")
   ci('idle',900)
  type_('sync\\r');ci('idle',5)
  saved=a.out/'guest-after.img';ci('hd-save',saved)
  ci('quit');srv.wait(timeout=10)
  data=saved.read_bytes();base,count=struct.unpack_from('<II',data,80)
  fs=td/'root.img';fs.write_bytes(data[base*512:(base+count)*512])
  receipts={}
  names=['result0','result1','result2','deferral','navigation','workstations','campaign','muted','sound-test','music','music-off']
  if not a.ui_only: names.insert(0,'core-test')
  for name in names:
   dest=a.out/(name+'.txt')
   subprocess.run([str(a.mfs),'-f',str(fs),'extract','/root/'+name+'.txt',str(dest)],check=True,capture_output=True)
   receipts[name]=dest.read_text()
  if not a.ui_only: assert 'PASS 86518 checks' in receipts['core-test'],receipts['core-test']
  for scenario,keys,t,att,sup,crew in routes:
   result=receipts['result'+str(scenario)]
   assert f'PLANT scenario={scenario} tick={t} attention={att} supply={sup} crew={crew}' in result,result
   assert 'ended=1 verified=1 handoff=1' in result,result
  assert 'tick=0 attention=14' in receipts['music'],receipts['music']
  assert 'MUSIC enabled=1' in receipts['music'],receipts['music']
  assert int(receipts['music'].split('notes=')[-1].strip())>100,receipts['music']
  assert 'MUSIC enabled=0' in receipts['music-off'],receipts['music-off']
  assert 'ended=1 verified=1 handoff=1' in receipts['music-off'],receipts['music-off']
  assert 'PASS ICON speaker starts and stops' in receipts['sound-test'],receipts['sound-test']
  assert 'SOUND enabled=0 cues=1' in receipts['muted'],receipts['muted']
  assert 'ended=1 verified=1 handoff=1' in receipts['muted'],receipts['muted']
  assert 'UI badges=7' in receipts['campaign'],receipts['campaign']
  assert 'tick=0 attention=14' in receipts['campaign'],receipts['campaign']
  assert 'scenario=0 tick=9 attention=8 supply=1 crew=7' in receipts['workstations'],receipts['workstations']
  assert 'ended=1 verified=1 handoff=1' in receipts['workstations'],receipts['workstations']
  assert 'ended=1 verified=0 handoff=1' in receipts['deferral'],receipts['deferral']
  assert 'scenario=2 tick=0 attention=14' in receipts['navigation'],receipts['navigation']
  (a.out/'results.json').write_text(json.dumps(receipts,indent=2)+'\n')
  print('PASS real guest: three graphical scenarios, deferral, navigation, workstation menus, badges, animation, mute, music and speaker driver' + ('' if a.ui_only else ' and 86518 core checks'))
 finally:
  if srv.poll() is None:
   try: ci('quit');srv.wait(timeout=10)
   except Exception: srv.terminate();srv.wait(timeout=10)
  log.close()
