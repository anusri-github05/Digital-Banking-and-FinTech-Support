    # Digital Banking and FinTech Support AI Agent

An AI-powered customer support assistant for digital banking and fintech services built using **Streamlit**, **OpenRouter LLM**, and a **local FAQ knowledge base**.

The application answers customer banking queries through an intelligent AI agent that can use a knowledge base for accurate responses while maintaining a natural conversational experience.

---

## Features

-  AI-powered banking customer support
-  Local FAQ knowledge base using RapidFuzz
-  Conversational chat interface
-  Context-aware conversations
-  Voice input using browser speech recognition
-  Text-to-speech for AI responses
-  Modern fintech-inspired Streamlit UI
-  Automatic fallback to local knowledge base if the LLM is unavailable

---

##  Technologies Used

- Python
- Streamlit
- OpenRouter API
- RapidFuzz
- Requests
- python-dotenv

---

## Project Structure

```
Digital-Banking-and-FinTech-Support/
│
├── knowledge/
│   └── faq.json
│
├── streamlit_app.py
├── main.py
├── tools.py
├── prompts.py
├── memory.py
├── requirements.txt
├── README.md
└── .env
```

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-username/Digital-Banking-and-FinTech-Support.git
```

### 2. Navigate into the project

```bash
cd Digital-Banking-and-FinTech-Support
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create a `.env` file

```env
OPENROUTER_API_KEY=your_openrouter_api_key
```

---

## Run the Application

```bash
streamlit run streamlit_app.py
```

The application will open automatically in your browser.

---

## Knowledge Base

The chatbot retrieves banking information from:

```
knowledge/faq.json
```

Each FAQ entry follows the format:

```json
[
    {
        "question": "How do I reset my password?",
        "answer": "You can reset your password by selecting 'Forgot Password' on the login page."
    }
]
```

---

## How It Works

1. User submits a banking query.
2. The AI agent sends the request to the OpenRouter LLM.
3. The LLM can invoke the `get_answer` tool.
4. The tool searches the local FAQ knowledge base using RapidFuzz.
5. The best matching answer is returned.
6. If the LLM is unavailable, the application automatically falls back to the local knowledge base.

---

## Dependencies

- streamlit
- requests
- python-dotenv
- rapidfuzz

Install all dependencies using:

```bash
pip install -r requirements.txt
```

---

## Environment Variables

Create a `.env` file in the project root.

```env
OPENROUTER_API_KEY=your_api_key_here
```

Never upload your `.env` file to GitHub.

---

## 📸 Screenshots

You can add screenshots of the application here.

Example:

```
screenshots/
    home.png
    chat.png
```

---

## Author

**Anusri J R**

---

## License

This project is developed for educational and learning purposes.
