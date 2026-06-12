# Security Guide

## ⚠️ IMPORTANT: API Key Exposure

Your GROQ API key was previously exposed in the repository. GitHub detected this and blocked the push.

## What Happened

The API key `gsk_************************************` (redacted) was found in:
- `.env.example`
- `docker-compose.yml`
- `GROQ_CHANGES_SUMMARY.md`
- `QUICKSTART_GROQ.md`
- `README_GROQ.md`
- `START_HERE.md`

## What We Did

1. ✅ Removed the API key from all files
2. ✅ Updated `.env.example` with placeholder text
3. ✅ Modified `docker-compose.yml` to use environment variables
4. ✅ Updated all documentation files
5. ✅ Enhanced `.gitignore` to prevent future exposures

## What You Need to Do

### 1. Revoke the Exposed API Key

**CRITICAL:** The exposed API key is now public and must be revoked immediately!

1. Go to https://console.groq.com/keys
2. Find and revoke the exposed key (check your email from GitHub for the full key)
3. Click "Revoke" or "Delete"
4. Generate a new API key

### 2. Update Your Local .env File

Update `backend/.env` with your new API key:

```env
GROQ_API_KEY=your_new_api_key_here
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/senai_crm
REDIS_URL=redis://localhost:6379/0
```

### 3. Remove Git History (Optional but Recommended)

The API key is still in your git history. To completely remove it:

```bash
# Install git filter-repo (if not already installed)
pip install git-filter-repo

# Backup your repository first!
cd ..
cp -r SenAI SenAI-backup

# Remove the API key from all history
cd SenAI
git filter-repo --replace-text <(echo 'gsk_************************************==>REMOVED_API_KEY')

# Force push (WARNING: This rewrites history!)
git push origin --force --all
```

**Alternative (Simpler):** Just revoke the old key and use a new one. Anyone who cloned the repo can still see the old key in history, but it won't work if revoked.

### 4. Push Your Changes

```bash
# Stage the cleaned files
git add .

# Commit the security fix
git commit -m "security: Remove exposed API keys and update configuration"

# Push to GitHub
git push origin main
```

## Best Practices Going Forward

### ✅ DO:

1. **Always use `.env` files** for sensitive data
2. **Never commit `.env` files** to git
3. **Use `.env.example`** with placeholder values
4. **Use environment variables** in Docker Compose: `${GROQ_API_KEY}`
5. **Rotate API keys** regularly
6. **Check commits** before pushing: `git diff --staged`
7. **Use GitHub Secrets** for CI/CD workflows

### ❌ DON'T:

1. **Never hardcode API keys** in source code
2. **Never commit `.env` files** to the repository
3. **Never share API keys** in documentation
4. **Never push without reviewing** your changes first
5. **Never ignore security warnings** from GitHub

## Environment Variable Management

### Local Development

```bash
# Copy the example file
cp .env.example backend/.env

# Edit with your actual values
nano backend/.env
```

### Docker Development

```bash
# Set environment variable before running docker-compose
export GROQ_API_KEY="your_actual_key_here"

# Or create a .env file in the project root
echo "GROQ_API_KEY=your_actual_key_here" > .env

# Docker Compose will automatically load it
docker-compose up
```

### Production Deployment

Use your hosting platform's environment variable management:

- **Heroku:** `heroku config:set GROQ_API_KEY=xxx`
- **AWS:** Use AWS Secrets Manager or Parameter Store
- **Azure:** Use Azure Key Vault
- **Vercel/Netlify:** Use their environment variable UI
- **Docker:** Pass via `-e` flag or `--env-file`

## Checking for Secrets Before Commit

### Pre-commit Hook (Recommended)

Install `detect-secrets`:

```bash
pip install detect-secrets

# Create a baseline
detect-secrets scan > .secrets.baseline

# Add pre-commit hook
cat > .git/hooks/pre-commit << 'EOF'
#!/bin/bash
detect-secrets-hook --baseline .secrets.baseline $(git diff --staged --name-only)
EOF

chmod +x .git/hooks/pre-commit
```

### Manual Check

Before committing, run:

```bash
# Check for secrets in staged files
git diff --staged | grep -i "api_key\|secret\|password\|token"

# Check for the specific key pattern
git diff --staged | grep "gsk_"
```

## GitHub Secret Scanning

GitHub automatically scans for exposed secrets. If detected:

1. GitHub will send you an email alert
2. The push will be blocked (as you experienced)
3. You must remove the secret before pushing

To bypass (NOT RECOMMENDED):
```bash
# Only if you're 100% sure it's a false positive
git push --no-verify
```

## Recovery Checklist

- [x] Remove API key from all source files
- [x] Update `.env.example` with placeholders
- [x] Update `docker-compose.yml` to use env vars
- [x] Update all documentation files
- [x] Verify `.gitignore` includes `.env`
- [ ] **Revoke the exposed API key on Groq console**
- [ ] Generate a new API key
- [ ] Update local `.env` file with new key
- [ ] Test the application with new key
- [ ] Commit and push the cleaned files
- [ ] (Optional) Clean git history with `git filter-repo`

## Support

If you need help with any of these steps, refer to:
- [GitHub Secret Scanning Docs](https://docs.github.com/en/code-security/secret-scanning)
- [Groq API Key Management](https://console.groq.com/keys)
- [Git Filter-Repo Guide](https://github.com/newren/git-filter-repo)

---

**Remember:** Security is not optional. Always protect your API keys and credentials!
