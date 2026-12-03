"""Persistent event, ticket and prize lifecycle for TekHak."""
import base64
import csv
import hashlib
import hmac
import io
import json
import re
import secrets
import sqlite3
import time
import unicodedata
from contextlib import closing, contextmanager
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

APP_ID = 1414024011
VERSION = '0.2.0'
DB_VERSION = 2
CODE = re.compile(r'[A-Z0-9][A-Z0-9-]{2,23}\Z')
SCHEMA = """
CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY,val TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS events(code TEXT PRIMARY KEY,title TEXT NOT NULL,org TEXT NOT NULL,
 state TEXT NOT NULL DEFAULT 'open',mains INTEGER NOT NULL,reserves INTEGER NOT NULL,minutes INTEGER NOT NULL,
 prizes TEXT NOT NULL,created INTEGER NOT NULL,drawn INTEGER,demo INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS prize_groups(
 event TEXT NOT NULL REFERENCES events ON DELETE CASCADE,
 position INTEGER NOT NULL,label TEXT NOT NULL,quantity INTEGER NOT NULL CHECK(quantity>0),
 PRIMARY KEY(event,position));
CREATE TABLE IF NOT EXISTS sources(event TEXT REFERENCES events ON DELETE CASCADE,id TEXT,label TEXT,
 mode TEXT,arg TEXT,tags TEXT,keyhash TEXT,enabled INTEGER DEFAULT 1,PRIMARY KEY(event,id));
CREATE TABLE IF NOT EXISTS people(id INTEGER PRIMARY KEY,event TEXT NOT NULL REFERENCES events ON DELETE CASCADE,
 uid TEXT NOT NULL,name TEXT NOT NULL,seed TEXT NOT NULL,source TEXT NOT NULL,tags TEXT NOT NULL,
 status TEXT NOT NULL DEFAULT 'pending',revoked INTEGER NOT NULL DEFAULT 0,UNIQUE(event,uid));
CREATE TABLE IF NOT EXISTS tickets(event TEXT REFERENCES events ON DELETE CASCADE,hash TEXT,source TEXT,
 pid INTEGER REFERENCES people ON DELETE CASCADE,PRIMARY KEY(event,hash));
CREATE TABLE IF NOT EXISTS eligible(pid INTEGER PRIMARY KEY REFERENCES people ON DELETE CASCADE);
CREATE TABLE IF NOT EXISTS ranks(event TEXT REFERENCES events ON DELETE CASCADE,pid INTEGER PRIMARY KEY REFERENCES people ON DELETE CASCADE,
 kind TEXT,n INTEGER,UNIQUE(event,kind,n));
CREATE TABLE IF NOT EXISTS awards(id INTEGER PRIMARY KEY,event TEXT REFERENCES events ON DELETE CASCADE,
 slot INTEGER,label TEXT,UNIQUE(event,slot));
CREATE TABLE IF NOT EXISTS offers(id INTEGER PRIMARY KEY,award INTEGER REFERENCES awards ON DELETE CASCADE,
 pid INTEGER UNIQUE REFERENCES people ON DELETE CASCADE,status TEXT,due INTEGER);
CREATE INDEX IF NOT EXISTS due ON offers(status,due);
CREATE TABLE IF NOT EXISTS history(id INTEGER PRIMARY KEY,event TEXT REFERENCES events ON DELETE CASCADE,at INTEGER,action TEXT,detail TEXT);
PRAGMA application_id=1414024011;
PRAGMA user_version=2;
"""
def now(): return int(time.time())

class Error(Exception):
    def __init__(self,message,status=400):
        super().__init__(message)
        self.status=status

def txt(v,label,maxlen=120,optional=False):
    if v is None and optional: return ''
    if not isinstance(v,str): raise Error(label+' metin olmalı.')
    v=v.strip()
    if (not v and not optional) or len(v)>maxlen or any(ord(c)<32 for c in v):
        raise Error(label+' alanını kontrol et.')
    return v

def num(v,label,low,high):
    if type(v) is not int or not low<=v<=high: raise Error(f'{label} için {low}–{high} arası bir sayı gir.')
    return v

