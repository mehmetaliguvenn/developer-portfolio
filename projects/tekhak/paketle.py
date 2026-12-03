"""Build the portable Windows release from curated source files and a verified CPython runtime."""
import argparse,hashlib,io,tempfile,urllib.request
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from uygulama.core import VERSION
ROOT=Path(__file__).resolve().parent
URL='https://www.python.org/ftp/python/3.14.8/python-3.14.8-embed-amd64.zip'
SHA256='a93abe456ab01bd96d7a085b3cdb6566b3063f4241360d114142fbdb07f0a310'
ITEMS=['BASLAT.cmd','YEDEGI_GERI_YUKLE.cmd','BASLANGIC.txt','README.md','README.en.md','ENTEGRASYON.md',
       'onizleme.webp','paketle.py','.gitignore','uygulama','testler','tasarim','ornekler','lisanslar']
def build(runtime,output):
    if runtime:raw=runtime.read_bytes()
    else:
        with urllib.request.urlopen(URL,timeout=120) as r:raw=r.read()
    if hashlib.sha256(raw).hexdigest()!=SHA256:raise ValueError('Windows çalışma paketinin SHA-256 değeri beklenenden farklı.')
    output.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.NamedTemporaryFile(dir=output.parent,delete=False) as temp:tmp=Path(temp.name)
    try:
        with ZipFile(tmp,'w',ZIP_DEFLATED,compresslevel=6) as dest:
            for item in ITEMS:
                p=ROOT/item
                if not p.exists():raise FileNotFoundError(p)
                for f in sorted(p.rglob('*')) if p.is_dir() else [p]:
                    if f.is_file() and '__pycache__' not in f.parts and f.suffix not in ('.pyc','.pyo'):dest.write(f,'TekHak/'+f.relative_to(ROOT).as_posix())
            with ZipFile(io.BytesIO(raw)) as z:
                for name in z.namelist():
                    if not name.endswith('/'):dest.writestr('TekHak/calistirici/'+name,z.read(name))
        with ZipFile(tmp) as z:
            if z.testzip():raise ValueError('Paket bozuk.')
        tmp.replace(output)
    finally:tmp.unlink(missing_ok=True)
    print(output.name,output.stat().st_size,hashlib.sha256(output.read_bytes()).hexdigest())
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--runtime',type=Path);p.add_argument('--output',type=Path,default=ROOT/'dist'/f'TekHak-{VERSION}-Windows-x64.zip')
    a=p.parse_args();build(a.runtime,a.output.resolve())
