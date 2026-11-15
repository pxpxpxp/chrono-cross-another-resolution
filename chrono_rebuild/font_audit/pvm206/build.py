from pathlib import Path
import sys,json
sys.path.insert(0,'chrono_rebuild/tools/patch_audit');import bps_checked as b
r=Path('chrono_private/held_test206');reports=[]
for disc,src,dst,sh,th in [(1,'migrated_tmp/chrono_input/Chrono Cross (Disc 1).bin','chrono_module195.bin','01a0716ed46b6bce7717be1f9220f9bf323cee52404c9cd7fd4ef747d41a98da','0e41b04394dc211f20908d79a9536d12d48c3d6a175096ac91529b651394cd6e'),(2,'disc2_input/extracted/Chrono Cross (Disc 2).bin','disc2_module204.bin','e01c2367204f4d60a92011d4314ddad8db166f9211bdabb16cbf22d33e577899','e6d84ccc62d505fea598d4fcdbc491eb69298215c4545fae2e6a2d686512a4aa')]:
 m={'project':'Chrono Cross: Another Resolution','release':'PVM Test206','disc':disc,'source_sha256':sh,'target_sha256':th,'status':'Emulator-validated bounded test, incomplete menus, not final release','candidate':195 if disc==1 else 204}
 p=r/f'ChronoCross_AnotherResolution_PVM_Test206_Disc{disc}.bps';out=b.build(Path('chrono_private')/src,Path('chrono_private')/dst,p,m,source_sha=sh);reports.append(out);(r/f'Disc{disc}_revision.json').write_text(json.dumps(m,indent=2));print(disc,out,flush=True)
(r/'roundtrip_validation.json').write_text(json.dumps(reports,indent=2));Path(__file__).with_name('roundtrip_validation.json').write_text(json.dumps(reports,indent=2))
