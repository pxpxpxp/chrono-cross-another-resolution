from pathlib import Path
import hashlib,json,zipfile
r=Path('chrono_private/held_test206');out=Path('chrono_private/ChronoCross_AnotherResolution_PVM_Test206.zip');assert not out.exists()
for n in [1,2]:
 p=r/f'ChronoCross_AnotherResolution_PVM_Test206_Disc{n}.bps';m=json.loads((r/f'Disc{n}_revision.json').read_text());proof=json.loads((r/f'disc{n}_independent_reference.json').read_text())
 assert proof['independent_reference_decode'] and proof['source_sha256']==m['source_sha256'] and proof['target_sha256']==m['target_sha256'];assert proof['patch_sha256']==hashlib.file_digest(p.open('rb'),'sha256').hexdigest();assert not proof['target_disc_written']
 allowed={'.bps','.txt','.json','.cue'}
 for p in r.iterdir():assert p.is_file() and p.suffix in allowed,p
sums=''.join(hashlib.file_digest(p.open('rb'),'sha256').hexdigest()+'  '+p.name+'\n'for p in sorted(r.iterdir())if p.name!='SHA256SUMS.txt');(r/'SHA256SUMS.txt').write_text(sums)
with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED,9)as z:
 for p in sorted(r.iterdir()):z.write(p,p.name)
with zipfile.ZipFile(out)as z:
 assert z.testzip()is None
 for p in r.iterdir():assert z.read(p.name)==p.read_bytes()
 report={'zip_name':out.name,'zip_bytes':out.stat().st_size,'zip_sha256':hashlib.file_digest(out.open('rb'),'sha256').hexdigest(),'entries':z.namelist(),'all_entries_verified':True,'contains_full_disc_or_rom':False,'status':'Experimental PVM test, not final visual-parity release'}
Path(__file__).with_name('package_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
