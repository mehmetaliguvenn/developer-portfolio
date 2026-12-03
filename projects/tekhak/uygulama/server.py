import argparse,csv,functools,hmac,io,ipaddress,json,os,re,secrets,socket,sqlite3,sys,tempfile,threading,time,traceback,webbrowser
from collections import OrderedDict,deque
from contextlib import closing,contextmanager
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit,parse_qs,urlencode
APP=Path(__file__).resolve().parent
sys.path[:0]=[str(APP),str(APP/'vendor'/'qrcode-8.2-py3-none-any.whl')]
import qrcode
from core import APP_ID,CODE,DB_VERSION,VERSION,Error,Store,event,log,now,one,read_csv,source,tags,txt

@functools.lru_cache(maxsize=128)
def qr(text):
    q=qrcode.QRCode(border=4,error_correction=qrcode.constants.ERROR_CORRECT_M);q.add_data(text)
    matrix=q.get_matrix();n=len(matrix)
    path=''.join(f'M{x} {y}h1v1h-1z' for y,row in enumerate(matrix) for x,state in enumerate(row) if state)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="450" height="450" viewBox="0 0 {n} {n}" shape-rendering="crispEdges"><rect width="{n}" height="{n}" fill="white"/><path d="{path}" fill="#152038"/></svg>'.encode()

def ips():
    found=[]
    try:
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
            s.connect(('192.0.2.1',9));found.append(s.getsockname()[0])
    except OSError:pass
    try:found.extend(r[4][0] for r in socket.getaddrinfo(socket.gethostname(),None,socket.AF_INET))
    except OSError:pass
    return list(dict.fromkeys(v for v in found if not ipaddress.ip_address(v).is_loopback))

class Server(ThreadingHTTPServer):
    daemon_threads=True
    request_queue_size=96
    allow_reuse_address=False
    def __init__(self,addr,store):
        super().__init__(addr,Handler);self.store=store;self.token=secrets.token_urlsafe(32)
        self.loop=f'http://127.0.0.1:{self.server_port}'
        self.bases=[f'http://{ip}:{self.server_port}' for ip in (ips() if addr[0]=='0.0.0.0' else [])]+[self.loop]
        self.bad=OrderedDict();self.lock=threading.Lock()
    def limit(self,key,failed=False):
        with self.lock:
            t=time.monotonic();q=self.bad.setdefault(key,deque());self.bad.move_to_end(key)
            while q and q[0]<t-60:q.popleft()
            if len(q)>=30:raise Error('Bir dakika sonra yeniden dene.',429)
            if failed:q.append(t)
            if len(self.bad)>5000:self.bad.popitem(last=False)
    def get_request(self):
        s,a=super().get_request();s.settimeout(25);return s,a

