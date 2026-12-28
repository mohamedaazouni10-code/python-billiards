"""Original desktop interface, rendered with Pygame. No external art required."""
import argparse
import math
import random
import pygame as pg
from config import BALL_RADIUS
from session import GameSession

W,H = 1280,720
X,Y,S = 64,186,1.05
TW,TH = 840,420
BG=(14,22,27); PANEL=(26,39,45); LINE=(52,69,73)
CREAM=(242,238,220); MUTED=(152,172,171); GOLD=(221,179,102); MINT=(112,212,174)
COLORS={1:(245,189,40),2:(37,97,209),3:(209,49,55),4:(127,71,176),5:(239,127,44),6:(38,143,82),7:(128,45,44),8:(23,29,31)}
def xy(x,y):return round(X+x*S),round(Y+y*S)
def rect(surface, color, box, r=0, width=0):pg.draw.rect(surface,color,box,width,border_radius=r)
def text(surface, font, label, point, color=CREAM, align="left", max_width=None):
    label=str(label)
    if max_width:
        while len(label)>3 and font.size(label)[0]>max_width:label=label[:-2]+"…"
    p=font.render(label,True,color);r=p.get_rect()
    if align=="right":r.topright=point
    elif align=="center":r.midtop=point
    else:r.topleft=point
    surface.blit(p,r)

