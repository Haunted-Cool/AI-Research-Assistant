# AI Research Assistant

A beautiful, modern web application that helps students get instant summaries, definitions, and examples for their academic questions using AI.

## 🚀 Features

### Core Features
- **📄 Smart Summaries**: Get concise, clear summaries of academic topics
- **🧠 Key Definitions**: Understand important terms with detailed definitions
- **💡 Examples & Problems**: Learn through practical examples and problems
- **🎯 Multiple Response Types**: 
  - Standard response with summary, definitions, and examples
  - "Explain Slower" for more detailed explanations
  - "Give Me a Quiz" for interactive learning

### UI/UX Features
- **🎨 Modern Design**: Beautiful gradient backgrounds and smooth animations
- **📱 Responsive**: Works perfectly on desktop, tablet, and mobile
- **⚡ Real-time**: Instant AI responses with loading animations
- **📚 History**: View and reuse your previous questions
- **🔔 Notifications**: User-friendly error and success messages

## 🛠️ Technology Stack

- **Backend**: Flask (Python)
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **AI**: OpenAI GPT-3.5-turbo API
- **Database**: SQLite (for question history)
- **Styling**: Modern CSS with gradients and animations

## 📦 Installation

### Prerequisites
- Python 3.7 or higher
- OpenAI API key

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ai-research-assistant
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   Create a `.env` file in the root directory:
   ```bash
   OPENAI_API_KEY=your_openai_api_key_here
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Open your browser**
   Navigate to `http://localhost:5000`

## 🔧 Configuration

### Environment Variables
- `OPENAI_API_KEY`: Your OpenAI API key (required)

### Database
The application automatically creates a SQLite database (`research_assistant.db`) to store question history.

## 🎯 Usage

### Asking Questions
1. Type your academic question in the text area
2. Click "Ask Question" or press Enter
3. Get instant AI-generated response with:
   - Summary of the topic
   - Key definitions
   - Examples and problems

### Additional Features
- **Explain Slower**: Get more detailed explanations (available after first question)
- **Give Me a Quiz**: Generate quiz questions on the topic
- **History**: Click on previous questions to reuse them
- **Responsive Design**: Works on all devices

### Example Questions
- "What is photosynthesis?"
- "Explain quantum mechanics"
- "How do neural networks work?"
- "What is the Pythagorean theorem?"
- "Explain the water cycle"

## 🏗️ Project Structure

```
ai-research-assistant/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── templates/
│   └── index.html        # Main HTML template
├── static/
│   ├── css/
│   │   └── style.css     # Modern CSS styles
│   └── js/
│       └── script.js     # Interactive JavaScript
└── research_assistant.db # SQLite database (auto-created)
```

## 🎨 Design Features

### Visual Design
- **Gradient Backgrounds**: Beautiful purple-blue gradients
- **Glass Morphism**: Semi-transparent cards with blur effects
- **Smooth Animations**: Hover effects and transitions
- **Modern Typography**: Inter font family
- **Icon Integration**: Font Awesome icons throughout

### User Experience
- **Loading States**: Animated spinner during AI processing
- **Error Handling**: User-friendly error messages
- **Keyboard Shortcuts**: Enter to submit questions
- **Auto-focus**: Input field focused on page load
- **Responsive Layout**: Adapts to all screen sizes

## 🔒 Security & Privacy

- API keys stored in environment variables
- No sensitive data logged
- SQLite database for local storage only
- HTTPS recommended for production

## 🚀 Deployment

### Local Development
```bash
python app.py
```

### Production Deployment
1. Set up a production WSGI server (Gunicorn, uWSGI)
2. Configure environment variables
3. Set up reverse proxy (Nginx)
4. Enable HTTPS

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📝 License

This project is open source and available under the MIT License.

## 🆘 Support

If you encounter any issues:
1. Check that your OpenAI API key is valid
2. Ensure all dependencies are installed
3. Check the console for error messages
4. Verify your internet connection

## 🎓 Educational Use

This application is perfect for:
- Students studying various subjects
- Teachers creating lesson materials
- Self-learners exploring new topics
- Anyone seeking quick academic explanations

---

**Built with ❤️ for education and learning** 