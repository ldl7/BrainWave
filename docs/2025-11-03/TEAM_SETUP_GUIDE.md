# 🚀 Team Setup Guide - Brain Wave AI Tutor

## Quick Start

### For New Team Members

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd 2025_capstone
   ```

2. **Get the API Key**
   - Ask a team lead for the OpenAI API key
   - It will be shared privately (Slack, email, or team wiki)
   - **Never share this key publicly or commit it to git**

3. **Configure Environment**
   ```bash
   # Copy the example file
   cp .env.example .env
   
   # Edit .env and replace the placeholder with the real key
   # On Windows: notepad .env
   # On Mac/Linux: nano .env
   ```
   
   Update this line:
   ```
   OPENAI_API_KEY=sk-your-openai-api-key-here
   ```

4. **Start the Application**
   ```bash
   # Make sure Docker is running
   docker compose up -d
   
   # Check if containers are healthy
   docker compose ps
   ```

5. **Access the Application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:5000

## 🔧 Troubleshooting

### "API Key not found" error
- Check that `.env` file exists in the project root
- Verify the `OPENAI_API_KEY` line is not commented out
- Restart Docker: `docker compose down && docker compose up -d`

### "Invalid API Key" error
- Make sure you have the correct key from the team
- Check for extra spaces or typos in the `.env` file
- Verify the key starts with `sk-proj-`

### Docker containers not starting
- Ensure Docker Desktop is running
- Check Docker logs: `docker compose logs`
- Try rebuilding: `docker compose build --no-cache`

## 📋 File Structure

```
2025_capstone/
├── .env                    # ⚠️ LOCAL ONLY - Never commit this
├── .env.example           # Template - safe to commit
├── docker-compose.yml     # Docker configuration
├── app.py                 # Backend Flask app
├── frontend/              # React frontend
└── ...
```

## 🔐 Security Reminders

1. **Never commit `.env`** - It's in `.gitignore` for a reason
2. **Never share the key publicly** - Only share with team members privately
3. **Rotate keys periodically** - Good security practice
4. **Don't hardcode keys** - Always use environment variables

## 🤝 Team Collaboration

### Sharing the API Key
- **Slack**: Send in a private team channel (not public)
- **Email**: Send to team members individually
- **Wiki**: Store in a private team documentation
- **1Password/LastPass**: Use a password manager if available

### If Key is Compromised
1. Immediately notify the team lead
2. Regenerate the key in OpenAI dashboard
3. Share the new key with all team members
4. Update everyone's `.env` files

## ✅ Verification

After setup, verify everything works:

```bash
# Test backend connectivity
curl http://localhost:5000/

# Test frontend
open http://localhost:3000

# Run tests
python test_ai_works.py
```

## 📞 Need Help?

- Check the main README.md
- Review API_KEY_SETUP_GUIDE.md for API-specific issues
- Ask a team lead if you're stuck

---

**Happy coding! 🎉**
