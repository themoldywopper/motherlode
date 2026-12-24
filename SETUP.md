# Put MOTHERLODE online: the beginner's guide

You need a computer (Windows, Mac or Linux), a Google account and a GitHub account. No coding.
Allow about 30 minutes the first time. After that, updates go live by themselves.

**What runs where**

| Part | Where | Plan it needs |
|---|---|---|
| The website, solo digs, daily digs | Firebase Hosting | Free (Spark) |
| Sign up, sign in, coins, shop, history | Firebase Authentication + Realtime Database | Free (Spark) |
| Multiplayer referee (timer and scores) | Firebase Cloud Functions | Pay-as-you-go (Blaze). Needs a payment card, has a free monthly allowance |
| Your code and the automatic question generator | GitHub | Free |

No card? Do parts 1–4 and choose "free plan" in step 4.4. Everything except multiplayer works. Part 7 shows a way to run multiplayer without a card.

---

## Part 1 · Create the Firebase project (5 min)

1. Open <https://console.firebase.google.com> and sign in with Google.
2. Click **Create a project** (or **Get started**). Name it, for example `motherlode-game`. Under the name you will see the **project ID**. **Write it down.**
3. Google Analytics: turn it **off**. Click **Create project**, wait, then **Continue**.

### 1a · Switch on sign-in
1. Left menu: **Security → Authentication** (older consoles: *Build → Authentication*). Click **Get started**.
2. Tab **Sign-in method** → **Email/Password** → switch on the **first** toggle only → **Save**.
3. **Add new provider → Anonymous** → **Enable** → **Save**. (This lets guests play multiplayer.)

### 1b · Create the database
1. Left menu: **Databases & Storage → Realtime Database** (older consoles: *Build → Realtime Database*). Not "Firestore".
2. Click **Create database**. Location: **Singapore (asia-southeast1)** is best for India and Asia.
3. Choose **Locked mode** → **Enable** / **Done**. (Our own rules are uploaded later.)

> Picked another location? Europe → use region `europe-west1`. United States → `us-central1`. You will type this region in step 2 and step 3 below.

---

## Part 2 · Paste your Firebase settings (3 min)

1. Unzip `motherlode.zip`. You get a folder called `motherlode`.
2. In the Firebase console click the **⚙ gear → Project settings**. Scroll to **Your apps** and click the web icon **`</>`**.
3. App nickname: `motherlode`. Leave "Firebase Hosting" unticked. Click **Register app**.
4. You now see code with `const firebaseConfig = { … }`. Keep this page open.
5. Open **`motherlode/public/config.js`** in Notepad (Windows) or TextEdit (Mac). Copy each value between the quotes:

```js
window.MOTHERLODE_CONFIG = {
  firebase: {
    apiKey: "AIza…",                                   // ← paste yours
    authDomain: "motherlode-game.firebaseapp.com",      // ← paste yours
    databaseURL: "https://motherlode-game-default-rtdb.asia-southeast1.firebasedatabase.app",  // ← see below
    projectId: "motherlode-game",                       // ← paste yours
    storageBucket: "motherlode-game.firebasestorage.app",
    messagingSenderId: "1234567890",
    appId: "1:1234567890:web:abc123"
  },
  region: "asia-southeast1",
  refereeUrl: ""
};
```

**`databaseURL` missing in the console's code?** Go to **Realtime Database**; the address is at the top of the data tab (starts with `https://`, ends with `.firebasedatabase.app` or `.firebaseio.com`). Copy it without a slash at the end.

6. Save the file. These values are meant to be public; it is fine that they are in the website.

---

## Part 3 · Two small files (1 min)

1. Open **`motherlode/.firebaserc`** and replace `PUT-YOUR-PROJECT-ID-HERE` with your project ID:
```json
{ "projects": { "default": "motherlode-game" } }
```
(On a Mac press **Cmd + Shift + .** in Finder to see files that start with a dot.)

2. Only if you did **not** choose Singapore: open **`motherlode/functions/settings.json`** and change `"region"` to the same region you put in `config.js`.

---

## Part 4 · Put it online (10 min)

1. Install **Node.js** (the LTS version, 22 or newer) from <https://nodejs.org>. Click Next until it is done.
2. Open a terminal **inside the motherlode folder**:
   - Windows: open the folder, click the address bar, type `cmd`, press Enter.
   - Mac: right-click the folder → *New Terminal at Folder*.
3. Paste these lines one at a time, pressing Enter after each:
```
npm install -g firebase-tools
firebase login
```
   A browser window opens. Pick the same Google account and click **Allow**. (Mac says "permission denied"? Use `sudo npm install -g firebase-tools`.)

4. Choose one:

   **A · With multiplayer (Blaze plan)**
   1. In the Firebase console click **Upgrade** (bottom left) → **Blaze** → add a payment card. Set a **budget alert**, for example ₹100 or $1, when it offers one.
   2. Paste:
```
npm run deploy
```
   The first time takes 5–8 minutes. If it asks how many days to keep container images, press **Enter**. If it says an API was just enabled or a permission is still being set up, wait two minutes and run the same line again; this is normal on the first deploy.

   **B · Free plan (everything except multiplayer)**
```
npm run deploy:free
```

5. At the end you see **Hosting URL: https://YOUR-PROJECT-ID.web.app**. That is your game. 🎉