TYPES={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.woff2':'font/woff2','.svg':'image/svg+xml'}

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def local(self):
        return self.client_address[0]=='127.0.0.1' and self.headers.get('Host','').lower() in (f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}')
    def reply(self,data,ctype='application/json; charset=utf-8',status=200,headers=None):
        if not isinstance(data,bytes):data=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status)
        for k,v in {'Content-Type':ctype,'Content-Length':str(len(data)),'Cache-Control':'no-store',
          'Referrer-Policy':'no-referrer','X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY',
          'Content-Security-Policy':"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' blob:; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'",
          **(headers or {})}.items():self.send_header(k,v)
        self.end_headers();self.wfile.write(data)
    def check_admin(self):
        cookie=SimpleCookie()
        try:cookie.load(self.headers.get('Cookie',''));value=cookie['tk'].value
        except (KeyError,ValueError):value=''
        if not self.local() or not hmac.compare_digest(value.encode(),self.server.token.encode()):raise Error('Yönetimi sunucu bilgisayarında BASLAT.cmd ile aç.',403)
    def body(self):
        if self.headers.get_content_type()!='application/json':raise Error('application/json gerekli.',415)
        origin=self.headers.get('Origin')
        if origin and origin!='http://'+self.headers.get('Host',''):raise Error('İstek kaynağına izin verilmiyor.',403)
        try:n=int(self.headers.get('Content-Length','0'))
        except ValueError:raise Error('Geçersiz istek boyutu.')
        if not 0<n<=2_900_000:raise Error('İstek çok büyük veya boş.',413)
        try:d=json.loads(self.rfile.read(n).decode())
        except (ValueError,RecursionError):raise Error('JSON okunamadı.')
        if not isinstance(d,dict):raise Error('JSON nesnesi gerekli.')
        return d
    def do_GET(self):self.dispatch(False)
    def do_POST(self):self.dispatch(True)
    def dispatch(self,post):
        try:
            u=urlsplit(self.path);parts=u.path.strip('/').split('/') if u.path.strip('/') else []
            st=self.server.store
            if parts[:1]!=['api']:
                if post:raise Error('Yol bulunamadı.',404)
                return self.page(parts)
            d=self.body() if post else {}
            base=parse_qs(u.query).get('base',[self.server.bases[0]])[0]
            if base not in self.server.bases:raise Error('Paneldeki ağ adreslerinden birini seç.')
            if parts[1:2]==['admin']:
                self.check_admin()
                if parts[2:]==['backup'] and not post:
                    with tempfile.TemporaryDirectory() as tmp:
                        dest=Path(tmp)/'yedek.sqlite3'
                        with closing(sqlite3.connect(st.path)) as a,closing(sqlite3.connect(dest)) as b:a.backup(b)
                        return self.reply(dest.read_bytes(),'application/octet-stream',headers={'Content-Disposition':'attachment; filename="TekHak-'+time.strftime('%Y%m%d-%H%M%S')+'.sqlite3"'})
                with st.tx(post) as db:out=self.admin(db,parts[2:],d,post,base)
            elif len(parts)==4 and parts[1]=='public' and CODE.fullmatch(parts[2]):
                c,op=parts[2:]
                if not post and op=='qr':
                    with st.tx() as db:event(db,c)
                    return self.reply(qr(base+'/katil/'+c),'image/svg+xml')
                with st.tx(post and op!='me') as db:
                    if not post and op=='info':out=st.info(db,c)
                    elif not post and op=='results':out=st.results(db,c)
                    elif post and op=='demo-join':
                        self.server.limit((self.client_address[0],c,'demo-join'),True)
                        out=st.demo_join(db,c,d)
                    elif post and op in ('me','vote','claim'):
                        key=(self.client_address[0],c);self.server.limit(key)
                        try:p=st.identify(db,c,d.get('ticket'))
                        except Error:self.server.limit(key,True);raise
                        if op=='vote':st.vote(db,c,p,d.get('active'))
                        if op=='claim':st.claim(db,c,p,d)
                        out=st.me(db,c,p)
                    else:raise Error('Yol bulunamadı.',404)
            elif post and len(parts)==5 and parts[1:3]==['v1','checkins']:
                c,sid=parts[3:];auth=self.headers.get('Authorization','')
                if not re.fullmatch(r'Bearer [A-Za-z0-9_-]{40,64}',auth):raise Error('Geçerli Bearer anahtarı gerekli.',401)
                with st.tx(True) as db:
                    s=source(db,c,sid)
                    if not s['keyhash'] or not hmac.compare_digest(s['keyhash'],st.digest('api',auth[7:])):raise Error('Anahtar geçersiz.',401)
                    out=st.checkin(db,c,sid,d)
            else:raise Error('Yol bulunamadı.',404)
            if isinstance(out,tuple):self.reply(out[0],out[1],headers=out[2] if len(out)>2 else None)
            else:self.reply(out)
        except Error as e:self.reply({'error':str(e)},status=e.status)
        except (BrokenPipeError,ConnectionResetError,TimeoutError):pass
        except Exception:
            traceback.print_exc();self.reply({'error':'İşlem tamamlanamadı. Sunucu penceresini kontrol et.'},status=500)
    def page(self,p):
        headers={}
        if p==['yonetim'] or (not p and self.local()):
            if not self.local():raise Error('Yönetim yalnızca sunucu bilgisayarında açılır.',403)
            f='admin.html';headers['Set-Cookie']=f'tk={self.server.token}; Path=/api/admin; HttpOnly; SameSite=Strict'
        elif not p or p==['katil'] or (len(p)==2 and p[0] in ('salon','katil') and CODE.fullmatch(p[1])):f='public.html'
        elif len(p)==2 and p[0]=='static' and re.fullmatch(r'[\w.-]+',p[1]):f=p[1]
        elif p==['favicon.ico']:f='mark.svg'
        else:raise Error('Sayfa bulunamadı.',404)
        file=APP/'static'/f
        if file.suffix not in TYPES or not file.is_file():raise Error('Dosya bulunamadı.',404)
        self.reply(file.read_bytes(),TYPES[file.suffix],headers=headers)
    def admin(self,db,p,d,post,base):
        st=self.server.store
        if p==['events']:
            if post:return {'code':st.new_event(db,d)}
            return {'events':[dict(r) for r in db.execute('SELECT code,title FROM events ORDER BY created DESC,rowid DESC')],
                    'bases':self.server.bases,'version':VERSION}
        if post and p==['demo']:return {'code':st.demo(db)}
        if len(p)<2 or p[0]!='event':raise Error('Yol bulunamadı.',404)
        c=p[1];ev=event(db,c);op='/'.join(p[2:])
        if not post:
            if not op:
                people=[dict(r) for r in db.execute('SELECT id,uid,name,source,tags,status,revoked FROM people WHERE event=? ORDER BY id DESC',(c,))]
                sources=[dict(r) for r in db.execute('SELECT id,label,mode,arg,tags,enabled FROM sources WHERE event=? ORDER BY rowid',(c,))]
                for r in people+sources:r['tags']=json.loads(r['tags'])
                return dict(event=st.info(db,c),people=people,sources=sources,results=st.results(db,c,False),
                    history=[dict(r) for r in db.execute('SELECT at,action,detail FROM history WHERE event=? ORDER BY id DESC LIMIT 60',(c,))])
            if len(p)==4 and p[2] in ('ticket','ticket-qr'):
                person=one(db,'SELECT * FROM people WHERE event=? AND id=?',(c,p[3]))
                token=st.native(person);url=base+'/katil/'+c+'#'+urlencode({'b':token})
                return (qr(url),'image/svg+xml') if p[2]=='ticket-qr' else dict(name=person['name'],ticket=token,url=url)
            if op in ('people.csv','results.csv','log.csv'):
                if op=='people.csv':
                    rows=[['external_id','name','status','tags','kaynak','iptal']]
                    rows.extend([r['uid'],r['name'],r['status'],'|'.join(json.loads(r['tags'])),r['label'],r['revoked']]
                      for r in db.execute('SELECT p.*,s.label FROM people p JOIN sources s ON p.event=s.event AND p.source=s.id WHERE p.event=? ORDER BY p.id',(c,)))
                elif op=='results.csv':
                    rows=[['grup','sira','ad','odul','durum']]+[[r['kind'],r['n'],r['name'],r.get('prize_label',r['label']),r['status'] or 'reserve'] for r in st.results(db,c,False)['ranks']]
                else:rows=[['unix_zaman','islem','detay'],*db.execute('SELECT at,action,detail FROM history WHERE event=? ORDER BY id',(c,))]
                buf=io.StringIO(newline='');writer=csv.writer(buf,delimiter=';')
                for row in rows:writer.writerow([("'"+v if isinstance(v,str) and v.lstrip().startswith(('=','@','-','+')) else v) for v in row])
                return buf.getvalue().encode('utf-8-sig'),'text/csv; charset=utf-8',{'Content-Disposition':f'attachment; filename="{c}-{op}"'}
        else:
            if op=='checkin':return st.checkin(db,c,txt(d.get('source','local'),'Kaynak'),d)
            if op=='sources':return st.add_source(db,c,d)
            if len(p)==4 and p[2]=='source':return st.change_source(db,c,p[3],d.get('action'))
            if op in ('close','reopen'):return st.gate(db,c,op)
            if op=='draw':return st.draw(db,c,close=d.get('close') is True)
            if op=='settings':return st.configure(db,c,d)
            if op=='demo-decline':return st.demo_decline(db,c,d.get('offer'))
            if op=='demo-fill':return st.fill_demo(db,c)
            if op=='delete':
                if d.get('confirm')!=c:raise Error('Etkinlik kodunu yazarak onayla.')
                db.execute('DELETE FROM events WHERE code=?',(c,));return {'ok':True}
            if len(p)==4 and p[2]=='person':
                person=one(db,'SELECT * FROM people WHERE event=? AND id=?',(c,p[3]))
                if 'tags' in d:db.execute('UPDATE people SET tags=? WHERE id=?',(json.dumps(tags(d['tags'])),person['id']));log(db,c,'Etiket düzenlendi',person['name'])
                if 'revoke' in d:
                    if type(d['revoke']) is not bool or ev['state']=='drawn':raise Error('Bilet durumu değiştirilemez.',409)
                    db.execute("UPDATE people SET revoked=?,status='inactive' WHERE id=?",(d['revoke'],person['id']));log(db,c,'Bilet durumu değişti',person['name'])
                return {'ok':True}
            if op in ('csv-preview','csv-import'):
                hdr,rows,auto=read_csv(d.get('text'))
                if op=='csv-preview':return dict(headers=hdr,rows=rows[:3],auto=auto,total=len(rows))
                mapping=d.get('mapping',auto)
                if not isinstance(mapping,dict) or any(mapping.get(k) not in hdr for k in ('external_id','name')):raise Error('Kimlik ve ad sütunlarını eşleştir.')
                keys={k:hdr.index(v) for k,v in mapping.items() if k in auto and v in hdr}
                if len(set(keys.values()))!=len(keys):raise Error('Her alan için ayrı bir sütun seç.')
                new=0
                for i,r in enumerate(rows,2):
                    try:new+=int(st.checkin(db,c,txt(d.get('source','local'),'Kaynak'),{k:r[idx] for k,idx in keys.items()})['created'])
                    except Error as e:raise Error(f'Satır {i}: {e} Aktarım geri alındı.',e.status)
                return {'new':new,'matched':len(rows)-new}
        raise Error('Yol bulunamadı.',404)

