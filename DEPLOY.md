# Deploying Mectro Support Desk Live (Railway)

This makes your app permanently available at a public URL — no need to keep
your laptop or `uvicorn`/`ngrok` running. Railway hosts both the FastAPI app
and a MySQL database together, and has a free tier that's enough for a demo.

## 1. Push the project to GitHub

1. Create a new **empty** repository on [github.com/new](https://github.com/new)
   (don't add a README/gitignore there — you already have one).
2. In your project folder:
   ```powershell
   git init
   git add .
   git commit -m "Mectro AI Customer Support System"
   git branch -M main
   git remote add origin https://github.com/<your-username>/<repo-name>.git
   git push -u origin main
   ```
   `.env` will NOT be pushed (it's in `.gitignore`) — that's intentional,
   secrets never go to GitHub.

## 2. Create a Railway project

1. Go to [railway.app](https://railway.app) and sign up/log in with GitHub.
2. Click **New Project → Deploy from GitHub repo**.
3. Select the repo you just pushed.
4. Railway auto-detects Python (via `requirements.txt` and `Procfile`) and
   starts building. Don't worry if the first deploy fails — it needs the
   database and environment variables first (next steps).

## 3. Add a MySQL database

1. In the same Railway project, click **New → Database → Add MySQL**.
2. Once it's created, click into the MySQL service → **Variables** tab and
   note the connection details (`MYSQLHOST`, `MYSQLPORT`, `MYSQLUSER`,
   `MYSQLPASSWORD`, `MYSQLDATABASE`) — Railway generates these for you.

## 4. Load the schema into Railway's MySQL

1. In the MySQL service, open the **Data** tab (or use the **Connect**
   command Railway shows you, which gives a `mysql` CLI command with
   the host/port/user/password already filled in).
2. Run that command from your own terminal, then paste in the contents of
   `database/schema.sql` (or pipe the file in), same as you did locally.

## 5. Set environment variables on the web service

Click into your **app service** (not the MySQL one) → **Variables** tab →
add these, using the MySQL values from step 3:

```
GOOGLE_API_KEY=<your Gemini key>
GOOGLE_MODEL=gemini-flash-lite-latest
MYSQL_HOST=<MYSQLHOST from Railway>
MYSQL_PORT=<MYSQLPORT from Railway>
MYSQL_USER=<MYSQLUSER from Railway>
MYSQL_PASSWORD=<MYSQLPASSWORD from Railway>
MYSQL_DATABASE=<MYSQLDATABASE from Railway>
```

Railway redeploys automatically whenever you save variables or push new code.

## 6. Get your live URL

Once the deploy succeeds, go to the app service → **Settings → Networking**
→ **Generate Domain**. Railway gives you a permanent URL like:

```
https://mectro-support-production.up.railway.app
```

Share that with your client — it works even when your laptop is off.

## Notes

- Free tier has a monthly usage credit; a small demo app like this comfortably
  fits within it. Railway will warn you if you're close to the limit.
- Every `git push` to `main` auto-redeploys the live app.
- If something breaks, check the **Deployments → View Logs** tab in Railway —
  it shows the same kind of output you saw in your local terminal.
