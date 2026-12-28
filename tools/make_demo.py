"""Render a five-minute, captioned demo of actual play. Requires FFmpeg.

Run from the repository root: python tools/make_demo.py
The named practice positions deliberately isolate rules, not a continuous match.
"""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT","1")
import sys, pathlib, tempfile, subprocess, shutil
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import pygame as pg
from interface import Renderer, W, H, GOLD, CREAM, MUTED, MINT, PANEL, BG, text
from session import GameSession
from tools.scenarios import place, settle
pg.init()
r=Renderer();canvas=pg.Surface((W,H));frame=pg.Surface((1280,720))
font=lambda n,b=False:pg.font.SysFont("segoeui,dejavusans,arial",n,bold=b)
Big,Med,Small,Label=font(53,True),font(26),font(19),font(16,True)
enc=pathlib.Path(tempfile.mkdtemp(prefix="cue-eight-demo-"))
entries=[];elapsed=0.0;counter=0
def snap(seconds):
    global counter,elapsed
    counter+=1;name=f"frame-{counter:05d}.jpg";pg.image.save(frame,enc/name)
    entries.append((name,seconds));elapsed+=seconds
def wrap(surface, words, x,y,w,font,color=CREAM,step=32):
    line=""
    for word in words.split():
        candidate=(line+" "+word).strip()
        if font.size(candidate)[0]>w and line:text(surface,font,line,(x,y),color);y+=step;line=word
        else:line=candidate
    if line:text(surface,font,line,(x,y),color);y+=step
    return y
