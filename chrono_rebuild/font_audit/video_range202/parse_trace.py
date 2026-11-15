"""Read-only diagnostic parser. Does not alter commands or classify unknown PC0 as harmless."""
import argparse,collections,json,re
from pathlib import Path
RX=re.compile(r'^CC_VIDEO_RANGE frame=(\d+) cmd=([0-9a-fA-F]+) raw=([0-9a-fA-F]+) pc=([0-9a-fA-F]+) ra=([0-9a-fA-F]+) prev05=([0-9a-fA-F]+) prev07=([0-9a-fA-F]+) prev08=([0-9a-fA-F]+) status=([0-9a-fA-F]+)$')
BOOT=[(0,0,0,0,0),(5,0x05000800,0,0,0),(7,0x0703fc10,0x05000800,0,0),(8,0x08000027,0x05000800,0x0703fc10,0)]
def parse(text, declared_restore=False):
 events=[];bad=[]
 for ln,line in enumerate(text.splitlines(),1):
  if not line.startswith('CC_VIDEO_RANGE '):continue
  m=RX.fullmatch(line)
  if not m:bad.append(ln);continue
  v=m.groups();e=dict(zip(['frame','cmd','raw','pc','ra','prev05','prev07','prev08','status'],[int(v[0])]+[int(x,16)for x in v[1:]]));e['line']=ln;events.append(e)
 # Exact ordered first four core-init records only. Incomplete/mismatched sequence is unknown, not ignored.
 boot=len(events)>=4 and all(e['frame']==0 and e['pc']==0 and e['ra']==0xf0001234 and tuple(e[k]for k in ['cmd','raw','prev05','prev07','prev08'])==expected for e,expected in zip(events[:4],BOOT))
 restore=False
 if declared_restore and boot and len(events)>=7:
  a,b,c=events[4:7]
  restore=( [a['cmd'],b['cmd'],c['cmd']]==[8,7,5] and len({(e['frame'],e['pc'],e['ra'])for e in (a,b,c)})==1 and a['pc']==0x80000080 and a['prev08']==events[3]['raw'] and a['prev07']==events[2]['raw'] and a['prev05']==events[1]['raw'] and b['prev08']==a['raw'] and b['prev07']==a['prev07'] and b['prev05']==a['prev05'] and c['prev08']==a['raw'] and c['prev07']==b['raw'] and c['prev05']==a['prev05'])
 groups={};anomalies=[];modes=[];ranges=[];origins=[]
 for idx,e in enumerate(events):
  c='verified_initial_core_sequence'if boot and idx<4 else'declared_gpu_freeze_restore_sequence'if restore and 4<=idx<7 else'guarded_game_writer'if e['pc']==0x800100a8 else'ram_execution_other_writer'if 0x80000000<=e['pc']<0x80200000 else'unclassified_context'
  e['classification']=c;g=groups.setdefault(c,{'writes':collections.Counter(),'value_changes':collections.Counter(),'resets':0});cmd=e['cmd'];g['writes'][str(cmd)]+=1
  if cmd!=e['raw']>>24:anomalies.append({'line':e['line'],'kind':'command_byte_mismatch'})
  if cmd==0:g['resets']+=1;e['changed']=None
  elif cmd in(5,7,8):e['changed']=e['raw']!=e['prev%02d'%cmd];g['value_changes'][str(cmd)]+=int(e['changed'])
  else:anomalies.append({'line':e['line'],'kind':'unexpected_command'})
  short={k:e[k]for k in ['line','frame','classification','changed','pc','ra','raw']if k in e}
  if cmd==7:
   start=e['raw']&1023;end=(e['raw']>>10)&1023;short.update(start=start,end=end,span=end-start);ranges.append(short)
   if end-start<=0 or end-start>240:anomalies.append(dict(short,kind='nonpositive_or_above240_span_not_automatically_wrong'))
  if cmd==5:short.update(x=e['raw']&1023,y=(e['raw']>>10)&511);origins.append(short)
  if cmd==8:
   r=e['raw'];short.update(pal=bool(r&8),rgb24=bool(r&16),interlace=bool(r&32),vertical_resolution_bit=bool(r&4),horizontal_code=(r&3)|((r>>4)&4));modes.append(short)
   if c!='verified_initial_core_sequence' and r&0x24:anomalies.append(dict(short,kind='noninitial_highvertical_or_interlace_request'))
  if c=='unclassified_context':anomalies.append(dict(short,kind='unclassified_context_not_excluded'))
 def compact(rows,fields):
  out={}
  for e in rows:
   key=(e['classification'],)+tuple(e[x]for x in fields);z=out.setdefault(key,dict(zip(['classification']+fields,key),writes=0,changed_writes=0,first_frame=e['frame'],last_frame=e['frame']));z['writes']+=1;z['changed_writes']+=bool(e['changed']);z['last_frame']=e['frame']
  return list(out.values())
 return {'complete_marker_present':'CC_FINAL 'in text,'declared_restore':declared_restore,'restore_sequence_matched':restore,'records':len(events),'malformed_lines':bad,'exact_initial_sequence_verified':boot,'classes':groups,'ranges':compact(ranges,['start','end','span']),'origins':compact(origins,['x','y']),'modes':compact(modes,['raw','pal','rgb24','interlace','vertical_resolution_bit','horizontal_code']),'anomalies':anomalies,'limits':['Value change is relative to logged pre-write GPU register, not simply prior line.','Reset effects are reported separately; this log omits other commands and guest execution.','GPU frame counter is not necessarily harness frame. Range >240 is a diagnostic flag, not authorization to clamp.','Only exact first four initial records are excluded from game-request checks; other PC0 contexts remain visible.']}
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('log',type=Path);a.add_argument('output',type=Path);a.add_argument('--declared-state',type=Path);v=a.parse_args();
 if v.declared_state:assert v.declared_state.is_file(),'declared state missing'
 r=parse(v.log.read_text(),bool(v.declared_state));
 if v.declared_state:
  import hashlib
  r['restore_provenance']={'state':str(v.declared_state),'sha256':hashlib.file_digest(v.declared_state.open('rb'),'sha256').hexdigest()}
 v.output.write_text(json.dumps(r,indent=2));print(json.dumps({k:r[k]for k in ['complete_marker_present','records','exact_initial_sequence_verified','classes','ranges']},indent=2))
