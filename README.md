# The website of the Sinulog Tour of Duty, Surf Life Saving Cebu

For the Sinulog Tour of Duty only, for every duty year. The group's own site is www.slsciph.com.

One site with a door to each part. It opens at the main address of the group's GitHub Pages. Sinulog Duty stays in its own repository and at its own address, `/sinulog-duty/`: this site only links to it.

**Public:** anyone with the address can read these pages and this code. Never put names, emails, ID lists, patient details, spreadsheet links, passwords or keys here. The pages ask search engines not to list them; that hides nothing.

| Page | What it is | Who can open what is behind it |
| --- | --- | --- |
| `/` | The first page: Sinulog and Logistics | approved officers |
| `/sinulog/` | Every app of the duty. `/team/` is the same page: the Home buttons of the apps open it, also with no signal. Never remove it. The icon on a phone opens `/`. `js/ready.js` makes a phone ready for no signal by itself, on both pages | approved officers |
| `/logistics/` | Logistics, on a phone or a computer | approved officers, while an Admin has it turned ON |
| `/guides/` | Guides, how to install, help | anyone |
| `/guides/questions/` | Questions volunteers ask, with a search, and Ask a question | anyone, no account |
| `/guides/questions/manage/` | Answering those questions | Admins |
| `/files/` | Links to the spreadsheets and folders | approved officers; the Admins' list only Admins |
| `/account/` | Who is signed in, sign out | the person |

**The locks are in Firebase**, in the access rules of Sinulog Duty (`firestore.rules`). Hiding a button here protects nothing.

- Change the words in `tools/build.py`, raise VERSION, run `python3 tools/build.py`, then upload everything. The year and the dates are worked out from today in `js/site.js` (third Sunday of January, the 10 days before it, the Friday after). Never type a year in a page.
- `js/logistics.js` uses `lib/bridge.js` and `logistics/logistics.js` of Sinulog Duty. After a change there, run the checks here too.
- `sw.js` keeps only this site's own pages for use with no signal. It must never answer for `/sinulog-duty/`.
- The questions: `tools/questions.txt`. The two papers: `tools/papers.py`. The links on the Files page are in Firebase (`files/officers`, `files/maintainers`), never here.
- Asked questions: `js/faq.js` (what a visitor's device does), `js/manage.js` (Admins), `js/team.js` (the number on the Sinulog page), `js/search.js`. In Firebase: `faq`, `faqdev`, `faqday`, `faqpub`. It needs Anonymous sign-in turned ON in Firebase; while that is off, questions stay on the device and the page says so. To take asking out: remove those files (not `search.js`) and what `js/questions.js` does with them, `askbox`, `mine` and `pub` in `tools/build.py`, and the names in `sw.js`.
- Checks: the first lines of `checks/serve.py`, `checks/site.py`, `checks/home.py`, `checks/files.py` and `checks/questions.py` say how to run them. Pretend people only. Look at the pictures too.
- To take the site down: delete the repository, or its pages. Sinulog Duty goes on as before.