def slate(k,title,paragraphs,seconds):
    frame.fill(BG)
    pg.draw.rect(frame,(27,45,49),(864,0,416,720))
    # decorative table glyph, independent of reference artwork
    pg.draw.rect(frame,GOLD,(910,160,320,160),2,border_radius=18)
    pg.draw.rect(frame,(18,101,70),(922,172,296,136),border_radius=10)
    for i,n in enumerate((1,9,8,2,10,3)):
        frame.blit(r.sprites[n],(1072+(i//3)*20,214+(i%3)*22))
    text(frame,Label,"CUE / EIGHT   •   PROJECT DEMONSTRATION",(60,47),GOLD)
    text(frame,Label,k.upper(),(60,121),MINT)
    y=160
    for line in title.split('|'):
        text(frame,Big,line,(60,y));y+=66
    y+=23
    for p in paragraphs:
        y=wrap(frame,p,60,y,747,Med,CREAM,36)+20
    text(frame,Small,"Python  •  Pygame  •  Object-oriented design",(60,663),MUTED)
    snap(seconds)
def show(g,title,caption,seconds):
    r.draw(canvas,g)
    frame.fill(BG)
    frame.blit(pg.transform.smoothscale(canvas,(1152,648)),(64,0))
    pg.draw.line(frame,GOLD,(64,650),(1216,650),2)
    text(frame,Label,title.upper(),(66,660),GOLD)
    text(frame,Small,caption,(66,686),CREAM,max_width=1152)
    snap(seconds)
def shot(g,angle,power,title,caption,before=7,after=10):
    g.angle=angle%360;g.set_power(power)
    show(g,title,caption,before)
    assert g.shoot(angle,power)
    for _ in range(24*25):
        g.update(1/24)
        show(g,title,"Live simulation • fixed 240 Hz physics step",1/24)
        if g.state!="rolling":break
    assert g.state!="rolling"
    msg=" ".join(g.last_result.messages) or "No object ball pocketed; the turn changes."
    show(g,title,msg,after)
    print(title, g.history[0],g.last_result.messages,flush=True)

slate("01  /  Overview","CUE / EIGHT|Python billiards",[
"An original, local two-player pool game with a redesigned interface and an English codebase.",
"Created from the university project by Mohamed Aazouni, Khalid Aziz and Yassine Ait-Elhassan."],14)
g=GameSession(("Alex","Jordan"))
slate("02  /  Controls","Aim. Set power. Shoot.",[
"Move the pointer over the table to aim. Use the power slider, mouse wheel or arrow keys to set the strength.",
"Left-click the cloth, press Space or choose Shoot. Controls lock while balls are moving."],17)
show(g,"Opening position","Six pockets, sixteen balls, live scores and a guide to the first contact.",12)
shot(g,0,100,"Opening break","A full-power opening shot; the real engine simulates the rack.",8,10)
slate("03  /  Physics","One engine.|Two collision types.",[
"At every 1/240-second step, balls move, slow down through friction, enter pockets or rebound.",
"Equal-mass ball collisions exchange normal velocity components. Rail collisions reflect the perpendicular component."],20)
bank=GameSession(("Alex","Jordan"));place(bank,{0:(200,230),1:(600,150),8:(650,300)})
shot(bank,180,65,"Practice setup / rail rebound","An isolated practice position shows a rail rebound and gradual stopping.",8,11)
slate("04  /  Rules","The table is open",[
"The groups are not assigned on the break. A legal colour-ball pocket after the break selects solids or stripes.",
"The following arranged practice positions isolate each rule while the actual simulation resolves each shot."],17)
place(g,{0:(400,200),1:(400,75),2:(600,200),8:(640,320),9:(660,90)})
shot(g,270,60,"Practice setup / group assignment","The solid 1 is lined up with the middle pocket. The current player aims straight.",8,12)
place(g,{0:(400,200),2:(400,75),8:(640,320),9:(660,90)})
shot(g,270,60,"Practice setup / scoring and replay","Pocketing a ball of your assigned group scores one point and keeps your turn.",8,12)
scratch=GameSession(("Alex","Jordan"));place(scratch,{0:(400,100),1:(200,220),8:(650,320)})
shot(scratch,270,36,"Practice setup / scratch","The cue ball enters the top middle pocket. Observe foul feedback and automatic respot.",8,12)
place(g,{0:(400,200),8:(400,75),9:(660,90)})
shot(g,270,60,"Practice setup / legal eight-ball win","All solids were cleared before this shot. The eight ball is now the legal target.",8,13)
early=GameSession(("Alex","Jordan"));place(early,{0:(400,200),1:(650,220),8:(400,75)})
shot(early,270,60,"Practice setup / early eight-ball loss","The table is still open. Pocketing the eight early awards the win to the opponent.",7,10)
slate("05  /  Architecture","Small modules.|Clear responsibilities.",[
"Ball subclasses and Vector represent table objects. PhysicsEngine owns the rail and ball collisions.",
"Match invokes an ordered collection of Rule objects. GameSession coordinates input, simulation and rendering."],20)
slate("06  /  Quality","Regression tests",[
"The original suite covers vectors, balls, collisions, group assignment, fouls, wins and complete seeded matches.",
"Additional controller tests verify shot locking, power handling, aiming and reset. Run python -m unittest discover -v."],17)
slate("07  /  Verification","60 tests passed.",[
"The verified run includes 55 original regression cases and five new GameSession cases.",
"All passed locally using unittest on Python 3.12. The repository includes the actual test output and CI workflow."],16)
slate("08  /  Portfolio release","Ready for review.",[
"English documentation, a requirements file and small modules make the source easy to run and extend.",
"The desktop edition supports two local players. It intentionally does not implement online play or tournament-specific rules."],max(12,290-elapsed))
slate("09  /  Credits","Built together.",[
"Mohamed Aazouni",
"Khalid Aziz",
"Yassine Ait-Elhassan"],12)
print(f"Rendered {counter} unique frames; planned duration {elapsed:.1f}s",flush=True)
concat=enc/'frames.ffconcat'
concat.write_text("ffconcat version 1.0\n"+''.join(f"file '{n}'\nduration {t:.8f}\n" for n,t in entries)+f"file '{entries[-1][0]}'\n")
out=ROOT/'docs'/'Cue_Eight_Demo.mp4'
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(concat),'-vf','fps=30,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','24','-threads','4','-movflags','+faststart','-t',f'{elapsed:.3f}',str(out)],check=True)
print(out,flush=True);shutil.rmtree(enc)
