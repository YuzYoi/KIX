"""Finish-specific artwork for T1's two 3F international card lounges.

The illuminated, fibre-lined portal survives the April 2026 name change.
https://b0y0.com/blog/articles/76
https://nicklee.tw/3238/kix-airside-lounge/
Perforated guard, blue accessible call button and small red no-smoking mark:
https://averylives.com/kansai-airport-north-lounge-jcb-review/
https://blog.ruikorea.com/kixlounge/
Fire hose label and glazing:
https://ci159.com/kansai-airport-202605/

All graphics are drawn at cook time. Fibre placement, individual grille
holes, lettering and tiny equipment stickers are approximate.
"""
from math import sin, cos, pi
from random import Random
from PIL import Image, ImageDraw
from canyon_signs import JA, JA_BOOK
from immigration_signs import fit
import card_access_signs
import card_north_signs
import card_south_signs


def _washi(horizontal):
    """Thin diagonal reeds at two depths in a warm translucent carrier."""
    rng=Random(27749+int(horizontal))
    w,h=(640,51) if horizontal else (72,392)
    k=3
    out=Image.new('RGB',(k*w,k*h))
    d=ImageDraw.Draw(out)
    for i in range(min(w,h)*k):
        # Darker beneath the two brass retaining battens.
        t=i/(min(w,h)*k)
        glow=sin(pi*t)**.48
        color=(round(231+24*glow),round(167+44*glow),round(71+39*glow))
        d.line((0,i,k*w,i) if horizontal else (i,0,i,k*h),color)
    d=ImageDraw.Draw(out,'RGBA')
    for _ in range(w*h//2):
        x,y=rng.randrange(w*k),rng.randrange(h*k)
        p,q=rng.uniform(-12,12),rng.uniform(-15,15)
        color=rng.choice(((116,67,25,13),(255,246,206,38)))
        d.line((x,y,x+p,y+q),color)
    for _ in range((w+h)//16):
        x,y=rng.randrange(w*k),rng.randrange(h*k)
        a=rng.uniform(-pi,pi)
        l=rng.uniform(60,230)*k
        u,v=cos(a)*l,sin(a)*l
        d.line((x-u,y-v,x+u,y+v),(124,89,30,rng.randrange(63,145)),rng.randrange(2,5))
        d.line((x-u-3,y-v,x+u-3,y+v),(255,243,175,120),2)
    return out.resize((w,h),Image.Resampling.LANCZOS)


def _mesh():
    t=Image.new('RGB',(324,942),'#A4A8A7')
    d=ImageDraw.Draw(t)
    for j in range(118):
        y=8*j
        for i in range(41):
            x=8*i+4*(j%2)
            d.ellipse((x-2,y-2,x+2,y+2),'#56595D')
            d.line((x-2,y+3,x+2,y+3),'#CCCECA')
    return t.resize((135,392),Image.Resampling.LANCZOS)


def _smoke():
    out=Image.new('RGB',(144,208),'#F4EEE6')
    d=ImageDraw.Draw(out)
    fit(out,(14,10,130,41),'禁  煙',JA,'#282626')
    d.rectangle((23,102,113,118),'#302C2E')
    d.line((89,95,82,84,90,77,85,68),'#302C2E',4)
    d.line((103,95,98,84,106,77,101,68),'#302C2E',4)
    d.ellipse((11,46,133,168),outline='#C52A26',width=11)
    d.line((29,63,114,151),'#C52A26',11)
    fit(out,(9,178,135,197),'NO SMOKING',JA,'#282626')
    return out.resize((52,76),Image.Resampling.LANCZOS)


def _access():
    out=Image.new('RGB',(160,160),'#27518C')
    d=ImageDraw.Draw(out)
    d.ellipse((43,10,74,41),'white')
    d.arc((20,56,106,142),8,252,'white',10)
    d.line((58,42,65,87,102,87,127,129,147,120),'white',11,joint='curve')
    d.line((61,65,101,65),'white',9)
    return out.resize((48,48),Image.Resampling.LANCZOS)


def _label(hose):
    out=Image.new('RGB',(120,43),'#B72824')
    fit(out,(8,6,112,37),'消 火 栓' if hose else '消 火 器',JA,'#FFF6E2')
    return out


def _lobby():
    # The small silver notice beside the rolling North screen, see image 5
    # at https://averylives.com/kansai-airport-north-lounge-jcb-review/
    # Only the headings and subjects are distinguishable. Wording is fitted.
    im=Image.new('RGB',(244,158),'#352F31')
    d=ImageDraw.Draw(im)
    d.rectangle((8,8,56,26),outline='#DEDAD3')
    fit(im,(12,13,52,22),'NOTICE',JA,'#FAF0DE')
    fit(im,(63,10,219,23),'ラウンジご利用時のお願い',JA,'#FAF0DE')
    for i,(kind,ja,en) in enumerate((
        ('food','飲食物の持ち込みはご遠慮ください','No outside food or drinks'),
        ('phone','通話は電話ブースでお願いします','Please use the phone booth for calls'),
        ('voice','大声での会話はご遠慮ください','Please keep your voice down'))):
        y=34+39*i
        card_access_signs._prohibit(im,(10,y,39,y+29),kind)
        fit(im,(48,y+1,226,y+12),ja,JA_BOOK,'#FFF5EC')
        fit(im,(48,y+16,223,y+24),en,JA_BOOK,'#EFE6D9')
    return im


def signs():
    out={'card_lit_washi_side':_washi(False),
         'card_lit_washi_head':_washi(True),
         'card_panel_mesh':_mesh(),
         'card_print_lobby_n':_lobby(),
         'card_film_smoke':_smoke(),
         'card_film_wheel':_access(),
         'card_panel_fire':_label(False),
         'card_panel_hose':_label(True)}
    for source in (card_access_signs,card_north_signs,card_south_signs):
        parts=source.signs()
        assert not set(parts).intersection(out)
        out.update(parts)
    return out