def tags(v):
    if isinstance(v,str): v=re.split('[,;|]',v)
    if v is None: v=[]
    if not isinstance(v,list) or not all(isinstance(x,str) for x in v): raise Error('Etiket biçimi geçersiz.')
    values=list(dict.fromkeys(txt(x,'Etiket',48) for x in v if x.strip()))
    if len(values)>30: raise Error('En fazla 30 etiket kullanılabilir.')
    return values

def rules(d):
    m=num(d.get('mains',1),'Asil sayısı',1,200)
    r=num(d.get('reserves',1),'Yedek sayısı',0,200)
    t=num(d.get('minutes',15),'Onay süresi (dk.)',1,10080)
    p=d.get('prizes',['Etkinlik hediyesi'])
    if not isinstance(p,list) or len(p) not in (1,m): raise Error('Tek ödül adı veya her asil için bir ödül adı gir.')
    return m,r,t,json.dumps([txt(s,'Ödül adı') for s in p],ensure_ascii=False)

def prize_rules(data):
    if 'prize_groups' not in data:
        return rules(data), []
    rows = data['prize_groups']
    if not isinstance(rows, list) or not 1 <= len(rows) <= 200:
        raise Error('En az bir ödül ekle.')
    groups = []
    labels = []
    for position, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            raise Error('Ödül alanı geçersiz.')
        name = txt(row.get('label'), 'Ödül adı')
        quantity = num(row.get('quantity'), 'Ödül kontenjanı', 1, 200)
        groups.append((position, name, quantity))
        labels.extend([name] * quantity)
        if len(labels) > 200:
            raise Error('Bir etkinlikte toplam ödül kontenjanı 200 kişiyi aşamaz.')
    count = len(labels)
    return rules({**data, 'mains': count, 'reserves': count, 'prizes': labels}), groups

def demo_uid(name):
    normalized = unicodedata.normalize('NFKC', ' '.join(name.split())).casefold()
    normalized = normalized.replace('i\u0307', 'i').replace('ı', 'i')
    return 'demo-' + hashlib.sha256(normalized.encode()).hexdigest()

def short_name(name):
    parts = name.split()
    if len(parts) < 2:
        return name
    return f'{parts[0]} {parts[-1][0]}.'

def one(db,sql,params=(),msg='Kayıt bulunamadı.'):
    row=db.execute(sql,params).fetchone()
    if row is None: raise Error(msg,404)
    return row

def event(db,c): return one(db,'SELECT * FROM events WHERE code=?',(c,),'Etkinlik bulunamadı.')
def source(db,c,s): return one(db,'SELECT * FROM sources WHERE event=? AND id=?',(c,s),'Kaynak bulunamadı.')
def log(db,c,action,detail=''):
    db.execute('INSERT INTO history(event,at,action,detail) VALUES(?,?,?,?)',(c,now(),action,detail))

