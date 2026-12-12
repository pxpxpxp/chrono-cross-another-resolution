"""Compare linked ink over the measured Equipment box. Generate locally only."""
from alphabet_report import Proof
from test_equipped import grid
from test_sections import ARCHIVES, INK, read_images


def proof(root,parts,path):
    image, = read_images(root/list(ARCHIVES)[1],['Chrono_Cross_MRES_Menu_Comparison.png'])
    sheet = Proof('Equipment   /   Description spacing',653)
    sheet.parts[-2] = sheet.parts[-2].replace('December 2','Type 124')
    sheet.parts[-1] = sheet.parts[-1].replace('Pass 56','Type 125')
    for k,rows in enumerate(parts):
        left = 40+750*k
        accent = ('#f5ca87','#8ae0bb')[k]
        mask = grid(set.union(*rows))
        for y in range(165,215):
            for x in range(252,488):
                rgb = image.getpixel((568+(2*x+1)*526//1024,151+(2*y+1)*394//448))
                if rgb==INK and 264<=x<470 and 170<=y<182:
                    rgb = (57,32,8)
                if (x,y) in mask:
                    rgb = INK
                sheet.box(left+3*(x-252),192+6*(y-165),3,6,'#%02x%02x%02x'%rgb)
        label = ('8-row step     /     2 shared pixels','12-row step     /     3 clear rows between lines')[k]
        sheet.text(left,535,label,26,accent)
    sheet.box(40,560,1460,1,'#425454')
    sheet.text(40,596,'Host projection on the archived Equipment panel. The first line appears in the original capture.',22)
    sheet.text(40,628,'Lines two and three are synthetic stress text. No new emulator capture.',22)
    sheet.write(path)