@contextmanager
def instance(folder):
    folder.mkdir(parents=True,exist_ok=True)
    with (folder/'oturum.lock').open('a+b') as f:
        if f.tell()==0:f.write(b'0');f.flush()
        f.seek(0)
        try:
            if os.name=='nt':
                import msvcrt
                msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
            else:
                import fcntl
                fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        except OSError:raise Error('TekHak bu klasörde zaten açık.')
        yield

def restore(src,dst):
    if not src.is_file() or src.resolve()==dst.resolve():raise Error('Ayrı bir TekHak yedeği seç.')
    with tempfile.TemporaryDirectory(dir=dst.parent) as tmp:
        new=Path(tmp)/'yeni.sqlite3'
        with closing(sqlite3.connect(src.resolve().as_uri()+'?mode=ro',uri=True)) as a,closing(sqlite3.connect(new)) as b:
            if (a.execute('PRAGMA application_id').fetchone()[0]!=APP_ID
                or a.execute('PRAGMA user_version').fetchone()[0] not in (1,DB_VERSION)
                or a.execute('PRAGMA integrity_check').fetchall()!=[('ok',)]
                or a.execute('PRAGMA foreign_key_check').fetchone()):
                raise Error('TekHak yedeği doğrulanamadı.')
            a.backup(b)
        if dst.exists():
            old=dst.with_name('onceki-'+time.strftime('%Y%m%d-%H%M%S')+'-'+secrets.token_hex(2)+'.sqlite3')
            with closing(sqlite3.connect(dst)) as a,closing(sqlite3.connect(old)) as b:a.backup(b);a.execute('PRAGMA wal_checkpoint(TRUNCATE)')
        os.replace(new,dst)

