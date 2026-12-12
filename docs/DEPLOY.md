# Deploying the two apps (Streamlit Community Cloud, private)

Decision D4 (Dec 2, 2026): deploy privately, then share the links with the professor and team once the held-out run
was done. That run is done (Dec 10: official held-out score 100/105, answers frozen beforehand) and `main` holds everything, so **deploy from `main` now**.
Rehearse the demo on the live links and keep the local apps (`app/README.md`) as the backup on Dec 15.

**Who does it:** anyone on the team with **admin** rights on the GitHub repository. Streamlit Community Cloud deploys
only from a repo where your GitHub account is an admin; write access (being able to push) is not enough, and for a
private repo you also grant Streamlit private-repo access when you connect GitHub ([Streamlit docs][sc-docs]). Two
ways for Kira to do it:
- **Admin on the team repo (recommended):** Candis (the owner) opens GitHub → `candiswu/pharma-field-agent` →
  Settings → Collaborators and gives Kira the **Admin** role. The apps then redeploy automatically from the shared
  `main`, and GitHub tells the repo admins when Streamlit adds its read-only deploy key.
- **Your own fork:** fork the repo into your account and deploy from the fork. No permission needed, but the fork does
  not update by itself: sync it from GitHub ("Sync fork") after each change to `main`.

[sc-docs]: https://docs.streamlit.io/deploy/streamlit-community-cloud/get-started/connect-your-github-account

**The two apps:** **Rep Assistant** (front office, for reps) and **Field Insights Hub** (back office: brand insights,
field leadership, drug safety queue, AI operations, field data review; it was called "Command Center" before Dec 10;
the folder is still `app/command_center/`). They are two separate apps on purpose (professor, Nov 2026).

**Why it is safe and free:** everything the demo shows comes from saved results and synthetic data, so hosting costs $0
and needs **no API key**. **Never add `ANTHROPIC_API_KEY` to the cloud secrets**: a key on a shared demo link lets
anyone with the link spend money on model calls.

**One feature works only locally: "Log a call" (Rep Assistant).** Writing a new note calls the models (recommendation,
safety screen, tags). With no key in the cloud, the call fails safely: the note is saved, its result is
**Incomplete**, and the failed safety check goes to the drug safety queue as "needs a person", never as "no safety
concern". That is the right behaviour, but show the live note **on the local apps**, where the key is read from
`.env`. Two more cloud limits: each cloud app keeps its own copy of the demo CRM, so a note typed in the cloud Rep
Assistant **does not appear** in the cloud Hub; and that copy resets to the golden notes when the app restarts.

**Tested:** a fresh clone with a fresh environment built only from `requirements.txt` (Python 3.12) started both apps,
logged in, and opened every page without errors (Dec 2). Re-run the 5-minute check below after deploying.

## What only you can do (about 15 minutes)

You deploy **two apps** from the same repository. Do steps 1–5 once per app.

1. Go to **share.streamlit.io** and sign in with a **GitHub account that is an admin of the repo** (or owns the fork).
   Allow access to **private repositories** when GitHub asks (the repo is private).
2. Click **Create app** → deploy from **GitHub**, and fill in:

   | Field | Rep Assistant | Field Insights Hub |
   |---|---|---|
   | Repository | `candiswu/pharma-field-agent` (or your fork) | same |
   | Branch | `main` | `main` |
   | Main file path | `app/rep_assistant/Home.py` | `app/command_center/Home.py` |
   | App URL (pick a name) | e.g. `pfna-rep` | e.g. `pfna-insights-hub` |

3. Open **Advanced settings**: choose **Python 3.12**, and paste the **secrets** for that app (next section).
4. Click **Deploy** and wait a few minutes for the first build.
5. In the app's **Settings → Sharing**, make sure it is **not public**: only people you invite can view it. Add
   viewers by email (the professor, the team; the mentor if the team agrees). Screen and button names on the Streamlit site may differ slightly from these.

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

**Field Insights Hub** (demo-grade login with a plain-text password, which is why the app stays invite-only; the
secrets section keeps its old name `command_center`, which the code reads):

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

[command_center.users.review_demo]
password = "YOUR-NEW-PASSWORD"
role = "data_review"
```

Usernames are matched without capitals or spaces (`Admin_Demo ` works). Never add a `rep` role here: the Hub refuses it
by design (sales never sees safety or reviewer data).

## After deploying: 5-minute check

(Updated Dec 12 to the four-page Hub.)

- Rep Assistant: log in as `rep1` → the welcome tour, then Today says it covers the **18 doctors** on the call plan
  (Westchester); log in as `rep2` → none of rep1's doctors appear.
- Field Insights Hub: `admin_demo` sees **Overview, Brand insights, Field leadership and Safety queue**;
  `leader_demo` sees the first three, never the Safety queue; `safety_demo` sees the Safety queue (its Overview
  shows the safety tile only). Field leadership shows the red/green territory goal chart.
- Numbers on the pages match `docs/NUMBERS.md` (same code): Overview 97% NBRx goal attainment, revenue at risk
  $1.47M–$2.10M, access issues resolved 8 of 38; Safety queue 17 of 17 reached drug safety on time. If they differ,
  `main` has not redeployed yet.
- Every page ends with the footer "Demo environment with synthetic data. Kisqali® is a registered trademark of
  Novartis AG; this demo is independent of Novartis."

If a page errors, copy the message from **Manage app → logs** and send it to Claude.

## What to say about it (honest limits)

- Demo-grade logins (no single sign-on); fictional data only; no AI calls on the server (live notes come back
  Incomplete there, by design; show them locally).
- A real deployment would sit behind the company's sign-on, inside its CRM, with compliance review of notes and outputs.
