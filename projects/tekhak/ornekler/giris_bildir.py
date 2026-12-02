"""Server-side adapter example. Set TEKHAK_URL and TEKHAK_KEY in your environment."""
import json,os,sys,urllib.request,urllib.error
def check_in(url,key,identity,name,ticket,tags):
    data={'external_id':identity,'name':name,'ticket':ticket,'tags':tags}
    req=urllib.request.Request(url,data=json.dumps(data).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+key})
    with urllib.request.urlopen(req,timeout=15) as r:return json.load(r)
if __name__=='__main__':
    if not os.getenv('TEKHAK_URL') or not os.getenv('TEKHAK_KEY'):sys.exit('Önce TEKHAK_URL ve TEKHAK_KEY değerlerini ayarla. ENTEGRASYON.md dosyasına bak.')
    try:print(check_in(os.environ['TEKHAK_URL'],os.environ['TEKHAK_KEY'],'uye-104','Deniz Örnek','BILET-104',['Atölye']))
    except urllib.error.HTTPError as e:sys.exit(f'HTTP {e.code} · '+e.read().decode('utf-8','replace'))
    except urllib.error.URLError as e:sys.exit('Sunucuya ulaşılamadı: '+str(e.reason))
