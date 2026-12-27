# FitPro AI • Mobile V5

## Purane Owner Edition se upgrade
Pehle app stop karke purane folder ka backup rakho. Naye FitPro_AI folder mein purani .streamlit/secrets.toml aur club.sqlite3 copy karo agar local SQLite use karte ho. PostgreSQL use karte ho to same DATABASE_URL rakho. Existing credentials ke saath setup_owner.py dobara mat chalao. Agar data/gym.json customize ki thi to apni FAQ changes bhi merge karo. Dashboard mein Where is my data saved? kholkar storage check karo.

## Start locally
Use Python 3.11 or 3.12. Extract the ZIP into a new folder. Open the folder containing app.py in VS Code and run these commands one by one.

    python -m pip install -r requirements.txt
    python setup_owner.py
    python -m streamlit run app.py

Choose an owner username (up to 80 characters) and a unique password (12–512 characters). The password prompt hides your keystrokes. Setup creates private .streamlit/secrets.toml with a salted password hash. Run setup once. No shared password is included. Keep this file out of Git. To reset access, remove only the OWNER_USER and OWNER_HASH lines locally, rerun setup and restart. Update hosted secrets separately.

## Owner workflow
Open Owner login in the footer or append ?page=owner to the app URL. One owner account per deployment. Sign out before leaving a shared device. After 30 minutes of inactivity, the next interaction requires sign-in. Repeated login attempts are limited per server process.

- Prices updates the three INR base prices. Save and reload any existing visitor tab. New chat answers use the saved rates. Past messages remain unchanged.
- Offers & events supports multiple announcements. Pick New announcement or an existing entry, set visibility dates (inclusive, India time), and publish, edit, hide or delete it. Write any discount, eligibility or event time in Description. Offer text does not automatically change plan prices.
- Contact publishes the name, phone with international prefix, email, address and opening hours. Empty details stay hidden. Replace the sample information and review data/gym.json before showing a real gym.
- Feedback shows the latest 100 stored ratings and comments. Older entries remain in the database. Delete entries as needed. Feedback is saved, even in this demo. Do not enter sensitive information. The trial form remains a simulated enquiry with browser CSV download. No real booking or charge.

## Hosting
Use a separate deployment and database per gym. Upload project contents including data and .streamlit/config.toml, excluding secrets, local databases and cache files. Choose app.py as the main file. In hosting Secrets copy the two top-level OWNER_ lines from your local secrets file. For durable cloud storage set the top-level DATABASE_URL to a private PostgreSQL connection string provided by your database host with TLS enabled. Give the application account table creation and read/write access in its dedicated database. Restart. The app creates tables on first use. A fresh database starts with the demo configuration. Local settings are not copied automatically.

Without DATABASE_URL, SQLite saves data in club.sqlite3 beside app.py. Back up this file locally. Temporary cloud disks can lose this file on restart or redeploy. Use HTTPS, review public feedback abuse protection, access and retention before commercial use. This is a single-club prototype.

Optional GROQ_API_KEY and GROQ_MODEL enable an opt-in AI toggle. Prices, contact details, opening hours and announcements use direct stored answers. Other supported FAQ queries may be sent to Groq if enabled. Test with python -m unittest discover -s tests -v.
