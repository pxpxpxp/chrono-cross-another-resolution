"""R2 host calibration from the left panel of the user's archived comparison.
Only measurements, sample coordinates and code belong in the repository.
"""
from hashlib import sha256
from pathlib import Path
import csv
import json
import subprocess
import sys
import numpy as np

VIDEO = 'cc0ed151b4ff5cfb99072ffdd771e619ded866c1706e9757ae91f8f1f7ab4d93'
STOCK = {'party':'2f93d797d64c0a49d1a21c8a432698159b5e417f400956a94322bfc88fb6ac2c',
         'equipment':'1e5cd0be003f9ff51ec9c989ddf29fd40cc91f411cccd0898d88e2f3c08a2361'}
# Reference timestamps and neutral lettering windows on the 640-wide presentation.
# A second observation checks the common setting after fitting.
CARD = [(62,54,265,150)]
FOOT = [(58,420,280,458)]
SCENES = {
    'Main': [('party',[(318,57,526,134),(337,145,549,224),(359,236,568,312),
                      (320,344,461,429),(138,410,282,448),(475,28,615,43)]),
             (32.5,[(314,49,530,140),(322,331,466,433),(137,408,282,449)])],
    'Status': [(40.0,CARD+[(64,198,250,319)]+FOOT),
               (37.5,CARD+FOOT)],
    'Equipment': [('equipment',CARD+[(60,150,265,200),(74,211,251,305),
                                      (85,310,200,334),(356,26,435,46),(325,366,602,435)]),
                  (58.5,CARD+[(60,150,265,200),(80,213,250,305),(322,366,604,440)])],
    'Items': [(65.8,[(82,27,232,73),(304,365,580,445)]),
              (67.3,[(89,49,240,72),(304,366,580,446)])],
    'Elements': [(45.5,[(38,32,262,139),(351,22,473,47),(322,377,528,447)]),
                 (53.6,[(15,22,152,49),(345,21,444,47),(320,378,604,462)])],
    'Profile': [(37.5,[(61,192,220,214),(64,214,235,400)]),
                (38.8,[(63,194,216,215),(64,216,232,400)])],
    'Controller': [(74.1,[(74,40,406,72),(138,104,419,321),(476,356,578,463)]),
                   (76.8,[(74,40,416,72),(138,104,423,321),(476,356,576,464)])],
    'Customize': [(71.5,[(89,63,312,219),(347,63,563,222),(238,362,449,421)]),
                  (69.0,[(88,63,293,220),(346,62,563,220)])],
    'Memory card': [(84.8,[(75,90,220,108),(242,269,540,338),(142,362,420,400)]),
                    (87.0,[(242,269,540,338),(141,360,383,425),(423,374,466,433)])]
}


def read(source,video):
    if isinstance(source,str):
        path = Path(__file__).resolve().parents[2]/'docs'/(source+'-stock.webp')
        assert sha256(path.read_bytes()).hexdigest()==STOCK[source]
        args = ['-i',str(path)]
    else:
        args = ['-ss',str(source),'-i',str(video),'-vf','crop=640:480:12:83:1:1']
    rgb = subprocess.check_output(['ffmpeg','-v','error','-threads','2',*args,
                                  '-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'])
    return np.frombuffer(rgb,np.uint8).reshape(480,640,3)


def samples(frame):
    # Downsample the presentation to the nominal active grid and separate the two phases.
    y = ((np.arange(448)+0.5)*480/448).astype(int)
    x = ((np.arange(512)+0.5)*640/512).astype(int)
    return frame[y[:,None],x].astype(np.float32).reshape(224,2,512,3).transpose(1,0,2,3)


def measure(pair, windows):
    # Relative coverage proxy. Only bright, roughly neutral text is scored.
    # Individual quads, CLUT transparency, field phase and shadows are unknown in RGB.
    boxes = []
    for x,y,r,b in windows:
        a = pair[:,round(y*224/480):round(b*224/480),round(x*.8):round(r*.8)]
        v = a.mean(axis=3)
        mask = (v>=90) & (np.ptp(a,axis=3)<62)
        assert mask.sum()>10,(x,y,r,b)
        rows = np.where(mask,np.clip((v-56)/138,0,1),0)
        target = rows.mean(axis=0)
        support = rows.max(axis=0)
        single = mask[0]^mask[1]
        area = support.sum()
        boxes.append((rows,target,support,single,area))
    return boxes


def score(boxes,phase,gain):
    result = []
    for rows,target,support,single,area in boxes:
        base = rows[phase]
        fill = np.maximum(rows[1-phase]*gain/128-0.14*(1-gain/128),0)
        cand = np.where(base>0,base,fill)
        tone = np.sum(abs(cand-target))/area
        lost = np.sum(np.maximum(0,0.57*support-cand)*single)/area
        mass = abs(cand.sum()-target.sum())/area
        edges = np.sum(abs(np.diff(cand-target,axis=1)))/area
        # Penalize excess weight while giving a faint crossbar a chance to survive.
        result.append([tone,lost,mass,edges])
    t,l,m,e = np.mean(result,axis=0).astype(float)
    return (float(t+1.2*l+0.45*m+0.20*e),float(t),float(l),float(m),float(e))


def run(video,dest):
    assert sha256(video.read_bytes()).hexdigest()==VIDEO
    dest.mkdir(exist_ok=True)
    trials = [(p,g) for g in range(64,128) for p in (0,1)]
    records,loss,checks = [],[],{}
    for menu,views in SCENES.items():
        boxes = []
        for i,(source,windows) in enumerate(views):
            if i==0:
                (dest/f"{menu}.json").write_text(json.dumps(windows))
            frame = read(source,video)
            (dest/f'{menu}{i}.rgb').write_bytes(frame.tobytes())
            boxes.append(measure(samples(frame),windows))
        best = float('inf')
        losses = []
        for i,(phase,gain) in enumerate(trials,1):
            metrics = score(boxes[0],phase,gain)
            best = min(best,metrics[0])
            losses.append(metrics[0])
            records.append([menu,i,phase,gain,*[round(v,7) for v in metrics],round(best,7)])
        assert len(set(losses))==len(trials)
        loss.append(losses)
        checks[menu] = boxes
    # Same gain in every menu. Minimize mean relative regret plus worst-case regret.
    a = np.array(loss)
    regret = a/a.min(axis=1)[:,None]-1
    pick = np.argmin(regret.mean(axis=0)+regret.max(axis=0))
    phase,gain = trials[pick]
    print('Shared primary row',phase,'secondary modulation',gain,'of 128')
    summary = {'primary':phase,'gain':gain,'menus':{}}
    for j,(menu,boxes) in enumerate(checks.items()):
        # The baseline uses primary only. The archived R1 mockup used odd rows.
        metrics = [[round(score(b,p,g)[0],6) for p,g in [(1,0),(0,0),(phase,gain)]] for b in boxes]
        row = dict(trials=len(trials),best=trials[np.argmin(a[j])],fit=metrics[0],check=metrics[1])
        summary['menus'][menu] = row
        print(menu,row)
    (dest/'scores.json').write_text(json.dumps(summary,indent=2)+'\n')
    with (dest/'trials.csv').open('w') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['menu','trial','primary','secondary_gain','loss','tone','thin_loss',
                    'weight','edge_error','running_minimum'])
        w.writerows(records)


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
