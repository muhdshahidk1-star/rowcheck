"""Synthetic benchmark. Run python stress.py from the repo root."""
import tempfile
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
from PIL import Image, ImageDraw
from audit import audit

def run():
    with tempfile.TemporaryDirectory() as tmp:
        ref, pdf = (Path(tmp)/s for s in ('ref.csv','out.pdf'))
        rows = [f'INV-{i:04} {1000+i}.00' for i in range(1,151)]
        ref.write_text('id,amount\n'+'\n'.join(s.replace(' ',',') for s in rows))
        cases = ['plain','headers','commas','wrapped','page_numbers','swap','drop','duplicate','unknown','raster_extra','blank_page']
        for case in cases:
            data = rows.copy()
            if case == 'swap':
                data[49:51] = ['INV-0050 1051.00','INV-0051 1050.00']
            if case == 'drop': data.pop(56)
            if case == 'duplicate': data[55]=data[54]
            if case == 'unknown': data[55]='INV-0999 1056.00'
            c = Canvas(str(pdf))
            for start in range(0,len(data),50):
                if case=='headers': c.drawString(40,800,'ID Amount')
                y=780
                for row in data[start:start+50]:
                    if case=='commas': row=row.replace(' 1',' 1,')
                    if case=='wrapped' and row==rows[55]:
                        c.drawString(40,y,row.split()[0])
                        y-=14
                        row=row.split()[1]
                    c.drawString(40,y,row)
                    y-=14
                if case=='page_numbers': c.drawString(40,35,f'Page {start//50+1} of 3')
                if case=='raster_extra' and not start:
                    img=Image.new('RGB',(210,20),'white')
                    ImageDraw.Draw(img).text((0,0),'INV-9999 7000.00',fill='black')
                    c.drawImage(ImageReader(img),40,35)
                c.showPage()
            if case=='blank_page': c.showPage()
            c.save()
            report=audit(ref,pdf)
            expected='matched' if case in cases[:5] else 'review'
            print(case, expected, report['status'], sorted(set(f['issue'] for f in report['findings'])))
            yield case,expected,report
if __name__=='__main__':
    list(run())