**Check it:** open the address → play a dig → **Sign in → Sign up** → open the shop → on plan A tap **Race → Private room** and open the invite link on a second phone.

---

## Part 5 · Save the code on GitHub, with automatic updates (8 min)

1. On <https://github.com> click **+ → New repository**. Name: `motherlode`. Choose **Private** (the repository holds all the answers). Do not add a README. **Create repository**.
2. Install **GitHub Desktop** (<https://desktop.github.com>), sign in, then **File → Add local repository** → choose the `motherlode` folder → **create a repository** → **Create repository** → **Publish repository** (keep "private" ticked).

Your code is now safe on GitHub. For automatic deploys:

3. Make a key for GitHub: Firebase console → **⚙ → Project settings → Service accounts → Generate new private key**. A `.json` file downloads. **Treat it like a password.** Never put it in the motherlode folder.
4. Give that key permission to deploy: open <https://console.cloud.google.com/iam-admin/iam>, pick your project at the top, find the row that starts with `firebase-adminsdk`, click the **pencil**, **Add another role → Editor**, add another role → **Service Account User**, add another role → **Cloud Functions Admin**, then **Save**.
5. On GitHub open your repository → **Settings → Secrets and variables → Actions**.
   - Tab **Secrets → New repository secret**. Name: `FIREBASE_SERVICE_ACCOUNT`. Value: open the `.json` file in Notepad, copy **everything**, paste. **Add secret**.
   - Tab **Variables → New repository variable**: `FIREBASE_PROJECT_ID` = your project ID.
   - Another variable: `FIREBASE_DATABASE_URL` = your databaseURL.
   - Free plan only: another variable `DEPLOY_ONLY` = `hosting,database`.
6. Tab **Actions** → *Deploy to Firebase* → **Run workflow**. A green tick means it works. From now on, every change you push goes live by itself.
7. So that the question generator can save new questions: **Settings → Actions → General → Workflow permissions → Read and write permissions → Save**.

**The question generator** (*Grow the question library*) runs every Monday. It looks at how far your keenest player has got and how many daily digs are left. If any vault is running low it adds new checked questions, saves them and redeploys. To add some now: **Actions → Grow the question library → Run workflow**, type `2100`, run.

---

## Part 6 · Looking after it

**Installing an update zip:** open your Codespace, upload `motherlode-update.zip` to the top of the file list, then run these one at a time in the terminal:
```
unzip -o motherlode-update.zip
rm motherlode-update.zip
npm run deploy:free
git add -A
git commit -m "Update"
git push
```
Use `npm run deploy` instead of `npm run deploy:free` if you have switched multiplayer on.

**"This should count" reports:** Firebase console → Realtime Database → open **reports**. Each entry shows the prompt and what the player typed.
To accept one, add it to `library/fixes.json` (examples are inside the file) and push. The next deploy includes it.

**Your own web address:** Firebase console → **Hosting → Add custom domain**. Then also add it under **Authentication → Settings → Authorized domains**.

**What does it cost?** The Blaze plan has free monthly allowances for functions, hosting and the database, and you only pay above them. A small site normally stays inside them, apart from a few cents at most for storing the function. Check **Usage and billing** in the console now and then.

**Faster first match:** with no players for a while, the referee goes to sleep and the first multiplayer tap takes a few seconds. To keep it awake set `"minInstances": 1` in `functions/settings.json` and deploy. This one does cost money every month.

---

## Part 7 · Multiplayer without a payment card (optional)

You can run the referee on Render's free plan. It falls asleep after 15 quiet minutes and then needs about a minute to wake up.

1. Do parts 1–5 on the free plan first (code on GitHub, `npm run deploy:free`).
2. On <https://render.com> sign up with GitHub → **New → Web Service** → choose your `motherlode` repository.
3. Settings: **Build command** `node tools/build.mjs functions && npm install --prefix functions` · **Start command** `node functions/standalone.js` · Instance type **Free**.
4. **Environment variables**: `FIREBASE_SERVICE_ACCOUNT` = the whole text of the key file from part 5 step 3 · `FIREBASE_DATABASE_URL` = your databaseURL · `ALLOWED_ORIGIN` = `https://YOUR-PROJECT-ID.web.app`.
5. **Create Web Service**. When it is live, copy its address (`https://….onrender.com`) into `refereeUrl` in `public/config.js`, then run `npm run deploy:free` again.

---

## Try it on your own computer

```
npm start
```
Open <http://localhost:5173>. Guest play works straight away. Sign-in and multiplayer use your real Firebase project once `config.js` is filled in.

## When something goes wrong

| What you see | What to do |
|---|---|
| "Accounts aren't switched on" | `public/config.js` is still empty, or you did not deploy after saving it. |
| "This way of signing in is switched off" | Part 1a: switch on Email/Password and Anonymous. |
| "Permission denied" when saving | The rules were not uploaded. Run `npm run deploy:free` (or `npm run deploy`). |
| "The multiplayer referee cannot be reached" | Plan B is active, or the region in `config.js` and `functions/settings.json` differ. |
| `firebase: command not found` | Close the terminal, open a new one, try again. |
| `Error: Failed to get Firebase project` | The project ID in `.firebaserc` is wrong, or `firebase login` used another Google account. |
| `must be on the Blaze plan` | Use plan B, or upgrade (part 4). |
| Old version still showing | Reload with Ctrl + F5. |
