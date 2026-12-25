#!/usr/bin/env python3
"""Build a 68000 HUNK device using a configured AROS m68k SDK/toolchain."""
from pathlib import Path
import argparse,subprocess,json,os,hashlib
P=Path(__file__).resolve().parent
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--aros-build',required=True,type=Path)
ap.add_argument('--aros-source',required=True,type=Path)
ap.add_argument('--work-dir',required=True,type=Path)
ap.add_argument('--extra-include',action='append',default=[],type=Path)
a=ap.parse_args();B=a.aros_build.resolve();A=a.aros_source.resolve();W=a.work_dir.resolve();W.mkdir(parents=True,exist_ok=True)
T=B/'bin/linux-x86_64/tools';G=T/'crosstools/m68k-aros-gcc';SDK=B/'bin/amiga-m68k/AROS/Developer';SRC=P/'src';gen=W/'generated';inc=gen/'include'
for d in [gen,inc,gen/'linklib']:d.mkdir(parents=True,exist_ok=True)
checks=P/'checks';checks.mkdir(exist_ok=True);commands=[]
def run(cmd):
 cmd=list(map(str,cmd));commands.append(cmd)
 r=subprocess.run(cmd,capture_output=True,text=True)
 with (checks/'build.log').open('a') as log:log.write('\n'+repr(cmd)+'\n'+r.stdout+r.stderr)
 if r.returncode:raise RuntimeError(r.stdout+r.stderr)
 return r.stdout
(checks/'build.log').write_text('AmigaOS 2.04+ target: 68000, software floating point, Exec API 37.\n')
for action,where in [('writelibdefs',inc),('writefiles',gen)]:run([T/'genmodule','-c',SRC/'pathway.conf','-d',where,'-l',gen/'linklib',action,'pathway','device'])
(inc/'pathway_deflibdefs.h').write_text('#define LC_LIBDEFS_FILE '+json.dumps(str(inc/'pathway_libdefs.h'))+'\n')
flags=['-march=68000','-msoft-float','-Os','-std=gnu99','-fno-strict-aliasing','-DDEBUG=0','-D__EXEC_LIBAPI__=37','-DNOLIBINLINE','-Wall','-Wextra','-Wno-pointer-sign','-Wno-unused-parameter','-Wno-unused-variable','-Wno-sign-compare']
includes=['-I'+str(x) for x in [SRC,inc,A/'compiler/alib',*map(Path.resolve,a.extra_include)]]
objects=[]
units=[(A/'compiler/libinit/libentry.c','libentry'),(gen/'pathway_start.c','pathway_start')]
units += [(SRC/(name+'.c'),name) for name in ['pathway','sl811hs','sl811hs_sim','massbulk_sim']]
units += [(A/'compiler/alib/getdatastreamfromformat.c','getdatastreamfromformat'),(A/'compiler/crt/stdc/memset.c','memset'),(gen/'pathway_end.c','pathway_end')]
for source,name in units:
 obj=W/(name+'.o');cmd=[G,*flags,*includes]
 if name not in ['libentry','getdatastreamfromformat','memset']:cmd+=['-include',inc/'pathway_deflibdefs.h']
 if name=='memset':cmd+=['-DSTDC_STATIC','-fno-builtin']
 run([*cmd,'-c',source,'-o',obj]);objects.append(obj)
 print('Compiled',name,flush=True)
gcc_lib=Path(run([G,'-print-libgcc-file-name']).strip())
if not gcc_lib.is_file():gcc_lib=B/'bin/linux-x86_64/gen/host/tools/crosstools/gnu/gcc/m68k-aros/libgcc/libgcc.a'
libs=[SDK/('lib/lib'+n+'.a') for n in ['libinit','autoinit','arossupport','exec','utility']]+[gcc_lib]
for f in libs:
 if not f.is_file():raise FileNotFoundError('Missing SDK runtime library: '+str(f))
elf=checks/'pathway.elf'
run([G,'-march=68000','-msoft-float','-nostdlib','-nostartfiles',*objects,'-Wl,--start-group',*libs,'-Wl,--end-group','-Wl,-Map,'+str(checks/'pathway.map'),'-o',elf])
undefined=run([T/'crosstools/m68k-aros-nm','-u',elf]);assert not undefined.strip(),undefined
out=P/'Devs/USBHardware/pathway.device';out.parent.mkdir(parents=True,exist_ok=True)
run([T/'elf2hunk',elf,out])
assert out.read_bytes()[:4]==bytes.fromhex('000003f3'),'Not a HUNK executable'
(checks/'commands.json').write_text(json.dumps(commands,indent=2))
manifest={'target':'AmigaOS 2.04+ (Exec 37), 68000, soft float; not hardware tested','compiler':run([G,'--version']).splitlines()[0],'AROS_commit':run(['git','-C',A,'rev-parse','HEAD']).strip(),'binary_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'binary_bytes':out.stat().st_size,'source_sha256':{str(f.relative_to(P)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(SRC.iterdir()) if f.is_file()},'undefined_symbols':undefined.strip()}
(checks/'build.json').write_text(json.dumps(manifest,indent=2));print('Built',out,out.stat().st_size,'bytes')
