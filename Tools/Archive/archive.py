#!/usr/bin/env python3
"""Check KIX reference files without network access. Use --deep to render and decode, --index to rebuild."""
import argparse
import base64
import hashlib
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / 'References'
DATA = ROOT / 'catalog.json'


def check_catalog(cat):
    ids = set()
    paths = set()
    sums = set()
    for row in cat['files']:
        dst = (ROOT / row['path']).resolve()
        if ROOT not in dst.parents or row['path'] in paths or row['id'] in ids:
            raise ValueError('Invalid or repeated entry: ' + row['id'])
        if row['sha256'] in sums:
            raise ValueError('Repeated file: ' + row['path'])
        ids.add(row['id'])
        paths.add(row['path'])
        sums.add(row['sha256'])
    for item in cat['online']:
        if item['local'] and item['local'] not in ids:
            raise ValueError('Unresolved cross-reference: ' + item['local'])
    parts = {p['folio'] for p in cat['files'] if 'folio' in p}
    extra = {p['page'] for p in cat['bound_only']}
    if len(parts) != 120 or len(extra) != 4 or parts & extra:
        raise ValueError('Check the FRP cross-reference.')


def preview(page, folio):
    # Page-sized papers remain intact. Show the framed exhibit on individual archive sheets.
    import fitz
    bounds = page.rect
    if folio:
        images = [m for m in page.get_image_info() if m['width'] != 354]
        if images:
            bounds = fitz.Rect(max(images, key=lambda m: m['width'] * m['height'])['bbox'])
    scale = min(504 / bounds.width, 348 / bounds.height)
    pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=bounds, alpha=False, colorspace=fitz.csRGB)
    return 'data:image/jpeg;base64,' + base64.b64encode(pix.tobytes('jpeg', jpg_quality=84)).decode()


def verify(entry, deep, build, sheet_images):
    f = ROOT / entry['path']
    buf = f.read_bytes()
    if len(buf) != entry['bytes'] or hashlib.sha256(buf).hexdigest() != entry['sha256']:
        raise ValueError('Size or SHA-256 mismatch')
    if not (build or deep):
        return
    if 'pages' in entry:
        import fitz
        if not buf.startswith(b'%PDF-'):
            raise ValueError('Incorrect PDF header')
        with fitz.open('pdf', buf) as doc:
            if doc.needs_pass or len(doc) != entry['pages'] or not 1 <= entry['focus'] <= len(doc):
                raise ValueError('Encrypted, unexpected page count or invalid page link')
            if deep:
                for p in doc:
                    s = min(0.8, 820 / max(p.rect.width, p.rect.height))
                    pix = p.get_pixmap(matrix=fitz.Matrix(s,s), colorspace=fitz.csGRAY, alpha=False)
                    if not (pix.width and pix.height):
                        raise ValueError('Invalid page ' + str(p.number + 1))
                if entry.get('group') == '原始图纸':
                    # Cover text differs even when the two archive scans are the same.
                    exhibits = [m for m in doc[0].get_image_info(hashes=True)
                                if m['width'] != 354 or m['height'] != 354]
                    main = max(exhibits, key=lambda x: x['width'] * x['height'])
                    sheet_images.setdefault(main['digest'], []).append(entry['id'])
            if build:
                entry['preview'] = preview(doc[entry['focus']-1], 'folio' in entry)
    else:
        from PIL import Image
        with Image.open(f) as im:
            im.load()
            if list(im.size) != entry['pixels']:
                raise ValueError('Unexpected dimensions')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--index', action='store_true', help='Build offline HTML with PyMuPDF and Pillow')
    parser.add_argument('--deep', action='store_true', help='Decode pictures and render every PDF page')
    args=parser.parse_args()
    catalog=json.loads(DATA.read_text(encoding='utf-8'))
    check_catalog(catalog)
    errors=[]
    sheet_images={}
    for entry in catalog['files']:
        try:
            verify(entry, args.deep, args.index, sheet_images)
        except Exception as error:
            errors.append(f"{entry['path']} — {error}")
    if errors:
        raise SystemExit('\n'.join(errors))
    if args.index:
        html=(HERE / 'index.template.html').read_text(encoding='utf-8')
        if html.count('/*KIX_DATA*/') != 1:
            raise ValueError('Unexpected template')
        content=json.dumps(catalog, ensure_ascii=False, separators=(',', ':')).replace('<',r'\u003c')
        html=html.replace('/*KIX_DATA*/',content)
        target=ROOT / 'index.html'
        temp=target.with_suffix('.html.tmp')
        temp.write_text(html,encoding='utf-8')
        temp.replace(target)
    files=catalog['files']
    print('Verified',len(files),'files,',sum(r.get('pages',0) for r in files),'PDF pages,',sum(r['bytes'] for r in files),'bytes.')
    print(dict(Counter(Path(r['path']).suffix for r in files)))
    if args.deep:
        print('Rendered all pages and decoded all images.')
        print('Distinct drawing images:', len(sheet_images))
        for names in sheet_images.values():
            if len(names) > 1:
                print('Shared scan; check before measuring:', ', '.join(names))
    if args.index:
        print('Index:',target)


if __name__=='__main__':
    main()