class Store:
    def __init__(self,path):
        self.path=Path(path)
        self.path.parent.mkdir(exist_ok=True,parents=True)
        with closing(sqlite3.connect(self.path,timeout=15,isolation_level=None)) as db:
            identity=(db.execute('PRAGMA application_id').fetchone()[0],db.execute('PRAGMA user_version').fetchone()[0])
            if identity not in [(0,0),(APP_ID,1),(APP_ID,DB_VERSION)]: raise Error('Veritabanı bu TekHak sürümüyle uyumlu değil.')
            db.execute('PRAGMA journal_mode=WAL');db.executescript(SCHEMA)
            db.execute("INSERT OR IGNORE INTO meta VALUES('secret',?)",(secrets.token_hex(32),))
            self.key=bytes.fromhex(db.execute("SELECT val FROM meta WHERE key='secret'").fetchone()[0])
        self.tick()

    @contextmanager
    def tx(self,write=False):
        with closing(sqlite3.connect(self.path,timeout=15,isolation_level=None)) as db:
            db.row_factory=sqlite3.Row
            db.execute('PRAGMA foreign_keys=ON')
            db.execute('BEGIN IMMEDIATE' if write else 'BEGIN')
            try:
                yield db
                db.commit()
            except BaseException:
                db.rollback()
                raise

    def digest(self,scope,s):
        return hmac.new(self.key,(scope+'\0'+s).encode(),hashlib.sha256).hexdigest()

    def native(self,p):
        raw=bytes.fromhex(self.digest('personal',p['seed']))
        key=base64.b32encode(raw).decode()[:20]
        return 'TH-'+'-'.join(key[i:i+5] for i in range(0,20,5))

    def new_event(self,db,d,demo=False):
        c=txt(d.get('code',''),'Etkinlik kodu',24,True).upper() or secrets.token_hex(4).upper()
        if not CODE.fullmatch(c): raise Error('Etkinlik kodu 3–24 karakter olmalı. A–Z, rakam ve tire kullan.')
        if db.execute('SELECT 1 FROM events WHERE code=?',(c,)).fetchone(): raise Error('Etkinlik kodu kullanılıyor.',409)
        title=txt(d.get('title'),'Etkinlik adı')
        settings, groups = prize_rules(d)
        db.execute('INSERT INTO events(code,title,org,mains,reserves,minutes,prizes,created,demo) VALUES(?,?,?,?,?,?,?,?,?)',
                   (c,title,txt(d.get('org',''),'Topluluk',100,True),*settings,now(),int(demo)))
        self.save_groups(db, c, groups)
        db.execute("INSERT INTO sources(event,id,label,mode,arg,tags) VALUES(?,'local','TekHak','exact','','[]')",(c,))
        log(db,c,'Etkinlik oluşturuldu',title)
        return c

    @staticmethod
    def save_groups(db, code, groups):
        db.execute('DELETE FROM prize_groups WHERE event=?', (code,))
        db.executemany(
            'INSERT INTO prize_groups(event,position,label,quantity) VALUES(?,?,?,?)',
            ((code, *group) for group in groups),
        )

    @staticmethod
    def groups(db, code):
        groups = []
        start = 1
        for row in db.execute(
            'SELECT position,label,quantity FROM prize_groups WHERE event=? ORDER BY position',
            (code,),
        ):
            end = start + row['quantity'] - 1
            groups.append(dict(row, first=start, last=end))
            start = end + 1
        return groups

    def configure(self, db, code, data):
        if event(db, code)['state'] == 'drawn':
            raise Error('Çekiliş kesinleşti.', 409)
        settings, groups = prize_rules(data)
        db.execute('UPDATE events SET mains=?,reserves=?,minutes=?,prizes=? WHERE code=?', (*settings, code))
        self.save_groups(db, code, groups)
        log(db, code, 'Ayarlar güncellendi')
        return {'ok': True}

    def demo(self,db):
        c=self.new_event(db,dict(code='DEMO-'+secrets.token_hex(2).upper(),org='TekHak · Örnek etkinlik',
            title='Topluluk Buluşması', prize_groups=[
                {'label': 'Topluluk hediyesi', 'quantity': 1},
                {'label': 'Atölye davetiyesi', 'quantity': 5},
            ]),True)
        for i,n in enumerate(['Deniz Yılmaz','Ece Kaya','Selin Arı','Mert Demir','Zeynep Şahin','Arda Işık',
            'Elif Yıldız','Duru Acar','Eren Çetin','İrem Koç','Ali Erden','Bora Yalın',
            'Aslı Kılıç','Tolga Bulut','Defne Sarı','Ozan Akın','Yağmur Tekin','Alp Güneş'],1):
            p = self.checkin(db, c, 'local', dict(external_id=demo_uid(n), name=n, tags=['Örnek kayıt']))
            if i <= 14 or i >= 17:
                db.execute('UPDATE people SET status=? WHERE id=?', ('active' if i <= 14 else 'inactive', p['id']))
        return c

    def demo_join(self, db, code, data):
        e = event(db, code)
        if not e['demo']:
            raise Error('Bu etkinliğe kişisel biletinle giriş yap.', 403)
        if e['state'] != 'open':
            raise Error('Katılım kapandı.', 409)
        first_name = ' '.join(txt(data.get('first_name'), 'Ad', 55).split())
        last_name = ' '.join(txt(data.get('last_name'), 'Soyad', 55).split())
        name = txt(f'{first_name} {last_name}', 'Ad soyad')
        uid = demo_uid(name)
        if db.execute('SELECT 1 FROM people WHERE event=? AND uid=?', (code, uid)).fetchone():
            raise Error('Bu ad soyadın demo kaydı var. Mevcut biletinle giriş yapabilirsin.', 409)
        record = self.checkin(db, code, 'local', dict(external_id=uid, name=name, tags=['Demo girişi']))
        person = one(db, 'SELECT * FROM people WHERE id=?', (record['id'],))
        self.vote(db, code, person, True)
        return dict(self.me(db, code, person), ticket=self.native(person))

    def fill_demo(self, db, code):
        e = event(db, code)
        if not e['demo'] or e['state'] != 'open':
            raise Error('Hazır katılımcılar açık deneme etkinliğine eklenebilir.', 409)
        active = db.execute(
            "SELECT COUNT(*) FROM people WHERE event=? AND status='active' AND revoked=0",
            (code,),
        ).fetchone()[0]
        missing = max(0, e['mains'] + e['reserves'] - active)
        existing = {row[0] for row in db.execute('SELECT uid FROM people WHERE event=?', (code,))}
        number = 1
        added = 0
        while added < missing:
            name = f'Örnek-{number:03}'
            number += 1
            uid = demo_uid(name)
            if uid in existing:
                continue
            record = self.checkin(db, code, 'local', dict(external_id=uid, name=name, tags=['Örnek kayıt']))
            db.execute("UPDATE people SET status='active' WHERE id=?", (record['id'],))
            added += 1
        return {'added': added}

    def add_source(self,db,c,d):
        event(db,c);label=txt(d.get('label'),'Kaynak adı',60);mode=d.get('mode','exact')
        if mode not in ('exact','prefix','query'): raise Error('QR kuralı geçersiz.')
        arg='' if mode=='exact' else txt(d.get('arg'),'Kural değeri',100)
        sid=secrets.token_hex(5);token=secrets.token_urlsafe(32)
        db.execute('INSERT INTO sources(event,id,label,mode,arg,tags,keyhash) VALUES(?,?,?,?,?,?,?)',
            (c,sid,label,mode,arg,json.dumps(tags(d.get('tags'))),self.digest('api',token)))
        log(db,c,'Kaynak eklendi',label)
        return dict(id=sid,key=token)

    def change_source(self,db,c,sid,action):
        s=source(db,c,sid)
        if sid=='local' or action not in ('rotate','enable','disable'):raise Error('Geçersiz kaynak işlemi.')
        if action=='rotate':
            token=secrets.token_urlsafe(32)
            db.execute('UPDATE sources SET keyhash=? WHERE event=? AND id=?',(self.digest('api',token),c,sid))
            out={'key':token,'id':sid}
        else:
            db.execute('UPDATE sources SET enabled=? WHERE event=? AND id=?',(int(action=='enable'),c,sid))
            out={'ok':True}
        log(db,c,{'rotate':'API anahtarı yenilendi','enable':'Kaynak açıldı','disable':'Kaynak kapatıldı'}[action],s['label'])
        return out

    @staticmethod
    def canon(raw,s):
        if s['mode']=='exact':return raw
        if s['mode']=='prefix' and raw.startswith(s['arg']):return raw[len(s['arg']):]
        if s['mode']=='query':
            try:
                parsed=urlsplit(raw);values=parse_qs(parsed.query,max_num_fields=100).get(s['arg'],[])
                if parsed.scheme in ('http','https') and len(values)==1:return values[0]
            except ValueError:pass
        return raw if not any(ch in raw for ch in '/?#') else None

    def link(self,db,c,sid,pid,value):
        hashed=self.digest(c,value)
        previous=db.execute('SELECT pid,source FROM tickets WHERE event=? AND hash=?',(c,hashed)).fetchone()
        if previous:
            if tuple(previous)!=(pid,sid):raise Error('Bilet başka bir kayıt veya kaynağa bağlı.',409)
        else:db.execute('INSERT INTO tickets VALUES(?,?,?,?)',(c,hashed,sid,pid))

    def checkin(self,db,c,sid,d):
        if event(db,c)['state']!='open':raise Error('Katılım kapalı.',409)
        s=source(db,c,sid)
        if not s['enabled']:raise Error('Kaynak kapalı.',403)
        uid=txt(d.get('external_id'),'Sabit kişi kimliği',150)
        name=txt(d.get('name'),'Ad soyad');tt=tags(json.loads(s['tags'])+tags(d.get('tags')))
        p=db.execute('SELECT * FROM people WHERE event=? AND uid=?',(c,uid)).fetchone()
        new=p is None
        if new:
            pid=db.execute('INSERT INTO people(event,uid,name,seed,source,tags) VALUES(?,?,?,?,?,?)',
                (c,uid,name,secrets.token_hex(24),sid,json.dumps(tt))).lastrowid
            p=one(db,'SELECT * FROM people WHERE id=?',(pid,))
            self.link(db,c,'local',pid,self.native(p));log(db,c,'Katılımcı kaydı',name+' · '+s['label'])
        else:
            pid=p['id'];merged=tags(json.loads(p['tags'])+tt)
            db.execute('UPDATE people SET tags=? WHERE id=?',(json.dumps(merged),pid))
        raw=txt(d.get('ticket'),'Bilet',1500,True)
        if raw:
            v=self.canon(raw,s)
            if not v or v.upper()==c or re.search(r'/(katil|salon)/'+re.escape(c)+r'/?(?:$|[#?])',raw,re.I):
                raise Error('Ortak katılım bağlantısı veya geçersiz içerik kişisel bilet olarak kullanılamaz.')
            self.link(db,c,sid,pid,v)
        return dict(id=pid,created=new,external_id=uid,status=p['status'])

    def identify(self,db,c,raw):
        raw=txt(raw,'Kişisel bilet',1500)
        denied=Error('Bu etkinlikte geçerli bir kişisel bilet bulunamadı.',403)
        try:
            u=urlsplit(raw)
            if u.scheme in ('http','https') and u.path.rstrip('/')=='/katil/'+c:
                keys=parse_qs(u.fragment).get('b',[])
                if len(keys)!=1:raise denied
                raw=keys[0]
        except ValueError:pass
        if raw.upper()==c:raise denied
        matches=set()
        for s in db.execute('SELECT * FROM sources WHERE event=? AND enabled=1',(c,)):
            v=self.canon(raw,s)
            for candidate in {v,raw.upper() if s['id']=='local' and raw.upper().startswith('TH-') else None}:
                if candidate:
                    r=db.execute('SELECT pid FROM tickets WHERE event=? AND source=? AND hash=?',(c,s['id'],self.digest(c,candidate))).fetchone()
                    if r:matches.add(r[0])
        if len(matches)!=1:raise denied
        p=one(db,'SELECT * FROM people WHERE id=?',(matches.pop(),))
        if p['revoked']:raise denied
        return p

    def vote(self,db,c,p,active):
        if event(db,c)['state']!='open':raise Error('Katılım kapandı.',409)
        if type(active) is not bool:raise Error('Katılım seçimi geçersiz.')
        state='active' if active else 'inactive'
        if p['status']!=state:
            db.execute('UPDATE people SET status=? WHERE id=?',(state,p['id']))
            log(db,c,'Katılım onayı',p['name']+' · '+('Evet' if active else 'Hayır'))

    def gate(self,db,c,action):
        ev=event(db,c)
        if ev['state']=='drawn':raise Error('Çekiliş kesinleşti.',409)
        state='closed' if action=='close' else 'open'
        if state=='closed':db.execute("UPDATE people SET status='inactive' WHERE event=? AND status='pending'",(c,))
        if state!=ev['state']:
            db.execute('UPDATE events SET state=? WHERE code=?',(state,c))
            log(db,c,'Katılım kapatıldı' if action=='close' else 'Katılım yeniden açıldı')
        return {'state':state}

    def draw(self,db,c,close=False):
        e=event(db,c)
        if e['state']=='drawn':return {'drawn':e['drawn']}
        if close and e['state']=='open':
            self.gate(db,c,'close')
            e=event(db,c)
        if e['state']!='closed':raise Error('Önce katılımı kapat.',409)
        allids=[r[0] for r in db.execute("SELECT id FROM people WHERE event=? AND status='active' AND revoked=0",(c,))]
        total=e['mains']+e['reserves']
        if len(allids)<total:raise Error(f'{total} onaylı kişi gerekli, {len(allids)} kişi var. Kontenjanı düzenle veya katılımı aç.',409)
        db.executemany('INSERT INTO eligible VALUES(?)',((p,) for p in allids))
        labels=json.loads(e['prizes']);ts=now()
        for i,pid in enumerate(secrets.SystemRandom().sample(allids,total)):
            main=i<e['mains'];n=i+1 if main else i-e['mains']+1
            db.execute('INSERT INTO ranks VALUES(?,?,?,?)',(c,pid,'main' if main else 'reserve',n))
            if main:
                aid=db.execute('INSERT INTO awards(event,slot,label) VALUES(?,?,?)',(c,n,labels[0 if len(labels)==1 else i])).lastrowid
                db.execute("INSERT INTO offers(award,pid,status,due) VALUES(?,?,'waiting',?)",(aid,pid,ts+e['minutes']*60))
        db.execute("UPDATE events SET state='drawn',drawn=? WHERE code=?",(ts,c))
        log(db,c,'Çekiliş tamamlandı',f'{len(allids)} onaylı · {e["mains"]} asil · {e["reserves"]} yedek')
        return {'drawn':ts}

    def finish(self,db,c,o,status,ts):
        changed=db.execute("UPDATE offers SET status=? WHERE id=? AND status='waiting'",(status,o['id'])).rowcount
        if not changed:return
        p=one(db,'SELECT name FROM people WHERE id=?',(o['pid'],));log(db,c,{'expired':'Ödül süresi doldu','accepted':'Ödül kabul edildi','declined':'Ödülden vazgeçildi'}[status],p[0])
        if status=='accepted':return
        prize = one(db, 'SELECT slot FROM awards WHERE id=?', (o['award'],))
        groups = self.groups(db, c)
        group = next((g for g in groups if g['first'] <= prize['slot'] <= g['last']), None)
        first, last = (group['first'], group['last']) if group else (1, event(db, c)['reserves'])
        nextp=db.execute("""SELECT r.pid,p.name FROM ranks r JOIN people p ON p.id=r.pid
           WHERE r.event=? AND r.kind='reserve' AND r.n BETWEEN ? AND ?
           AND NOT EXISTS (SELECT 1 FROM offers o WHERE o.pid=r.pid) ORDER BY r.n LIMIT 1""",
           (c,first,last)).fetchone()
        if nextp:
            db.execute("INSERT INTO offers(award,pid,status,due) VALUES(?,?,'waiting',?)",
                (o['award'],nextp['pid'],ts+event(db,c)['minutes']*60));log(db,c,'Yedek çağrıldı',nextp['name'])

    def tick(self):
        with self.tx() as db:
            if not db.execute("SELECT 1 FROM offers WHERE status='waiting' AND due<=? LIMIT 1",(now(),)).fetchone():return
        with self.tx(True) as db:
            ts=now()
            for o in db.execute("""SELECT o.*,a.event FROM offers o JOIN awards a ON a.id=o.award
                 WHERE o.status='waiting' AND o.due<=? ORDER BY o.due,a.slot,o.id""",(ts,)).fetchall():
                self.finish(db,o['event'],o,'expired',ts)

    def claim(self,db,c,p,d):
        decision=d.get('decision')
        if decision not in ('accepted','declined'):raise Error('Ödül kararı geçersiz.')
        oid=num(d.get('offer'),'Ödül',1,2**53-1)
        o=db.execute('SELECT * FROM offers WHERE pid=? AND id=?',(p['id'],oid)).fetchone()
        if not o:raise Error('Bu bilet bu ödüle sahip değil.',403)
        ts=now()
        if o['status']=='waiting':self.finish(db,c,o,'expired' if o['due']<=ts else decision,ts)

    def demo_decline(self, db, code, offer_id):
        if not event(db, code)['demo']:
            raise Error('Bu işlem örnek etkinlik içindir.', 403)
        offer_id = num(offer_id, 'Ödül çağrısı', 1, 2**53-1)
        offer = one(db, """SELECT o.* FROM offers o JOIN awards a ON a.id=o.award
            JOIN ranks r ON r.pid=o.pid
            WHERE a.event=? AND o.id=? AND r.kind='main'""", (code, offer_id))
        self.claim(db, code, {'id': offer['pid']}, {'offer': offer_id, 'decision': 'declined'})
        return {'ok': True}

    def info(self,db,c):
        ev=dict(event(db,c));ev['prizes']=json.loads(ev['prizes'])
        ev['prize_groups'] = self.groups(db, c)
        counts=dict(active=0,pending=0,inactive=0)
        counts.update(dict(db.execute('SELECT status,COUNT(*) FROM people WHERE event=? GROUP BY status',(c,))))
        ev['counts']=counts
        return ev

    def me(self,db,c,p):
        pid=p['id']
        info=dict(one(db,'SELECT name,status FROM people WHERE id=?',(pid,)))
        r=db.execute('SELECT kind,n FROM ranks WHERE pid=?',(pid,)).fetchone()
        o=db.execute('SELECT o.id,o.status,o.due,a.slot,a.label FROM offers o JOIN awards a ON a.id=o.award WHERE pid=?',(pid,)).fetchone()
        info_event = self.info(db,c)
        rank = dict(r) if r else None
        if rank:
            self.label_rank(rank, info_event['prize_groups'])
        return dict(**info,event=info_event,rank=rank,offer=dict(o) if o else None)

    @staticmethod
    def label_rank(rank, groups):
        for group in groups:
            if group['first'] <= rank['n'] <= group['last']:
                rank.update(group=group['position'], group_rank=rank['n'] - group['first'] + 1,
                            prize_label=group['label'])
                return

    def results(self,db,c,public=True):
        e = event(db,c)
        groups = self.groups(db, c)
        ranks=[dict(r) for r in db.execute("""SELECT r.kind,r.n,p.name,r.pid AS person_id,o.status,a.label,a.slot FROM ranks r JOIN people p ON p.id=r.pid
          LEFT JOIN offers o ON o.pid=r.pid LEFT JOIN awards a ON a.id=o.award WHERE r.event=? ORDER BY r.kind,r.n""",(c,))]
        awards=[dict(r) for r in db.execute("""SELECT a.slot,a.label,p.name,o.id AS offer_id,o.status,o.due,r.kind,r.n FROM awards a
          JOIN offers o ON o.id=(SELECT MAX(t.id) FROM offers t WHERE t.award=a.id) JOIN people p ON p.id=o.pid
          JOIN ranks r ON r.pid=o.pid WHERE a.event=? ORDER BY a.slot""",(c,))]
        for rank in ranks + awards:
            self.label_rank(rank, groups)
        for a in awards:
            if a['status'] in ('expired','declined'):a.update(status='exhausted',name='')
        pool = []
        if e['state'] == 'drawn':
            pool = [dict(p) for p in db.execute("""SELECT p.id,p.name FROM eligible JOIN people p ON p.id=eligible.pid
                  WHERE p.event=? ORDER BY p.id""", (c,))]
        elif not public:
            pool = [dict(p) for p in db.execute("""SELECT id,name FROM people WHERE event=? AND status='active'
                  AND revoked=0 ORDER BY id""", (c,))]
        if public:
            for row in ranks + awards + pool:
                row['name'] = short_name(row['name'])
            for row in awards:
                del row['offer_id']
        return dict(ranks=ranks,awards=awards,pool=pool)

