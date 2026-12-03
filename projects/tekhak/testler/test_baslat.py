"""Boot the portable CMD on Windows, close all HTTP clients, then verify timer and restart."""
import http.client,json,os,sqlite3,subprocess,sys,tempfile,time,unittest
from contextlib import closing
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]
class Launcher(unittest.TestCase):
    def test_timer_without_panels_and_restart(self):
        with tempfile.TemporaryDirectory(prefix='TekHak test ') as tmp:
            data=Path(tmp)/'örnek veri'
            for iteration in range(2):
                address=data/'adres.txt';address.unlink(missing_ok=True)
                args=['--no-browser','--local-only','--port','0','--data',str(data)]
                if os.name=='nt':
                    command=subprocess.list2cmdline([os.environ.get('COMSPEC','cmd.exe')])+' /d /c '+subprocess.list2cmdline(['BASLAT.cmd',*args])
                else:command=[sys.executable,str(ROOT/'uygulama'/'server.py'),*args]
                proc=subprocess.Popen(command,cwd=ROOT,stdout=subprocess.DEVNULL,env=dict(os.environ,TEKHAK_TEST='1'))
                try:
                    for _ in range(180):
                        if address.exists() and address.stat().st_size:break
                        if proc.poll() is not None:self.fail('Başlatıcı kapandı.')
                        time.sleep(.06)
                    port=urlsplit(address.read_text(encoding='utf-8')).port;cookie=''
                    def call(path,d=None):
                        nonlocal cookie
                        with closing(http.client.HTTPConnection('127.0.0.1',port,timeout=8)) as conn:
                            conn.request('POST' if d is not None else 'GET',path,None if d is None else json.dumps(d),{'Cookie':cookie,'Content-Type':'application/json'})
                            r=conn.getresponse();body=r.read();self.assertEqual(r.status,200,body)
                            if r.getheader('Set-Cookie'):cookie=r.getheader('Set-Cookie').split(';')[0]
                            return json.loads(body) if 'json' in r.getheader('Content-Type') else body
                    call('/yonetim')
                    if iteration==0:
                        code=call('/api/admin/demo',{})['code'];base='/api/admin/event/'+code;call(base+'/close',{});call(base+'/draw',{})
                        with closing(sqlite3.connect(data/'tekhak.sqlite3')) as db:
                            db.execute('UPDATE offers SET due=? WHERE id=(SELECT MIN(id) FROM offers)',(int(time.time())-1,));db.commit()
                        for _ in range(90):
                            with closing(sqlite3.connect(data/'tekhak.sqlite3')) as db:
                                if db.execute("SELECT 1 FROM offers WHERE status='expired'").fetchone():break
                            time.sleep(.1)
                        else:self.fail('Arka plan zamanlayıcısı çalışmadı.')
                    result=call('/api/public/'+code+'/results');self.assertEqual(result['awards'][0]['kind'],'reserve');self.assertEqual(len(result['ranks']),12)
                finally:
                    if proc.poll() is None:
                        if os.name=='nt':subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],capture_output=True)
                        else:proc.terminate()
                        proc.wait(timeout=12)
