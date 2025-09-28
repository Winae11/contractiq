# ContractIQ - AI-Powered Contract Risk Assessment

A modern web application for analyzing contract risks using AI and rule-based assessment.

## 🚀 Live Demo

**Deployed on Render:** [Your app will be available here after deployment]

## ✨ Features

- **Smart Contract Analysis**: Upload PDF, DOCX, or TXT contracts
- **Risk Assessment**: AI-powered risk scoring with visual indicators
- **Interactive Dashboard**: View all contracts and their risk summaries
- **Clause Testing**: Test individual clauses for risk assessment
- **Modern UI**: Beautiful, responsive design with enhanced hero section
- **Real-time Analysis**: Get results in minutes

## 🛠️ Technology Stack

- **Backend**: Flask (Python)
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Deployment**: Render (Free Tier)
- **Storage**: In-memory (Demo mode)

## 📦 Local Development

### Prerequisites
- Python 3.9+
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/winae11/contractiq.git
   cd contractiq
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Open in browser**
   ```
   http://localhost:5000
   ```

## 🌐 Deployment Instructions

### Deploy to Render (Free)

1. **Fork this repository** to your GitHub account

2. **Connect to Render**
   - Go to [render.com](https://render.com)
   - Sign up with your GitHub account
   - Click "New +" → "Web Service"
   - Connect your forked repository

3. **Configure deployment**
   - **Name**: `contractiq` (or your preferred name)
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python app.py`
   - **Plan**: Free

4. **Deploy**
   - Click "Create Web Service"
   - Wait for deployment (5-10 minutes)
   - Your app will be live at `https://your-app-name.onrender.com`

### Alternative: Deploy to Railway

1. **Connect to Railway**
   - Go to [railway.app](https://railway.app)
   - Sign up with GitHub
   - Click "Deploy from GitHub repo"
   - Select your forked repository

2. **Configure**
   - Railway will auto-detect Python
   - No additional configuration needed
   - Deploy automatically

### Alternative: Deploy to Heroku

1. **Install Heroku CLI**
2. **Login and create app**
   ```bash
   heroku login
   heroku create your-app-name
   ```

3. **Deploy**
   ```bash
   git push heroku main
   ```

## 📁 Project Structure

```
contractiq/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── render.yaml           # Render deployment config
├── runtime.txt           # Python version
├── README.md             # This file
├── .gitignore           # Git ignore rules
└── frontend/
    ├── templates/        # HTML templates
    │   ├── base.html
    │   ├── home.html
    │   ├── dashboard.html
    │   ├── upload.html
    │   ├── analysis.html
    │   ├── test.html
    │   └── settings.html
    └── static/          # CSS, JS, Images
        ├── css/
        │   └── main.css
        ├── js/
        │   └── main.js
        └── images/
            ├── logo.png
            └── image.png
```

## 🎯 Usage

1. **Upload Contract**: Go to Upload page and select a contract file
2. **Assess Risk**: Click "Assess Now" to analyze the contract
3. **View Results**: See detailed risk analysis with clause-by-clause breakdown
4. **Test Clauses**: Use the Test page to analyze individual clauses
5. **Dashboard**: Monitor all your contracts from the dashboard

## 🔧 Configuration

### Environment Variables (Optional)

- `PORT`: Server port (default: 5000)
- `FLASK_ENV`: Environment mode (production/development)

### Customization

- **Colors**: Edit `frontend/static/css/main.css`
- **Logo**: Replace `frontend/static/images/logo.png`
- **Content**: Modify templates in `frontend/templates/`

## 🚀 Features in Demo Mode

- ✅ File upload and text extraction
- ✅ Rule-based risk assessment
- ✅ Interactive dashboard
- ✅ Clause testing
- ✅ Modern responsive UI
- ✅ Real-time analysis

## 🔮 Future Enhancements

- Database integration (PostgreSQL/MongoDB)
- User authentication
- Advanced AI models
- Export to PDF/Word
- API documentation
- Multi-language support

## 📝 License

MIT License - feel free to use this project for personal or commercial purposes.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📞 Support

- **GitHub Issues**: [Report bugs or request features](https://github.com/winae11/contractiq/issues)
- **Email**: [Your email for support]

## 🎉 Acknowledgments

- Built with Flask and Bootstrap
- Icons by Font Awesome
- Deployed on Render

---

**Made with ❤️ by [Your Name]**