def read_csv(s):
    if not isinstance(s,str) or len(s)>2_000_000:raise Error('CSV en fazla 2 MB olabilir.')
    s=s.lstrip('\ufeff')
    try:dialect=csv.Sniffer().sniff(s[:5000],delimiters=',;\t')
    except csv.Error:dialect=csv.excel
    try:
        rd=csv.reader(io.StringIO(s,newline=''),dialect,strict=True);hdr=next(rd,[])
        rows=[r for r in rd if any(t.strip() for t in r)]
    except csv.Error:raise Error('CSV metni okunamadı.')
    if not hdr or len(hdr)!=len(set(hdr)) or not 1<=len(rows)<=2000 or any(len(r)!=len(hdr) for r in rows):
        raise Error('CSV başlıkları benzersiz, satırları aynı genişlikte olmalı. 1–2000 kayıt seç.')
    fields={'external_id':['external_id','id','kimlik','katilimci_id'],'name':['name','ad','ad_soyad','isim'],'ticket':['ticket','qr','bilet','bilet_kodu'],'tags':['tags','etiket','etiketler']}
    def norm(v):
        return ''.join(x for x in unicodedata.normalize('NFD',v.lower().replace('ı','i')) if not unicodedata.combining(x)).strip().replace(' ','_')
    mapping={k:next((h for h in hdr if norm(h) in v),'') for k,v in fields.items()}
    return hdr,rows,mapping
