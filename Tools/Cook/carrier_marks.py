"""Vector originals used by KIX passenger displays. Offline only.

NH.svg is ANA's complete lockup, including its two independent A outlines,
the stepped fin and the Star Alliance wordmark and 15 facets.
https://www.ana.co.jp/common-layout2/images/www2/star_alliance_ver2.svg

CA.svg is the original 32 contiguous PDF paths with their transforms, not
retypeset lettering. Japan transfer guide p.15, final 32 paths of the mark
(3 phoenix, 8 Latin, 21 calligraphic). CMYK converted to sRGB by MuPDF.
https://www.airchina.us/go/2025.12-13/images/infoservice/jptranguide.pdf#page=15
PDF SHA256 16897b05001b7660a5470f69d381a592f9211e2810163672929a8f2b6d9172c1
On that page, get_drawings()[27:59], get_svg_image() paths [58:90].
The viewBox uses the extrema of the curves with 0.001 pt of edge padding.

Only the texture atlases enter the app. Missing artwork fails the cook so
a substituted font cannot silently reach a sign or a desk.
"""
from functools import lru_cache
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from PIL import Image

ROOT=Path(__file__).resolve().parents[2]/'Assets'/'Source'/'CarrierMarks'
# Measured bounds, in the unmodified ANA artwork coordinate system.
BOUNDS={
    'NH': (30.76,31.24,265.28,90.97),
    'alliance': (372.84,50.89,680.43,76.82),
    'star': (700.53,35.13,755.12,87.08),
}


# The secondary sources below only supply carrier identities. Counter,
# route and time data always come from the local scene ledger.
# LH, SQ, OZ and ZH: ANA Wings, February 2026 p.139 (URL in each SVG).
# MU and SkyTeam: China Eastern Annual Report p.1, original roundel and type
# https://www.ceair.com/global/en_static/AboutChinaEasternAirlines/intoEasternAirlines/InvestorRelations/announcement/HongKongStockExchange/hkExcReleased2023/202305/P020230504333998054387.pdf
# CZ: https://www.hkexnews.hk/listedco/listconews/sehk/2022/0425/2022042501459.pdf#page=1
# HX: https://www.logo.wine/a/logo/Hong_Kong_Airlines/Hong_Kong_Airlines-Logo.wine.svg
# JX: https://www.starlux-airlines.com/assets/icons/svg/logo-colored.svg
#     https://www.starlux-airlines.com/assets/icons/svg/company-name.svg
# HX coordinates checked against https://content.hongkongairlines.com/webfile//logo/img_Logo.png
# SC: traced from the Shandong Airlines masthead, including the traditional
# 山東航空公司. https://www.sda.cn/uploads/1/sddc20200501.pdf#page=1
# Colour proof: https://www.sda.cn/static/imgs/logo.36d0f3b.png
# UO: Soaring Symbols 0.6.6, cross-checked against Cathay's annual report
# https://www.hkexnews.hk/listedco/listconews/sehk/2025/0407/2025040701343_c.pdf#page=118
# PR: https://commons.wikimedia.org/wiki/File:Philippine_Airlines_logo.svg
# CI: https://calec.china-airlines.com/csr/download/2024/2024-CSR.pdf#page=2
# White space separates the plum blossom at left and the wordmark. The
# PDF's six radial gradients are preserved by rendering on transparent black.
# 5J: original embedded object 5, Cebu Pacific agent portal, page 1
# https://help.cebupacificair.com/storage/1/1/cache/10077.pdf
# JL: https://furusato.jal.co.jp/img/common/com_logo_jalVerrtical.svg
# OW: https://www.oneworld.com/images/logo-small.png?fm=webp&q=80
# JGC: photo-registered print contours (sources embedded in JGC.svg).
# CA-welcome.png: original shaded reconstruction of the F15 waving pose.
# https://ameblo.jp/ryocolatesundae/entry-12874496930.html
# This 720x930 illustration is independent of the official CA master.

# Reversed paints keep contrasting accents intact (e.g. T'way's green tick).
REVERSE={
    'LH':('#18244f',), 'TW':('#c82f26',), 'ZE':('#d12149','#4c5c65'), 'WE':('#001ee6',),
    'HO':('#d2ac89','#ffffff'), 'SQ':('#252b63',), 'CX':('#005d63',),
    'HX':('#000000',), 'GK':('#ff5114',),'SkyTeam':('#002f7b',),
    'VJ':('#ed1d24',), 'diamond':('#852a40',),
}


