from getpass import getpass
from pathlib import Path
from club import encode
import json
def main():
    path=Path(__file__).parent/'.streamlit'/'secrets.toml'
    path.parent.mkdir(exist_ok=True)
    if path.exists() and 'OWNER_' in path.read_text(encoding='utf8'):
        raise SystemExit('Owner already set. See README for password reset.')
    user=input('Owner username: ').strip()
    pw=getpass('New password (12+ characters): ')
    if not 1<=len(user)<=80 or not 12<=len(pw)<=512 or pw!=getpass('Repeat password: '):
        raise SystemExit('Username required, password too short or passwords did not match.')
    old=path.read_text(encoding='utf8') if path.exists() else ''
    path.write_text('OWNER_USER = '+json.dumps(user)+'\nOWNER_HASH = "'+encode(pw)+'"\n'+old,encoding='utf8')
    path.chmod(0o600)
    print('Owner ready. Restart Streamlit. Keep .streamlit/secrets.toml private.')
if __name__=='__main__': main()
