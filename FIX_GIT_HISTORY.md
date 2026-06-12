# Fix Git History - Remove API Key

## The Problem
Your API key is in the git commit history. Even though we removed it from files, it's still in old commits, so GitHub blocks the push.

## Solution: Clean Start (Easiest Method)

### Step 1: Revoke the Old API Key IMMEDIATELY
1. Go to https://console.groq.com/keys
2. Find and DELETE the exposed key
3. Create a NEW API key
4. Update your `backend/.env` file with the new key

### Step 2: Delete and Recreate GitHub Repository
This is the cleanest solution:

1. **Go to GitHub**: https://github.com/ritujam04/Email_Ingest
2. **Click "Settings"** (at the top)
3. **Scroll to bottom** → Click "Delete this repository"
4. **Type the repo name** to confirm
5. **Click "I understand, delete this repository"**

### Step 3: Create Fresh Repository

```bash
# Delete the .git folder to remove all history
cd /d/Self_Learn/Placement/Companies_Project/SenAI
rm -rf .git

# Initialize a fresh repository
git init
git add .
git commit -m "Initial commit: SenAI Email Intelligence Platform"

# Create new GitHub repo (on GitHub website):
# - Go to https://github.com/new
# - Name: Email_Ingest
# - Make it Public or Private
# - DO NOT initialize with README (we already have one)
# - Click "Create repository"

# Link to new GitHub repo
git remote add origin https://github.com/ritujam04/Email_Ingest.git
git branch -M main
git push -u origin main
```

### Step 4: Verify Success

```bash
# Should push without errors
git push -u origin main
```

---

## Alternative: Use BFG Repo-Cleaner (Advanced)

If you want to keep your commit history:

```bash
# Download BFG Repo-Cleaner
# https://rtyley.github.io/bfg-repo-cleaner/

# Create a file with the API key (the exposed one)
echo "YOUR_EXPOSED_KEY_HERE" > secrets.txt

# Clone the repo as a mirror
cd ..
git clone --mirror https://github.com/ritujam04/Email_Ingest.git

# Run BFG to remove the secret
java -jar bfg.jar --replace-text secrets.txt Email_Ingest.git

# Push the cleaned history
cd Email_Ingest.git
git reflog expire --expire=now --all && git gc --prune=now --aggressive
git push --force

# Delete the mirror clone
cd ..
rm -rf Email_Ingest.git secrets.txt
```

---

## Quick Commands (Copy-Paste)

### For Windows Git Bash:

```bash
# Navigate to project
cd /d/Self_Learn/Placement/Companies_Project/SenAI

# Remove git history
rm -rf .git

# Start fresh
git init
git add .
git commit -m "Initial commit: SenAI Email Intelligence Platform"

# After creating new GitHub repo, run:
git remote add origin https://github.com/ritujam04/Email_Ingest.git
git branch -M main
git push -u origin main
```

### For Windows PowerShell:

```powershell
# Navigate to project
cd D:\Self_Learn\Placement\Companies_Project\SenAI

# Remove git history
Remove-Item -Recurse -Force .git

# Start fresh
git init
git add .
git commit -m "Initial commit: SenAI Email Intelligence Platform"

# After creating new GitHub repo, run:
git remote add origin https://github.com/ritujam04/Email_Ingest.git
git branch -M main
git push -u origin main
```

---

## Important Notes

✅ **DO THIS FIRST**: Revoke the old API key on Groq console!
✅ **VERIFY**: Make sure `backend/.env` is in `.gitignore` (it is)
✅ **CHECK**: Before pushing, run `git diff --staged` to verify no secrets

❌ **NEVER** commit API keys again!

---

## After Success

1. Your repository will be clean
2. No API keys in history
3. You can push without issues
4. Your team can clone safely

## Still Having Issues?

If you still get blocked:
1. Check that you've revoked the old key
2. Make sure you're not committing `backend/.env`
3. Run: `git diff --staged | grep "gsk_"`
4. If it finds anything, DO NOT commit!