def _jal(root,key):
    # The complete vertical group, the small mark, and standalone text all
    # share one source. Horizontal spacing measured from oneworld.com/members/
    # japan-airlines. Keep both groups at their own native aspect ratio.
    shapes=[e for e in root.iter() if e.tag in ('path','circle','polygon')]
    if len(shapes)!=16:raise ValueError('Unexpected Japan Airlines master')
    icon=[shapes[0],*shapes[-2:]]
    letters=shapes[1:-2]
    if key=='JL-symbol':
        root[:]=icon
        return (38.9,0.,52.2,52.2)
    if key=='JL-type':
        root[:]=letters
        return (0.,62.3,130.,7.6)
    if key=='JL-strip':
        root[:]=[]
        for items,m,u,v in ((icon,2.27116486,-92.62094208,40.630331),
                            (letters,7.91846154,162.6,-422.91030769)):
            group=ET.SubElement(root,'g',transform=f'matrix({m},0,0,{m},{u},{v})')
            group[:]=items
        return (0.,44.,1192.,112.)
    return (0.,0.,130.,69.9)


def _master(key,background,reverse=False):
    ana=key in BOUNDS
    source='NH' if ana else 'JL' if key.startswith('JL-') else key
    root=ET.parse(ROOT/(source+'.svg')).getroot()
    for el in root.iter():
        el.tag=el.tag.split('}')[-1]
    # MuPDF does not cascade classes. Resolve their solid fills locally
    # instead of changing any source outline.
    colors=dict(re.findall(r'\.([\w-]+)\s*\{\s*fill:\s*([^;}]+)', '\n'.join(
        css.text or '' for css in root.iter('style'))))
    for el in root.iter():
        if el.get('class') in colors:
            el.set('fill',colors[el.attrib.pop('class')])
        if reverse and key=='VJ' and 'style' in el.attrib:
            el.set('style',el.get('style').replace('#ed1d24','#ffffff'))
        if (reverse or key=='diamond') and el.get('fill','').lower() in REVERSE.get(key,()):
            el.set('fill','#ffffff')
        elif key=='HO' and not reverse and el.get('fill')=='#ffffff':
            el.set('fill','#752b4e')
    if ana:
        alliance,emblem=root.findall('g')
        letters,star=alliance.findall('g')
        body={'NH':emblem,'alliance':letters,'star':star}[key]
        if key=='alliance':body.set('fill','#FFFFFF')
        x,y,r,b=BOUNDS[key]
        w,h=r-x,b-y
        root[:]=[body]
    elif source=='JL':
        x,y,w,h=_jal(root,key)
    else:
        x,y,w,h=map(float,root.get('viewBox').split())
    root.set('viewBox',f'{x} {y} {w} {h}')
    # Opaque base at the correct colour. Sampling a white matte on a dark
    # screen would create halos around hairlines.
    width=min(2464,round(1152*w/h))
    height=round(width*h/w)
    root.set('width',str(width))
    root.set('height',str(height))
    if background is not None:
        root.insert(0,ET.Element('rect',x=str(x-2),y=str(y-2),width=str(w+4),height=str(h+4),fill=background))
    return ET.tostring(root),width,height


@lru_cache(maxsize=32)
def mark(key,background,reverse=False):
    import fitz
    if key in ('5J','oneworld','CI','CI-rows','CA-welcome'):
        filename='5J.jpeg' if key=='5J' else key+'.png'
        with Image.open(ROOT/filename) as img:
            if key=='5J':
                # The source is a page header. Remove the unequal margins
                # before fitting the Cebu Pacific mark into a 4-column menu.
                return img.convert('RGB').crop((55,64,392,146))
            rgba=img.convert('RGBA')
            if background is None:return rgba
            out=Image.new('RGB',img.size,background)
            if key=='CI' and reverse:
                rgba.paste('#ffffff',(535,0,img.width,img.height))
            out.paste(rgba,(0,0),img.getchannel('A'))
            return out
    svg,w,h=_master(key,background,reverse)
    with fitz.open('svg',svg) as doc:
        pix=doc[0].get_pixmap(colorspace=fitz.csRGB,alpha=background is None)
        if (pix.width,pix.height)!=(w,h):
            raise ValueError((key,pix.width,pix.height,w,h))
        if background is None:
            return Image.frombytes('RGBa',(w,h),pix.samples).convert('RGBA')
        return Image.frombytes('RGB',(w,h),pix.samples)
