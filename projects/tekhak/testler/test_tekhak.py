"""App and HTTP regression checks. Run with python -m unittest discover -s testler -v."""
import concurrent.futures,http.client,json,sqlite3,sys,tempfile,threading,time,unittest
from contextlib import closing
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'uygulama'))
from server import Server,restore,qr
from core import Store,Error,now

class Raffle(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);self.folder=Path(tmp.name)
        self.st=Store(self.folder/'tek.sqlite3');self.s=Server(('127.0.0.1',0),self.st)
        threading.Thread(target=self.s.serve_forever,kwargs={'poll_interval':.02},daemon=True).start()
        self.addCleanup(self.s.server_close);self.addCleanup(self.s.shutdown)
        self.cookie='';status,h,_=self.req('/yonetim',raw=True);self.assertEqual(status,200);self.cookie=h['Set-Cookie'].split(';')[0]
        self.c='KAMP26';self.add_event(self.c)
    def req(self,path,d=None,raw=False,hdr=None):
        with closing(http.client.HTTPConnection('127.0.0.1',self.s.server_port,timeout=12)) as h:
            headers={'Cookie':self.cookie,'Content-Type':'application/json',**(hdr or {})}
            h.request('GET' if d is None else 'POST',path,body=None if d is None else json.dumps(d).encode(),headers=headers)
            r=h.getresponse();v=r.read();return r.status,dict(r.getheaders()),v if raw else json.loads(v)
    def ok(self,path,d=None,**kw):
        s,h,v=self.req(path,d,**kw);self.assertEqual(s,200,v);return v
    def add_event(self,c):return self.ok('/api/admin/events',dict(code=c,title='Kampüs',mains=2,reserves=2,prizes=['Kitap','Atölye'],minutes=1))
    def a(self,op=''):return '/api/admin/event/'+self.c+('/'+op if op else '')
    def p(self,op):return '/api/public/'+self.c+'/'+op
    def person(self,i):return self.ok(self.a('checkin'),dict(name='Kişi '+str(i),external_id='U'+str(i),ticket='B-'+str(i)))
    def vote(self,i):return self.ok(self.p('vote'),dict(ticket='B-'+str(i),active=True))
    def draw(self):
        for i in range(6):self.person(i);self.vote(i)
        self.ok(self.a('close'),{});self.ok(self.a('draw'),{});return self.ok(self.a())['results']
    def tkt(self,rank):return 'B-'+rank['name'].split()[-1]
    def claim(self,rank,decision):
        ticket=self.tkt(rank);o=self.ok(self.p('me'),{'ticket':ticket})['offer']
        return self.ok(self.p('claim'),{'ticket':ticket,'offer':o['id'],'decision':decision})
    def test_concurrent_entry_and_vote_have_one_identity(self):
        with concurrent.futures.ThreadPoolExecutor(6) as pool:
            entries=list(pool.map(lambda _:self.person(1),range(10)))
            list(pool.map(lambda _:self.vote(1),range(12)))
        self.assertEqual(sum(x['created'] for x in entries),1)
        self.assertEqual(self.ok(self.a())['event']['counts'],dict(active=1,inactive=0,pending=0))
    def test_aliases_and_collision_rollback(self):
        self.person(1)
        self.ok(self.a('checkin'),dict(name='Farklı yazım',external_id='U1',ticket='ALIAS'))
        self.assertEqual(self.ok(self.p('me'),dict(ticket='ALIAS'))['name'],'Kişi 1')
        self.assertEqual(self.req(self.a('checkin'),dict(name='Başka',external_id='U2',ticket='ALIAS'))[0],409)
        self.assertEqual(len(self.ok(self.a())['people']),1)
    def test_unknown_shared_foreign_and_revoked_tickets(self):
        id=self.person(1)['id'];personal=self.ok(self.a('ticket/'+str(id)));self.add_event('OTURUM2')
        self.assertEqual(self.ok(self.p('me'),{'ticket':personal['url']})['name'],'Kişi 1')
        for v in ('INVALID',self.c,self.s.loop+'/katil/'+self.c):self.assertEqual(self.req(self.p('me'),{'ticket':v})[0],403)
        self.assertEqual(self.req('/api/public/OTURUM2/me',{'ticket':personal['ticket']})[0],403)
        self.ok(self.a('person/'+str(id)),dict(revoke=True))
        for v in [personal['ticket'],'B-1']:self.assertEqual(self.req(self.p('me'),dict(ticket=v))[0],403)
    def test_gate_late_vote_shortage_and_settings(self):
        self.person(0);self.person(1);self.vote(0);self.ok(self.a('close'),{})
        self.assertEqual(self.ok(self.p('me'),dict(ticket='B-1'))['status'],'inactive')
        self.assertEqual(self.req(self.p('vote'),dict(ticket='B-1',active=True))[0],409)
        self.assertEqual(self.req(self.a('draw'),{})[0],409)
        self.ok(self.a('reopen'),{});self.vote(1);self.ok(self.a('settings'),dict(mains=1,reserves=1,minutes=2,prizes=['Kitap']))
        self.ok(self.a('close'),{});self.ok(self.a('draw'),{});self.assertEqual(len(self.ok(self.p('results'))['ranks']),2)
    def test_draw_fixed_and_persistent(self):
        original=self.draw()
        with concurrent.futures.ThreadPoolExecutor(6) as pool:list(pool.map(lambda _:self.ok(self.a('draw'),{}),range(8)))
        self.assertEqual(len(set(r['name'] for r in original['ranks'])),4)
        st=Store(self.st.path)
        with st.tx() as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM eligible').fetchone()[0],6);self.assertEqual(st.results(db,self.c,False),original)
    def test_reserved_prizes_follow_order_and_exhaustion(self):
        m1,m2,r1,r2=self.draw()['ranks']
        with concurrent.futures.ThreadPoolExecutor(5) as pool:list(pool.map(lambda _:self.claim(m1,'declined'),range(7)))
        self.assertEqual(self.ok(self.p('me'),dict(ticket=self.tkt(r1)))['offer']['slot'],1)
        self.assertIsNone(self.ok(self.p('me'),dict(ticket=self.tkt(r2)))['offer'])
        self.claim(r1,'accepted');self.assertEqual(self.claim(r1,'declined')['offer']['status'],'accepted')
        self.claim(m2,'declined');self.claim(r2,'declined')
        self.assertEqual([a['status'] for a in self.ok(self.p('results'))['awards']],['accepted','exhausted'])
    def test_expiry_and_restart_catchup(self):
        ranks=self.draw()['ranks']
        with self.st.tx(True) as db:db.execute('UPDATE offers SET due=?',(now()-1,))
        self.st.tick();self.assertEqual([(a['kind'],a['n']) for a in self.ok(self.p('results'))['awards']],[('reserve',1),('reserve',2)])
        with self.st.tx(True) as db:db.execute("UPDATE offers SET due=? WHERE status='waiting'",(now()-1,))
        Store(self.st.path);self.assertTrue(all(a['status']=='exhausted' for a in self.ok(self.p('results'))['awards']))
        self.assertEqual(self.claim(ranks[0],'accepted')['offer']['status'],'expired')
    def test_person_cannot_claim_someone_elses_prize(self):
        r=self.draw()['ranks'];id=self.ok(self.p('me'),{'ticket':self.tkt(r[0])})['offer']['id']
        self.assertEqual(self.req(self.p('claim'),dict(ticket=self.tkt(r[1]),offer=id,decision='accepted'))[0],403)
    def test_adapters_rotation_scoping_tags_and_disabling(self):
        for i,(mode,arg,full) in enumerate([('prefix','T:','T:S0'),('query','ticket','https://sample.invalid/t?ticket=S1')]):
            s=self.ok(self.a('sources'),dict(mode=mode,arg=arg,label=mode,tags=['Kaynak']))
            path='/api/v1/checkins/'+self.c+'/'+s['id'];d=dict(name='İdil',external_id=str(i),ticket='S'+str(i),tags=['VIP'])
            h={'Authorization':'Bearer '+s['key']};self.assertEqual(self.req(path,d)[0],401)
            self.assertTrue(self.ok(path,d,hdr=h)['created']);self.assertFalse(self.ok(path,d,hdr=h)['created'])
            self.assertEqual(self.ok(self.p('me'),dict(ticket=full))['name'],'İdil')
            new=self.ok(self.a('source/'+s['id']),dict(action='rotate'));self.assertEqual(self.req(path,d,hdr=h)[0],401)
            self.ok(self.a('source/'+s['id']),dict(action='disable'))
            self.assertEqual(self.req(path,d,hdr={'Authorization':'Bearer '+new['key']})[0],403);self.assertEqual(self.req(self.p('me'),dict(ticket=full))[0],403)
        self.assertEqual(self.ok(self.a())['people'][0]['tags'],['Kaynak','VIP'])
    def test_csv_headers_preview_and_all_or_nothing(self):
        text='\ufeffKimlik;İsim;Bilet;Etiketler\r\nA;"Ada; Örnek";TK1;A|B\r\nB;Ece;TK2;B'
        v=self.ok(self.a('csv-preview'),dict(text=text));self.assertEqual(v['rows'][0][1],'Ada; Örnek')
        self.assertEqual(self.ok(self.a('csv-import'),dict(text=text,mapping=v['auto']))['new'],2)
        self.assertEqual(self.ok(self.a('csv-import'),dict(text=text))['matched'],2)
        self.assertEqual(self.req(self.a('csv-import'),dict(text='id,name,ticket\nC,Üç,TC\nD,Dört,TK1'))[0],409)
        self.assertEqual(len(self.ok(self.a())['people']),2);self.assertTrue(self.ok(self.a('people.csv'),raw=True).startswith(b'\xef\xbb\xbf'))
    def test_local_admin_and_public_names(self):
        self.draw();self.assertEqual(self.req(self.a(),hdr={'Cookie':''})[0],403)
        self.assertEqual(self.req(self.a(),hdr={'Host':'other.example'})[0],403)
        self.assertEqual(self.req(self.a('close'),{},hdr={'Origin':'http://other.example'})[0],403)
        self.assertTrue(all(r['name'].endswith('.') for r in self.ok(self.p('results'))['ranks']))
        self.assertIn(b'<svg',self.ok(self.p('qr'),raw=True))
    def test_backup_restore_preserves_tickets(self):
        self.person(1);file=self.folder/'export.sqlite3';file.write_bytes(self.ok('/api/admin/backup',raw=True));out=self.folder/'restored.sqlite3';Store(out);restore(file,out)
        st=Store(out)
        with st.tx() as db:self.assertEqual(st.identify(db,self.c,'B-1')['name'],'Kişi 1')
        self.assertTrue(list(self.folder.glob('onceki-*.sqlite3')))
    def test_demo_isolation_and_delete_confirmation(self):
        c=self.ok('/api/admin/demo',{})['code'];p='/api/admin/event/'+c
        self.assertEqual(len(self.ok(p)['people']),12);self.assertEqual(self.req(p+'/delete',dict(confirm='X'))[0],400)
        self.ok(p+'/delete',dict(confirm=c));self.assertEqual(self.req(p)[0],404);self.assertFalse(self.ok(self.a())['people'])
