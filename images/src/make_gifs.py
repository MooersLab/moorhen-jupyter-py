from gif_session import *
def save(frames, name, ms, durs=None):
    fr=[im.resize((800, round(im.height*800/im.width)), Image.LANCZOS) for im in frames]
    pal=fr[len(fr)//2].quantize(colors=96, method=Image.MEDIANCUT, dither=Image.NONE)
    q=[im.quantize(palette=pal, dither=Image.NONE) for im in fr]
    if durs is None:
        durs=[ms]*len(q); durs[0]=900; durs[-1]=1200
    q[0].save(name, save_all=True, append_images=q[1:], duration=durs, loop=0, optimize=True)
    print(name, len(q), "frames", round(os.path.getsize(name)/1e6,2), "MB", fr[0].size)
def prep(pg,box):
    pg.mouse.click(box["x"]+49, box["y"]+38); time.sleep(2)   # close the Moorhen main menu
    return box["x"]+box["width"]*0.5, box["y"]+box["height"]*0.42
def rotate(pg,f,box):
    cx,cy=prep(pg,box); frames=[shot(pg)]
    pg.mouse.move(cx-150,cy); pg.mouse.down()
    for i in range(1,31):
        pg.mouse.move(cx-150+i*10, cy+ (i*2 if i<16 else (30-i)*2), steps=2); time.sleep(0.25); frames.append(shot(pg))
    pg.mouse.up(); time.sleep(0.5); frames.append(shot(pg))
    save(frames,"rotate.gif",110)
def zoom(pg,f,box):
    cx,cy=prep(pg,box); pg.mouse.move(cx,cy); frames=[shot(pg)]
    for d in [-120]*12+[120]*12:
        pg.mouse.wheel(0,d); time.sleep(0.9); frames.append(shot(pg))
    save(frames,"zoom.gif",260)
NATOM="""(async()=>{const i=window.moorhenInstance; const id=window.moorhenLoaded[0].uniqueID; const pdb=await i.files.save(id,{format:'pdb'}); return pdb.split('\\n').filter(l=>l.startsWith('ATOM')&&l.slice(22,26).trim()==='126').map(l=>l.slice(12,16).trim()).join(' ')})()"""
def mutate(pg,f,box):
    pg.mouse.click(box["x"]+49, box["y"]+38); time.sleep(2)
    cx=box["x"]+box["width"]*0.5; cy=box["y"]+243
    frames=[]; durs=[]
    def add(ms, wait=0.0):
        time.sleep(wait); frames.append(shot(pg)); durs.append(ms)
    pg.mouse.move(cx+150,cy+60); add(1000)
    for k in range(24):
        pg.mouse.wheel(0,-240); time.sleep(0.06)
        if k % 6 == 5: add(140, 0.3)
    print("atoms before:", f.evaluate(NATOM))
    pg.mouse.move(cx,cy, steps=5); add(1500, 1.5)                       # hover label names the residue
    pg.mouse.click(cx,cy,button="right"); add(1300, 2.5)               # context menu
    pg.mouse.move(cx+105,cy+105, steps=5); add(1300, 1.5)              # tooltip: Mutate residue
    pg.mouse.click(cx+105,cy+105); add(1300, 2.5)                      # Mutate to... dialog
    f.locator("select").first.select_option("ARG"); add(1500, 1.0)
    f.locator("button:has-text('OK')").first.click(); add(600, 0.6)
    add(900, 1.2); add(2500, 9.0)                                                      # new side chain
    print("atoms after: ", f.evaluate(NATOM))
    pg.mouse.move(cx-260,cy-60); time.sleep(1.5); add(800)
    pg.mouse.down()
    for i in range(1,13):
        pg.mouse.move(cx-260+i*7, cy-60, steps=2); add(130, 0.3)
    for i in range(11,-1,-1):
        pg.mouse.move(cx-260+i*7, cy-60, steps=2); add(130, 0.3)
    pg.mouse.up(); add(2000, 0.5)
    save(frames,"mutate.gif",0,durs)
    for i in (5,9,12,len(frames)-1): frames[i].save(f"mut_{i}.png")
def hero(pg,f,box):
    prep(pg,box); time.sleep(1); shot(pg).save("hero.png")
which=sys.argv[1]
if which=="rotate":
    session('import moorhen_jupyter as mj\nmj.show(model="t1.pdb", mtz="t1.mtz")', dict(model="t1.pdb", mtz="t1.mtz"), rotate)
elif which=="hero":
    session('import moorhen_jupyter as mj\nmj.show(model="t1.pdb", mtz="t1.mtz")', dict(model="t1.pdb", mtz="t1.mtz"), hero)
elif which=="mutate":
    session('import moorhen_jupyter as mj\nmj.show(model="t1.pdb", mtz="t1.mtz", centre="A/126/CB", scene="model-building")', dict(model="t1.pdb", mtz="t1.mtz", centre="A/126/CB", scene="model-building"), mutate)
else:
    session('import moorhen_jupyter as mj\nmj.show(model="t1.pdb", mtz="t1.mtz", centre="A/20/CA")', dict(model="t1.pdb", mtz="t1.mtz", centre="A/20/CA"), zoom)
