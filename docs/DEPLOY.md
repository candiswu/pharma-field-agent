# Deploying the two apps (Streamlit Community Cloud, private)

Decision D4 (Dec 2, 2026): deploy **privately this week** to catch problems early; **share** the links with the
professor and team around **Dec 10**, after the held-out run and the South notes. Rehearse the demo on the live links;
keep the local apps (`app/README.md`) as backup on Dec 15.

**Why it is safe and free:** both apps only read saved results and synthetic data. They make **no model calls**, need
**no API key**, and cost $0 to host. Never add `ANTHROPIC_API_KEY` to the cloud secrets.

**Tested:** a fresh clone with a fresh environment built only from `requirements.txt` (Python 3.12) started both apps,
logged in, and opened every page without errors (Dec 2).

## What only you can do (about 15 minutes)

You deploy **two apps** from the same repository. Do steps 1–5 once per app.

1. Go to **share.streamlit.io** and sign in with the **GitHub account that owns `candiswu/pharma-field-agent`**.
   Allow access to **private repositories** when GitHub asks (the repo is private).
2. Click **Create app** → deploy from **GitHub**, and fill in:

   | Field | Rep Assistant | Command Center |
   |---|---|---|
   | Repository | `candiswu/pharma-field-agent` | same |
   | Branch | `main` | `main` |
   | Main file path | `app/rep_assistant/Home.py` | `app/command_center/Home.py` |
   | App URL (pick a name) | e.g. `pfna-rep` | e.g. `pfna-command-center` |

3. Open **Advanced settings**: choose **Python 3.12**, and paste the **secrets** for that app (next section).
4. Click **Deploy** and wait a few minutes for the first build.
5. In the app's **Settings → Sharing**, make sure it is **not public**: only people you invite can view it. Add
   viewers by email later (Dec 10). Screen and button names on the Streamlit site may differ slightly from these.

The apps **redeploy automatically** when `main` changes, so new results appear without redeploying.

## Secrets (new passwords, never the `change-me` demo ones)

Pick your own passwords. Don't put them in git, chat or slides; share them with viewers privately.

**Rep Assistant**: stores a SHA-256 hash, not the password. Make a hash on your Mac:

```bash
printf 'YOUR-NEW-PASSWORD' | shasum -a 256
```

Paste the long hex value (without the trailing ` -`):

```toml
[rep_users.rep1]
rep_id = "R01"
display_name = "Demo Rep 1"
password_sha256 = "PASTE-HASH-HERE"

[rep_users.rep2]
rep_id = "R02"
display_name = "Demo Rep 2"
password_sha256 = "PASTE-HASH-HERE"

[rep_users.rep3]
rep_id = "R03"
display_name = "Demo Rep 3 (South)"
password_sha256 = "PASTE-HASH-HERE"
```

**Command Center** (demo-grade login with a plain-text password, which is why the app stays invite-only):

```toml
[command_center.users.admin_demo]
password = "YOUR-NEW-PASSWORD"
role = "admin"

[command_center.users.brand_demo]
password = "YOUR-NEW-PASSWORD"
role = "brand"

[command_center.users.leader_demo]
password = "YOUR-NEW-PASSWORD"
role = "field_leadership"

[command_center.users.safety_demo]
password = "YOUR-NEW-PASSWORD"
role = "drug_safety"

[command_center.users.ops_demo]
password = "YOUR-NEW-PASSWORD"
role = "ai_ops"
```

Never add a `rep` role here: the Command Center refuses it by design.

## After deploying: 5-minute check

- Rep Assistant: log in as `rep1` → Today shows Dr. Martin Kowalski with a **red safety banner**; log in as
  `rep2` → none of rep1's doctors appear.
- Command Center: `admin_demo` sees the Overview and all 8 pages; `brand_demo` sees the Overview, Brand insights
  and About (neither the Safety queue nor Data lineage is listed for that role).
- Every page ends with the footer "Student prototype. Fictional HCPs, practices and data. Not affiliated with or endorsed
  by Novartis."

If a page errors, copy the message from **Manage app → logs** and send it to Claude.

## What to say about it (honest limits)

- Demo-grade logins (no single sign-on); fictional data only; read-only (no AI calls on the server).
- A real deployment would sit behind the company's sign-on, inside its CRM, with compliance review of notes and outputs.
