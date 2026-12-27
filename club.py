import json, sqlite3, re, os, hashlib, secrets, hmac, time
from contextlib import contextmanager
from datetime import datetime, timezone, timedelta
from pathlib import Path
from engine import GYM

def today():
    return datetime.now(timezone(timedelta(hours=5,minutes=30))).date()

def encode(password):
    salt=secrets.token_hex(16)
    return salt+':'+digest(password,salt)

def digest(password,salt):
    return hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt),600000).hex()

def verify(username,password,owner,encoded):
    if not owner or not encoded or not password: return False
    try:
        salt,expected=encoded.split(':')
        ok=hmac.compare_digest(digest(password,salt),expected)
        return ok and hmac.compare_digest(username.strip().encode(),owner.encode())
    except (ValueError,TypeError): return False

def defaults():
    return dict(name='FitPro AI',phone='',email='',address='',hours='Mon–Sat 5 AM–11 PM · Sun 7 AM–2 PM',
                prices=[int(re.sub(r'\D','',p['price'])) for p in GYM['plans']],posts=[])

class Store:
    def __init__(self,url=''):
        self.url=url
        with self.db() as run:
            run('CREATE TABLE IF NOT EXISTS fitpro_config (id INTEGER PRIMARY KEY, rev INTEGER, body TEXT)')
            run('INSERT INTO fitpro_config VALUES (1,0,?) ON CONFLICT (id) DO NOTHING',(json.dumps(defaults()),))
            run('CREATE TABLE IF NOT EXISTS fitpro_feedback (id TEXT PRIMARY KEY, created BIGINT, rating INTEGER, note TEXT)')
    @contextmanager
    def db(self):
        if self.url:
            import psycopg
            con=psycopg.connect(self.url,connect_timeout=8)
        else:
            con=sqlite3.connect(Path(__file__).parent/'club.sqlite3',timeout=10)
        try:
            with con:
                yield lambda sql,args=():con.execute(sql.replace('?','%s') if self.url else sql,args)
        finally: con.close()
    def read(self):
        with self.db() as run:
            rev,body=run('SELECT rev,body FROM fitpro_config WHERE id=1').fetchone()
            return rev,json.loads(body)
    def save(self,rev,data):
        with self.db() as run:
            return run('UPDATE fitpro_config SET body=?, rev=rev+1 WHERE id=1 AND rev=?',(json.dumps(data),rev)).rowcount==1
    def add(self,token,rating,note):
        if type(rating)!=int or not 1<=rating<=5 or not isinstance(note,str) or not 1<=len(note.strip())<=600:
            raise ValueError('Invalid feedback')
        with self.db() as run:
            run('INSERT INTO fitpro_feedback VALUES (?,?,?,?) ON CONFLICT (id) DO NOTHING',(token,int(time.time()),rating,note.strip()))
    def inbox(self):
        with self.db() as run:
            return run('SELECT * FROM fitpro_feedback ORDER BY created DESC LIMIT 100').fetchall()
    def delete(self,token):
        with self.db() as run: run('DELETE FROM fitpro_feedback WHERE id=?',(token,))

def public(data,day=None):
    stamp=(day or today()).isoformat()
    active=[p for p in data['posts'] if p['live'] and p['start']<=stamp<=p['end']]
    plans=[dict(p,price='₹'+format(v,',')) for p,v in zip(GYM['plans'],data['prices'])]
    return {**{k:data[k] for k in ('name','phone','email','hours','address')},'plans':plans,'posts':active,
            'welcome':"Hey! I'm your membership assistant. Ask me about fees, timings, trials or upcoming events.",
            'suggestions':GYM['suggestions']+['Current offers','Events']}

def facts(b):
    rows=[dict(r) for r in GYM['knowledge']]
    by={r['id']:r for r in rows}
    by['FP01'].update(answer=' · '.join(p['name']+' '+p['price'] for p in b['plans'])+'. Standard gym access included. Personal training is separate.',
                      keywords=by['FP01']['keywords']+['yearly','saal','mahine','rate','rates'])
    by['FP02']['answer']=b['hours']
    by['FP09']['answer']=' · '.join(filter(None,[b['name'],b['phone'],b['email'],b['address']])) if any(b[k] for k in ['phone','email','address']) else 'Contact details have not been added yet.'
    for kind,id,keywords in [('Offer','FP08',['sale','deal','deals','discounts','ऑफर्स']),('Event','FP13',['event','events','workshop','competition','इवेंट'])]:
        posts=[p for p in b['posts'] if p['kind']==kind]
        answer='\n'.join(f"{p['title']} — {p['body']} ({p['start']} to {p['end']} IST)" for p in posts) or 'No active '+kind.lower()+'s right now.'
        rows=[r for r in rows if r['id']!=id]+[dict(id=id,title=kind+'s',keywords=by.get(id,{}).get('keywords',[])+keywords,answer=answer)]
    return rows
