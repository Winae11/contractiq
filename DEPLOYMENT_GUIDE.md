# 🚀 ContractIQ Deployment Guide

## Quick Deploy to Render (Recommended - FREE)

### Step 1: Prepare Your GitHub Repository

1. **Create a new repository on GitHub**
   - Go to https://github.com/winae11
   - Click "New repository"
   - Name it: `contractiq`
   - Make it public
   - Don't initialize with README (we have one)

2. **Push your code to GitHub**
   ```bash
   # Navigate to your project folder
   cd "c:\Users\vinay.jadhav\Desktop\Final contractiq\compare"
   
   # Initialize git (if not already done)
   git init
   
   # Add all files
   git add .
   
   # Commit
   git commit -m "Initial commit - ContractIQ deployment ready"
   
   # Add remote origin (replace with your actual repo URL)
   git remote add origin https://github.com/winae11/contractiq.git
   
   # Push to GitHub
   git push -u origin main
   ```

### Step 2: Deploy on Render

1. **Go to Render**
   - Visit https://render.com
   - Sign up with your GitHub account

2. **Create Web Service**
   - Click "New +" → "Web Service"
   - Connect your GitHub account
   - Select the `contractiq` repository

3. **Configure Deployment**
   - **Name**: `contractiq` (or your preferred name)
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python app.py`
   - **Plan**: Free

4. **Deploy**
   - Click "Create Web Service"
   - Wait 5-10 minutes for deployment
   - Your app will be live at: `https://contractiq-xxxx.onrender.com`

## Alternative: Railway (Also FREE)

1. **Go to Railway**
   - Visit https://railway.app
   - Sign up with GitHub

2. **Deploy**
   - Click "Deploy from GitHub repo"
   - Select your `contractiq` repository
   - Railway auto-detects Python and deploys
   - Live at: `https://contractiq-production-xxxx.up.railway.app`

## Alternative: Heroku (FREE tier discontinued, but still works)

1. **Install Heroku CLI**
   - Download from https://devcenter.heroku.com/articles/heroku-cli

2. **Deploy**
   ```bash
   heroku login
   heroku create your-app-name
   git push heroku main
   ```

## 🎯 What's Included in Deployment

✅ **Simplified Flask App** - No heavy ML dependencies
✅ **All Frontend Files** - Enhanced UI with modern design
✅ **In-Memory Storage** - Demo mode (no database needed)
✅ **File Upload** - PDF, DOCX, TXT support
✅ **Risk Assessment** - Rule-based analysis
✅ **Responsive Design** - Works on all devices
✅ **Production Ready** - Optimized for deployment

## 🔧 Post-Deployment

### Test Your Deployment

1. **Visit your live URL**
2. **Upload a test contract**
3. **Run risk assessment**
4. **Check all pages work**

### Custom Domain (Optional)

1. **In Render Dashboard**
   - Go to your service
   - Click "Settings" → "Custom Domains"
   - Add your domain

### Environment Variables (If needed)

1. **In Render Dashboard**
   - Go to "Environment"
   - Add variables like:
     - `FLASK_ENV=production`
     - `SECRET_KEY=your-secret-key`

## 📊 Features Available in Deployed Version

- ✅ **File Upload & Processing**
- ✅ **Contract Risk Assessment**
- ✅ **Interactive Dashboard**
- ✅ **Clause Testing**
- ✅ **Modern UI with Enhanced Hero Section**
- ✅ **Responsive Design**
- ✅ **Real-time Analysis**

## 🔮 Future Upgrades (Optional)

### Add Database (PostgreSQL)
```bash
# In Render, add PostgreSQL addon
# Update app.py to use database instead of in-memory storage
```

### Add User Authentication
```bash
# Add Flask-Login
# Create user registration/login pages
```

### Add Advanced AI
```bash
# Integrate with OpenAI API
# Add more sophisticated risk models
```

## 🆘 Troubleshooting

### Build Fails
- Check `requirements.txt` has correct dependencies
- Ensure Python version is 3.9+

### App Won't Start
- Check `app.py` has correct port configuration
- Verify all template files exist

### Upload Issues
- Check file size limits
- Ensure upload folder permissions

## 📞 Support

If you need help:
1. Check the logs in Render dashboard
2. Verify all files are in GitHub
3. Test locally first: `python app.py`

## 🎉 Success!

Once deployed, your ContractIQ app will be live and accessible worldwide!

**Share your live URL:**
- `https://your-app-name.onrender.com`
- `https://your-app-name.up.railway.app`

---

**Deployment completed! 🚀**