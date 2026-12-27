import time, re, threading, hashlib
from datetime import datetime,timedelta,timezone
import streamlit as st
from club import today,verify

@st.cache_resource
def limiter():
    return threading.Lock(),[]

def leave():
    st.session_state.clear()
    st.query_params.clear()
    st.rerun()

def dashboard(store,user,hashed):
    s=st.session_state
    stamp=hashlib.sha256((user+"|"+hashed).encode()).digest()
    st.markdown("""<style>.block-container{max-width:1030px;padding-top:3.5rem}
    .owner{background:#142239;color:#fff;padding:24px 28px;border-radius:20px;margin-bottom:15px}
    .owner strong{font-size:30px;letter-spacing:-1px}.owner small{display:block;color:#d4fa55;font-weight:700;letter-spacing:2px}
    div[data-testid=stForm]{background:white;border-radius:16px}[data-testid=stHeader]{background:transparent}
    .block-container{max-width:930px;padding:3.8rem 24px 3rem}
    .owner{background:linear-gradient(115deg,#10192a,#233b5c);padding:27px 30px}
    .owner strong{font-size:35px;letter-spacing:-1.3px}
    .stButton button,.stFormSubmitButton button{min-height:46px;border-radius:12px;font-weight:700}
    .stFormSubmitButton button{background:#172339!important;color:white!important;width:100%}
    .stFormSubmitButton button:hover{background:#30476a!important}
    [data-testid=stForm]{padding:24px!important;border:1px solid #dae1ea!important;box-shadow:0 8px 24px #17233908}
    [role=radiogroup]{display:grid!important;grid-template-columns:repeat(4,1fr);gap:6px!important}
    [role=radiogroup] label{display:flex;justify-content:center;min-height:46px;padding:5px 8px;margin:0!important;border-radius:11px;background:#fff;border:1px solid #d2dbe7}
    [role=radiogroup] label:has(input:checked){background:#e8f6bc;border-color:#799820}
    [role=radiogroup] label p{font-size:14px;font-weight:650}
    @media(max-width:720px){
    .block-container{padding:3.25rem 13px 2rem}.owner{padding:18px}.owner strong{font-size:28px}
    [data-testid=stForm]{padding:14px!important}input,textarea{font-size:16px!important}
    [role=radiogroup]{grid-template-columns:1fr 1fr} [role=radiogroup] label{padding:3px}
    [role=radiogroup] label p{font-size:13px}
    .stButton button,.stFormSubmitButton button,.stFormSubmitButton{width:100%}
    }</style>
<div class="owner"><small>FITPRO / OWNER</small><strong>Club dashboard</strong></div>""",unsafe_allow_html=True)
    if not user or not hashed or s.get('auth')!=stamp or time.time()-s.get('seen',0)>1800:
        s.pop('auth',None)
        if not user or not hashed: st.info('Owner access is not configured. Run setup_owner.py locally or configure private hosting secrets.')
        else:
            # Streamlit runs the callback before its normal form rerender.
            # Avoid triggering a second rerun while the browser clears the form.
            def sign_in():
                name = s.pop("login_username", "")
                password = s.pop("login_password", "")
                lock, attempts = limiter()
                with lock:
                    now = time.time()
                    attempts[:] = [v for v in attempts if now - v < 60]
                    blocked = len(attempts) >= 8
                    if not blocked:
                        attempts.append(now)
                if blocked:
                    s.login_error = "Please wait a minute before trying again."
                elif verify(name, password, user, hashed):
                    s.auth = stamp
                    s.seen = time.time()
                    s.pop("login_error", None)
                else:
                    s.login_error = "Incorrect username or password."

            with st.form("login", clear_on_submit=True):
                st.subheader("Owner sign in")
                st.text_input("Username", key="login_username", max_chars=80, autocomplete="username")
                st.text_input("Password", key="login_password", type="password", max_chars=512, autocomplete="current-password")
                st.form_submit_button("Sign in", type="primary", on_click=sign_in)
            error = s.pop("login_error", None)
            if error:
                st.error(error)
        if st.button('← Back to gym'): leave()
        return
    s.seen=time.time()
    if st.button('Sign out and return to gym'): leave()
    with st.expander('Where is my data saved?'):
        st.write('Active storage · '+('PostgreSQL database' if store.url else 'Local SQLite · club.sqlite3'))
        st.write('Prices, announcements, contact details and feedback are stored here. Owner credentials come from server secrets. Login state expires after 30 minutes of inactivity. Trial forms stay in the visitor tab.')
        if not store.url: st.caption('On a temporary cloud disk, data can disappear after a restart. Connect PostgreSQL for persistent hosting.')
    if 'notice' in s: st.success(s.pop('notice'))
    rev,d=store.read()
    if 'editing' not in s: s.editing=rev
    if s.editing!=rev:
        st.warning('Another session changed these settings. Reload to use the latest version.')
        if st.button('Reload settings'):
            s.editing=rev
            st.rerun()
        return
    def save(message):
        if store.save(rev,d):
            s.editing=rev+1
            s.notice=message
        st.rerun()
    section=st.radio('Manage',['Prices','Offers & events','Contact','Feedback'],horizontal=True,label_visibility='collapsed')
    if section=='Prices':
        st.subheader('Membership prices')
        st.caption('Enter the full price for each period. Visitors see updates when they reload the gym page.')
        with st.form('prices'+str(rev)):
            cols=st.columns(3)
            prices=[col.number_input(label+' (₹)',0,10000000,d['prices'][i],step=1) for i,(label,col) in enumerate(zip(['Monthly','Quarterly','Annual'],cols))]
            if st.form_submit_button('Save prices',type='primary'):
                d['prices']=prices
                save('Prices saved for the membership cards and chat.')
    elif section=='Contact':
        with st.form('contact'+str(rev)):
            st.subheader('Public contact details')
            values={k:st.text_input(label,value=d[k],max_chars=180).strip() for k,label in [('name','Gym name'),('phone','Phone with country code, e.g. +91…'),('email','Email'),('address','Address'),('hours','Opening hours')]}
            if st.form_submit_button('Save contact details',type='primary'):
                phone=re.sub(r'[ ()-]','',values['phone'])
                if not values['name'] or not values['hours']: st.error('Gym name and hours are required.')
                elif phone and not re.fullmatch(r'\+[1-9]\d{7,14}',phone): st.error('Enter + and country code followed by your number.')
                elif values['email'] and not re.fullmatch(r'[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}',values['email']): st.error('Check the email address.')
                else:
                    d.update(values)
                    save('Footer and contact answers updated.')
    elif section=='Offers & events':
        st.subheader('Offers & events')
        st.caption('Visibility dates include the last day, in India time. Include the event date or discount terms in the description. These notices do not change the base prices.')
        posts=d['posts']
        index=st.selectbox('Choose an announcement',range(len(posts)+1),format_func=lambda i:'＋ New announcement' if not i else str(i)+' · '+posts[i-1]['title'],key='choose'+str(rev))
        item=posts[index-1] if index else dict(kind='Offer',title='',body='',start=str(today()),end=str(today()+timedelta(days=30)),live=True)
        with st.form(f'post{rev}/{index}'):
            kind=st.selectbox('Type',['Offer','Event'],index=int(item['kind']=='Event'))
            title=st.text_input('Title',item['title'],max_chars=80).strip()
            body=st.text_area('Description',item['body'],max_chars=450).strip()
            a,b=st.columns(2)
            start=a.date_input('Show from',datetime.fromisoformat(item['start']).date())
            end=b.date_input('Show until',datetime.fromisoformat(item['end']).date())
            live=st.checkbox('Publish during these dates',item['live'])
            if st.form_submit_button('Save announcement',type='primary'):
                if not title or not body or end<start: st.error('Fill both fields and check the dates.')
                else:
                    post=dict(kind=kind,title=title,body=body,start=str(start),end=str(end),live=live)
                    if index: posts[index-1]=post
                    else: posts.insert(0,post)
                    save('Announcement saved.')
        if index and st.checkbox('Confirm removal',key=f'rm{rev}/{index}') and st.button('Delete announcement'):
            posts.pop(index-1)
            save('Announcement removed.')
        for p in posts:
            status='Draft' if not p['live'] else 'Scheduled' if str(today())<p['start'] else 'Expired' if str(today())>p['end'] else 'Live'
            st.text(f"{status}  ·  {p['kind']}  ·  {p['title']}  ·  {p['start']} – {p['end']}")
    else:
        st.subheader('Private feedback')
        st.caption('Latest 100 entries · India time')
        entries=store.inbox()
        if not entries: st.info('No feedback yet.')
        for token,epoch,rating,note in entries:
            with st.container(border=True):
                st.caption('★'*rating+'  ·  '+datetime.fromtimestamp(epoch,timezone(timedelta(hours=5,minutes=30))).strftime('%d %b %Y, %H:%M'))
                st.text(note)
                if st.button('Delete feedback',key=token):
                    store.delete(token)
                    st.rerun()
