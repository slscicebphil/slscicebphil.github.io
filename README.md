# The website of Surf Life Saving Cebu

One site with a door to each part. It opens at the main address of the group's GitHub Pages. Sinulog Duty stays in its own repository and at its own address, `/sinulog-duty/`: this site only links to it.

**Public:** anyone with the address can read these pages and this code. Never put names, emails, ID lists, patient details, spreadsheet links, passwords or keys here. The pages ask search engines not to list them; that hides nothing.

| Page | What it is | Who can open what is behind it |
| --- | --- | --- |
| `/` | The group's home page. Its missing words: `HOME` in `tools/build.py` | approved officers |
| `/team/` | The team page: every app | approved officers |
| `/sinulog/` | Doors to the scanner, the duty map and the maintainer page | each asks for its own sign-in |
| `/logistics/` | Logistics, on a phone or a computer | approved officers, while a maintainer has it turned ON |
| `/guides/` | Guides, how to install, help | anyone |
| `/guides/questions/` | Questions volunteers ask, with a search | anyone |
| `/files/` | Links to the spreadsheets and folders | approved officers; the maintainers' list only maintainers |
| `/account/` | Who is signed in, sign out | the person |

**The locks are in Firebase**, in the access rules of Sinulog Duty (`firestore.rules`). Hiding a button here protects nothing.

- Change the words in `tools/build.py`, raise VERSION, run `python3 tools/build.py`, then upload everything. Dates of the Tour of Duty: also TOUR in `js/site.js`.
- `js/logistics.js` uses `lib/bridge.js` and `logistics/logistics.js` of Sinulog Duty. After a change there, run the checks here too.
- `sw.js` keeps only this site's own pages for use with no signal. It must never answer for `/sinulog-duty/`.
- The questions: `tools/questions.txt`. The two papers: `tools/papers.py`. The links on the Files page are in Firebase (`files/officers`, `files/maintainers`), never here.
- Checks: the first lines of `checks/serve.py`, `checks/site.py`, `checks/home.py` and `checks/files.py` say how to run them. Pretend people only. Look at the pictures too.
- To take the site down: delete the repository, or its pages. Sinulog Duty goes on as before.