class Renderer:
    def __init__(self):
        pg.font.init()
        self.fonts={n:pg.font.SysFont("segoeui,dejavusans,arial",size,bold=bold) for n,size,bold in [('brand',30,True),('title',21,True),('body',17,False),('small',13,False),('label',12,True),('score',35,True),('ball',10,True)]}
        self.base=self._base()
        self.sprites={n:self._ball(n) for n in range(16)}
    def t(self,s,f,value,p,c=CREAM,**kw):text(s,self.fonts[f],value,p,c,**kw)
    def _base(self):
        s=pg.Surface((W,H));s.fill(BG)
        # a restrained blue-black gradient, warm metal and green felt
        for y in range(H):
            a=y/H;pg.draw.line(s,(int(18-6*a),int(30-9*a),int(35-8*a)),(0,y),(W,y))
        rng=random.Random(8)
        rect(s,(6,11,14),(28,146,912,492),34)
        rect(s,(102,74,47),(28,142,912,492),32)
        rect(s,(180,132,73),(32,146,904,484),29)
        rect(s,(38,31,26),(36,150,896,476),25)
        for i in range(450):
            x=rng.randrange(50,924); yy=rng.choice([rng.randrange(151,171),rng.randrange(607,623)])
            pg.draw.line(s,rng.choice([(63,47,35),(82,60,41),(47,38,31)]),(x,yy),(min(x+rng.randrange(3,25),924),yy))
        rect(s,(40,93,71),(48,168,872,456),19)
        rect(s,(13,83,57),(56,178,856,436),11)
        # finely graded cloth, subtle randomized weave
        for y in range(TH):
            strength=1-abs(y-TH/2)/(TH/2)
            pg.draw.line(s,(14+int(8*strength),83+int(23*strength),60+int(11*strength)),(X,Y+y),(X+TW,Y+y))
        for _ in range(4500):
            px=rng.randrange(X,X+TW); py=rng.randrange(Y,Y+TH); c=s.get_at((px,py))
            d=rng.choice([-5,-3,3,5]);s.set_at((px,py),tuple(max(0,min(255,c[i]+d)) for i in range(3)))
        for k in range(1,8):
            px=X+k*TW/8
            for yy in [158,618]:
                pg.draw.polygon(s,GOLD,[(px,yy-3),(px+5,yy),(px,yy+3),(px-5,yy)])
        for k in range(1,4):
            py=Y+k*TH/4
            for xx in [44,924]:
                pg.draw.polygon(s,GOLD,[(xx,py-5),(xx+3,py),(xx,py+5),(xx-3,py)])
        # Head string and rack spot, subtle visual reference.
        pg.draw.line(s,(37,116,87),xy(200,22),xy(200,378),1)
        pg.draw.circle(s,(85,153,119),xy(560,200),3)
        for x in [0,400,800]:
            for y in [0,400]:
                pos=xy(x,y);pg.draw.circle(s,(10,15,15),pos,25);pg.draw.circle(s,(169,139,91),pos,25,2)
                pg.draw.circle(s,(3,7,8),pos,20);pg.draw.arc(s,(62,73,68),(pos[0]-17,pos[1]-17,34,34),math.pi,math.pi*1.85,2)
        return s
    def _ball(self,n):
        # True spherical lighting in an original, generated sprite.
        size=44;r=size/2-1;surf=pg.Surface((size,size),pg.SRCALPHA)
        col=(232,231,214) if n==0 else COLORS[n-8 if n>8 else n]
        for j in range(size):
            for i in range(size):
                dx=(i-r)/r;dy=(j-r)/r;rr=dx*dx+dy*dy
                if rr>1:continue
                z=math.sqrt(1-rr);lam=max(0,(-.35*dx-.45*dy+.82*z))
                spec=max(0,(-.36*dx-.46*dy+.81*z))**25
                base=(234,234,221) if n>8 and abs(dy)>.43 else col
                rgb=tuple(min(255,int(v*(.36+.7*lam)+85*spec)) for v in base)
                surf.set_at((i,j),(*rgb,255))
        if n:
            pg.draw.circle(surf,(239,239,223),(22,22),10)
            self.t(surf,'ball',n,(22,16),(18,21,24),align='center')
        return pg.transform.smoothscale(surf,(23,23))
    def ball(self,s,n,pos):
        pg.draw.ellipse(s,(9,53,35),(pos[0]-10,pos[1]+3,23,13))
        s.blit(self.sprites[n],(pos[0]-11,pos[1]-11))
    def draw(self,s,g):
        s.blit(self.base,(0,0))
        # title and status
        self.t(s,'brand','CUE / EIGHT',(34,23));self.t(s,'small','LOCAL TWO-PLAYER POOL',(36,62),MUTED)
        rect(s,PANEL,(995,25,252,47),12);self.t(s,'label','MATCH  /  8-BALL',(1011,40),GOLD)
        self.t(s,'small',f'SHOT {g.shot_count+1:02d}',(1230,39),MUTED,align='right')
        for index,p in enumerate(g.match.players):
            x=295+index*340;active=p is g.match.current_player and not g.match.finished
            rect(s,PANEL,(x,20,326,100),15)
            rect(s,GOLD if active else LINE,(x,20,326,100),15,2 if active else 1)
            self.t(s,'label','AT THE TABLE' if active else 'WAITING',(x+17,32),GOLD if active else MUTED)
            self.t(s,'title',p.name,(x+17,52),max_width=235)
            self.t(s,'small',p.group.upper()+'S' if p.group else 'OPEN TABLE',(x+17,84),MINT if p.group else MUTED)
            self.t(s,'score',p.score,(x+307,48),align='right')
        if g.state=='aim':
            q=g.table.cue_ball.position;angle=math.radians(g.angle);dx,dy=math.cos(angle),math.sin(angle)
            start=xy(q.x,q.y);distance=g.aim_distance();end=xy(q.x+distance*dx,q.y+distance*dy)
            # Guide lies in cloth; cue drawn behind ball, staying within table bounds.
            clip=s.get_clip();s.set_clip((X-15,Y-15,TW+30,TH+30))
            for k in range(3,int(distance),10):
                pg.draw.circle(s,(192,222,204),xy(q.x+dx*k,q.y+dy*k),1)
            pg.draw.circle(s,(226,238,216),end,12,1)
            pull=18+g.power*.22;near=xy(q.x-dx*pull,q.y-dy*pull);far=xy(q.x-dx*(pull+190),q.y-dy*(pull+190));mid=xy(q.x-dx*(pull+73),q.y-dy*(pull+73))
            pg.draw.line(s,(32,25,21),far,near,9);pg.draw.line(s,(159,100,52),far,mid,7);pg.draw.line(s,(232,194,131),mid,near,5);pg.draw.circle(s,(116,188,201),near,3)
            s.set_clip(clip)
        for b in g.table.balls:
            if not b.pocketed:self.ball(s,b.number,xy(b.position.x,b.position.y))
        # controls and scoreboard sidebar
        x=956; width=292
        rect(s,PANEL,(x,142,width,492),18);rect(s,LINE,(x,142,width,492),18,1)
        self.t(s,'label','SHOT CONTROL',(x+20,159),GOLD)
        state={'aim':'Ready to shoot','rolling':'Balls in motion','finished':'Match complete'}[g.state]
        self.t(s,'title',state,(x+20,182),MINT)
        self.t(s,'small','POWER',(x+20,229),MUTED);self.t(s,'title',f'{g.power}%',(x+width-20,219),align='right')
        rect(s,(9,19,23),(x+20,251,width-40,15),8);rect(s,GOLD,(x+20,251,round((width-40)*g.power/100),15),8) if g.power else None
        self.t(s,'small','Scroll / Up / Down',(x+20,274),MUTED)
        rect(s,GOLD if g.state=='aim' else LINE,(x+20,301,width-40,43),10)
        self.t(s,'title','SHOOT  •  SPACE',(x+width//2,310),BG if g.state=='aim' else MUTED,align='center')
        pg.draw.line(s,LINE,(x+20,365),(x+width-20,365))
        self.t(s,'label','POCKETED BALLS',(x+20,380),GOLD)
        balls=[b.number for b in g.table.balls if b.pocketed and b.number]
        if not balls:self.t(s,'small','No object balls pocketed yet.',(x+20,410),MUTED)
        else:
            for i,n in enumerate(sorted(balls)):self.ball(s,n,(x+32+i%8*29,420+i//8*30))
        pg.draw.line(s,LINE,(x+20,479),(x+width-20,479))
        self.t(s,'label','LAST SHOT',(x+20,494),GOLD)
        if g.history:
            name,foul,nums=g.history[0]
            self.t(s,'body',f'{name}  /  {"FOUL" if foul else "COMPLETE"}',(x+20,516),(239,149,128) if foul else MINT,max_width=252)
            self.t(s,'small','Pocketed: '+(', '.join(map(str,nums)) if nums else 'none'),(x+20,546),MUTED,max_width=252)
        else:self.t(s,'small','Waiting for the opening break.',(x+20,518),MUTED)
        self.t(s,'small','R  New rack     ESC  Quit',(x+20,601),MUTED)
        # feedback footer
        rect(s,(23,36,41),(28,648,1220,50),12)
        status=g.messages[-1] if g.messages else ''
        if len(g.messages)>1 and g.state!='rolling':status='  •  '.join(g.messages[:2])
        self.t(s,'body',status,(46,662), (239,149,128) if (g.last_result and g.last_result.foul and g.state!='rolling') else CREAM,max_width=1160)
        if g.state=='finished':
            overlay=pg.Surface((TW,TH),pg.SRCALPHA);overlay.fill((8,18,20,180));s.blit(overlay,(X,Y))
            rect(s,PANEL,(X+180,Y+113,480,180),20)
            self.t(s,'label','MATCH COMPLETE',(X+420,Y+132),GOLD,align='center')
            self.t(s,'score',g.match.winner.name+' wins!',(X+420,Y+169),align='center',max_width=440)
            self.t(s,'body','Press R to play another match',(X+420,Y+242),MUTED,align='center')
        return s

def main():
    parser=argparse.ArgumentParser(description='Cue / Eight — local 8-ball pool')
    parser.add_argument('names',nargs='*');args=parser.parse_args()
    names=tuple(args.names) if len(args.names)==2 else ('Player 1','Player 2')
    if len(args.names) not in (0,2):parser.error('Provide either zero or two player names.')
    pg.init()
    screen=pg.display.set_mode((W,H),pg.RESIZABLE)
    pg.display.set_caption('Cue / Eight — Python Billiards')
    canvas=pg.Surface((W,H));renderer=Renderer();g=GameSession(names);clock=pg.time.Clock()
    running=True
    def coords(p):
        w,h=screen.get_size();scale=min(w/W,h/H);return ((p[0]-(w-W*scale)/2)/scale,(p[1]-(h-H*scale)/2)/scale)
    while running:
        dt=clock.tick(60)/1000
        for event in pg.event.get():
            if event.type==pg.QUIT:running=False
            elif event.type==pg.VIDEORESIZE:screen=pg.display.set_mode((max(640,event.w),max(360,event.h)),pg.RESIZABLE)
            elif event.type==pg.MOUSEMOTION:
                mx,my=coords(event.pos)
                if X-20<=mx<=X+TW+20 and Y-20<=my<=Y+TH+20:g.aim((mx-X)/S,(my-Y)/S)
                elif event.buttons[0] and 976<=mx<=1228 and 240<=my<=280:g.set_power((mx-976)/252*100)
            elif event.type==pg.MOUSEBUTTONDOWN and event.button==1:
                mx,my=coords(event.pos)
                if X-20<=mx<=X+TW+20 and Y-20<=my<=Y+TH+20:
                    g.aim((mx-X)/S,(my-Y)/S);g.shoot()
                elif 976<=mx<=1228 and 240<=my<=280:g.set_power((mx-976)/252*100)
                elif 976<=mx<=1228 and 301<=my<=344:g.shoot()
            elif event.type==pg.MOUSEWHEEL:g.set_power(g.power+5*event.y)
            elif event.type==pg.KEYDOWN:
                if event.key==pg.K_ESCAPE:running=False
                elif event.key==pg.K_SPACE:g.shoot()
                elif event.key==pg.K_UP:g.set_power(g.power+5)
                elif event.key==pg.K_DOWN:g.set_power(g.power-5)
                elif event.key==pg.K_r and g.state!='rolling':g.reset()
        g.update(dt);renderer.draw(canvas,g)
        w,h=screen.get_size();scale=min(w/W,h/H);size=(max(1,round(W*scale)),max(1,round(H*scale)))
        screen.fill(BG);screen.blit(pg.transform.smoothscale(canvas,size),((w-size[0])//2,(h-size[1])//2));pg.display.flip()
    pg.quit()
if __name__=='__main__':main()
