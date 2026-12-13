"""Private measurement chart input. Do not check the JSON or crops into the project."""
from test_ps1_contrast import PROFILES,grid_at,registered,SHOTS,pen,Frame,convert,load_pair,Path,sys,np,sha256,VIDEO
import json


def render(stock,main,code,gfx,ink,video,out):
    assert sha256(video.read_bytes()).hexdigest()==VIDEO
    charts = []
    def add(photo,cmds,mode,x,y,w,h):
        cells = convert(Frame(main,b'',mode,0,0,0),cmds,ink)
        grid = np.zeros((h//2,w))
        for a,b,m in cells:
            dx,dy = a-x,b-y//2
            region = grid[dy:dy+len(m),dx:dx+m.shape[1]]
            assert dx>=0 and dy>=0 and region.shape==m.shape
            region[m>0] = m[m>0]
        charts.append([photo[y:y+h,x:x+w].mean(axis=2).astype(int).tolist(),grid.astype(int).tolist()])

    for _,time,words in PROFILES:
        photo = grid_at(video,time)
        cmds = [c for i,word in enumerate(words) for c in pen(code,gfx,1,word,54,196+24*i)]
        add(photo,cmds,1,50,194,146,168)
    for scene,row,x,y,width in [('field',11,130,348,202),('custom',18,70,202,130)]:
        cmds = registered(code,gfx,{},scene)[row]
        assert all(c[0]==0x2c404040 for c in cmds)
        add(grid_at(video,SHOTS[scene]),cmds,5,x,y,width,22)
    (out/'private-contrast.json').write_text(json.dumps(charts))


if __name__=='__main__':
    r2,r9,video,out = map(Path,sys.argv[1:])
    render(*load_pair(r2,r9),video,out)
