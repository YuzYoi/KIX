"""Public-side fittings from the references in t2_lobby_services and t2_rental."""
from PIL import Image,ImageDraw
from canyon_signs import FONT,JA,legend
PAPER='#F4F4EF'
NAVY='#183663'
BLUE='#1F559F'


def _line(d,rect,t,c=NAVY,face=FONT):
    legend(d,rect,t,rect[3]-rect[1]+1,c,face,'center')


def _rental(out):
    # The overhead sign and product name are legible in Telecom Square
    # photo 27. Both LCD arrangements are generic, with no on-screen rates.
    im=Image.new('RGB',(240,45),PAPER)
    d=ImageDraw.Draw(im)
    d.rectangle((3,10,21,31),NAVY)
    d.ellipse((6,14,13,21),PAPER)
    d.ellipse((11,14,18,21),PAPER)
    d.polygon(((6,19),(18,19),(12,28)),PAPER)
    _line(d,(24,7,115,21),'海外旅行保険',NAVY,JA)
    _line(d,(24,24,115,35),"Traveler's Insurance")
    d.rectangle((119,10,137,31),NAVY)
    for r in (4,8):
        d.arc((128-r,21-r,128+r,21+r),220,320,PAPER,1)
    d.rectangle((123,22,133,27),PAPER)
    _line(d,(141,3,235,12),'Wi-Fi')
    _line(d,(141,13,235,26),'レンタルボックス',NAVY,JA)
    _line(d,(141,27,235,38),'Wi-Fi Rental Box')
    out['panel_int_insurance']=im
    im=Image.new('RGB',(100,24),PAPER)
    d=ImageDraw.Draw(im)
    d.rectangle((2,3,35,21),'#009899')
    _line(d,(3,5,34,18),'MS&AD',PAPER)
    _line(d,(38,4,98,19),'三井住友海上','#465A5A',JA)
    out['lit_int_insurer']=im
    im=Image.new('RGB',(94,18),'#17191B')
    _line(ImageDraw.Draw(im),(1,1,92,17),'WiFiBOX','#D0D1D1')
    out['film_int_box']=im
    im=Image.new('RGB',(72,36),'#15273A')
    d=ImageDraw.Draw(im)
    _line(d,(2,1,69,12),'WiFiBOX',PAPER)
    for x in (3,26,49):
        d.rectangle((x,16,x+19,30),'#B1D7FA')
        for j in (19,23,27):
            d.line((x+3,j,x+15,j),'#567FAA')
    out['lcd_int_rental']=im
    im=Image.new('RGB',(80,44),'#BCDDD9')
    d=ImageDraw.Draw(im)
    _line(d,(3,3,77,19),'海外旅行保険','#006367',JA)
    d.rounded_rectangle((5,23,74,41),3,'#005A62')
    _line(d,(9,26,71,39),'Insurance',PAPER)
    out['lcd_int_insurance']=im


def signs():
    im=Image.new('RGB',(88,44),PAPER)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((3,6,33,37),3,NAVY)
    for r in (5,9,13):
        d.arc((18-r,29-r,18+r,29+r),220,320,PAPER,2)
    d.ellipse((16,27,20,31),PAPER)
    _line(d,(36,6,84,19),'Wi-Fi')
    _line(d,(36,24,84,37),'SIM Card')
    out={'panel_int_sim':im}
    _rental(out)
    im=Image.new('RGB',(64,93),PAPER)
    d=ImageDraw.Draw(im)
    d.rectangle((17,4,47,34),NAVY)
    d.ellipse((21,6,36,21),outline=PAPER)
    _line(d,(20,8,37,19),'¥',PAPER)
    _line(d,(30,19,46,31),'$',PAPER)
    _line(d,(4,39,60,58),'両替',NAVY,JA)
    _line(d,(2,62,62,75),'Currency')
    _line(d,(2,75,62,88),'Exchange')
    out['panel_int_money']=im
    im=Image.new('RGB',(45,61),PAPER)
    d=ImageDraw.Draw(im)
    _line(d,(1,2,44,9),'EXCHANGE','#922526')
    d.rectangle((6,14,23,29),outline='#668660',width=2)
    d.ellipse((17,18,31,32),fill='#D9AA43')
    for y in (34,45):
        d.rectangle((3,y,41,y+3),'#467556')
        for k in range(2):
            d.line((4,y+5+2*k,39,y+5+2*k),'#9D9E9A')
    out['print_int_money']=im
    im=Image.new('RGB',(133,26),BLUE)
    d=ImageDraw.Draw(im)
    d.rectangle((87,0,133,25),PAPER)
    _line(d,(2,4,84,22),'Smart Pickup',PAPER)
    _line(d,(89,4,131,12),'GLOBAL')
    _line(d,(89,13,131,23),'WiFi')
    out['lcd_int_pickup']=im
    im=Image.new('RGB',(50,22),NAVY)
    d=ImageDraw.Draw(im)
    _line(d,(2,2,48,11),'RETURN',PAPER)
    _line(d,(2,12,48,21),'BOX',PAPER)
    out['film_int_return']=im
    # Lit faces are white in the July 2026 photograph.
    im=Image.new('RGB',(288,34),PAPER)
    d=ImageDraw.Draw(im)
    for i,c in enumerate(('#009FBA','#185CB1','#CB478E')):
        d.rounded_rectangle((4+5*(i%2),7+5*i,12+5*(i%2),15+5*i),3,c)
    _line(d,(20,5,62,28),'KIX',BLUE)
    _line(d,(66,6,282,28),'CURRENCY EXCHANGE',BLUE)
    out['lit_int_forex']=im
    im=Image.new('RGB',(238,56),'#D3E6EF')
    d=ImageDraw.Draw(im)
    for x in (28,48):
        d.ellipse((x-15,13,x+15,43),BLUE)
        for r in (6,10):
            d.arc((x-r,34-r,x+r,34+r),220,320,PAPER,2)
        d.ellipse((x-2,32,x+2,36),PAPER)
    _line(d,(70,9,229,46),'GLOBAL WiFi',BLUE)
    out['lit_int_wifi']=im
    return {'t2_'+k:v for k,v in out.items()}
