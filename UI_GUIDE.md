# Dual-LLM Q&A Agents - Web UI

## ✅ UI Successfully Created!

Your web interface is now live at: **http://127.0.0.1:8000/**

---

## 🎨 What's Included:

### Frontend Files:
- **static/index.html** - Main UI page
- **static/style.css** - Beautiful gradient design with responsive layout
- **static/app.js** - JavaScript for API integration

### Features:
- ✨ Modern, responsive UI with gradient background
- 📝 Form to input subject, number of pairs, and difficulty
- 🔄 Real-time loading indicators
- 📊 Beautiful display of generated Q&A pairs
- 💾 Download results as JSON
- ❌ Error handling and validation
- 🎯 CORS enabled for API requests

---

## 🚀 How to Use:

### 1. Access the UI
Open your browser to: **http://127.0.0.1:8000/**

### 2. Enter Details
- **Subject**: e.g., "Python programming", "Machine Learning", "Data Science"
- **Number of Pairs**: 1-50 (default: 3)
- **Difficulty**: Easy, Medium, or Hard

### 3. Generate
Click "Generate Q&A Pairs" and wait a few seconds

### 4. View Results
- See beautifully formatted Q&A pairs
- Each pair numbered and color-coded
- Questions marked with ❓ icon

### 5. Download (Optional)
Click "Download Results as JSON" to save the output

---

## 🧪 Test Examples:

### Example 1: Python Basics
- Subject: "Python programming"
- Pairs: 3
- Difficulty: Easy

### Example 2: Advanced Topics
- Subject: "Machine Learning algorithms"
- Pairs: 5
- Difficulty: Hard

### Example 3: Web Development
- Subject: "React and JavaScript"
- Pairs: 4
- Difficulty: Medium

---

## 📂 Project Structure:

```
dual-llm-qa-agents/
├── static/              # Frontend files
│   ├── index.html      # Main UI
│   ├── style.css       # Styling
│   └── app.js          # JavaScript logic
├── src/
│   ├── main.py         # FastAPI (now serves UI)
│   ├── agents.py       # LLM agents
│   ├── config.py       # Configuration
│   └── schemas.py      # Data models
├── .env                # API keys
└── main.py             # Entry point
```

---

## 🎯 Updated Backend Features:

### src/main.py Changes:
1. ✅ Added StaticFiles support
2. ✅ Added CORS middleware
3. ✅ Root endpoint (`/`) now serves the UI
4. ✅ API endpoints still work at `/run-session`

### API Endpoints:
- **GET /**  → Web UI (index.html)
- **GET /docs** → Swagger API documentation
- **POST /run-session** → Generate Q&A pairs (used by UI)

---

## 💡 Tips:

1. **Longer Generation**: More pairs = more time (3-5 seconds per pair)
2. **Error Messages**: Clear error messages shown in red box
3. **Responsive**: Works on desktop, tablet, and mobile
4. **Download**: Save results for documentation/testing
5. **Reload**: Server auto-reloads when you edit code

---

## 🔧 Technical Details:

### CORS Configuration:
```python
allow_origins=["*"]  # Allows all origins
```
For production, restrict to specific domains.

### Static Files:
```python
app.mount("/static", StaticFiles(directory="static"), name="static")
```

### JavaScript API Calls:
```javascript
fetch('http://127.0.0.1:8000/run-session', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
})
```

---

## 🎊 Success!

Your Dual-LLM Q&A Agents now has a **beautiful, functional web interface**!

**Access it now:** http://127.0.0.1:8000/