def main():
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=APP.parent/'veri');p.add_argument('--port',type=int,default=8765)
    p.add_argument('--local-only',action='store_true');p.add_argument('--no-browser',action='store_true');p.add_argument('--restore',type=Path);a=p.parse_args()
    try:
        with instance(a.data):
            path=a.data/'tekhak.sqlite3'
            if a.restore:restore(a.restore,path);print('Yedek geri yüklendi.');return 0
            st=Store(path)
            for port in ([0] if a.port==0 else range(a.port,min(65536,a.port+20))):
                try:s=Server(('127.0.0.1' if a.local_only else '0.0.0.0',port),st);break
                except OSError:continue
            else:raise Error('Bağlantı noktası açılamadı.')
            address=s.loop+'/yonetim';(a.data/'adres.txt').write_text(address,encoding='utf-8')
            print(f'TekHak {VERSION} · Mehmet Ali Güven\nYönetim: {address}\nKatılım ağı: '+', '.join(s.bases)+'\nEtkinlik boyunca bu pencereyi açık tut. Kapatmak için Ctrl+C.',flush=True)
            stop=threading.Event()
            def monitor():
                while not stop.wait(1):
                    try:st.tick()
                    except sqlite3.Error:traceback.print_exc()
            threading.Thread(target=monitor,daemon=True).start()
            if not a.no_browser:webbrowser.open(address)
            try:
                with s:s.serve_forever(poll_interval=.3)
            except KeyboardInterrupt:pass
            finally:stop.set()
        return 0
    except (Error,OSError,sqlite3.Error) as e:
        print(str(e),file=sys.stderr);return 1

if __name__=='__main__':raise SystemExit(main())
