# 🤖 Multi-Agent Research Assistant

An AI-powered research assistant built using **Python, LangChain, Google Gemini, and Streamlit**. The application uses multiple specialized AI agents to search the web, extract relevant information, generate detailed research reports, and evaluate the final output.

## 🚀 Features

- **AI Search Agent:** Searches the web for recent, relevant, and reliable information using Tavily.
- **Reader Agent:** Scrapes relevant web pages to gather detailed research content.
- **Writer Agent:** Generates structured and professional research reports using Google Gemini.
- **Critic Agent:** Reviews the generated report, evaluates its quality, and provides constructive feedback.
- **Interactive UI:** User-friendly interface built with Streamlit.
- **Automated Workflow:** Coordinates multiple AI agents through a research pipeline.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Streamlit | Web application interface |
| LangChain | Agent orchestration |
| Google Gemini | Large Language Model |
| Tavily | Web search |
| BeautifulSoup | Web scraping |
| Requests | HTTP requests |
| Python-dotenv | Environment variable management |

## 🏗️ Project Architecture

The application follows a multi-agent workflow:

1. **Search Agent:** Finds relevant web resources based on the user's research topic.
2. **Reader Agent:** Selects relevant URLs and extracts detailed content.
3. **Writer Agent:** Combines search results and extracted content to generate a research report.
4. **Critic Agent:** Evaluates the report and provides a score, strengths, and improvement suggestions.

## 📂 Project Structure

```text
Multi-Agent-Research-Assistant/
│
├── agents.py
├── tools.py
├── pipeline.py
├── app.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Multi-Agent-Research-Assistant
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it:

**Windows:**
```bash
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Keys

Create a `.env` file in the project root directory:

```env
GOOGLE_API_KEY=your_gemini_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Get your API keys:

- Google Gemini: https://aistudio.google.com/apikey
- Tavily: https://tavily.com/

### 5. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

## ☁️ Streamlit Cloud Deployment

1. Upload your project to GitHub.
2. Visit https://share.streamlit.io/
3. Connect your GitHub repository.
4. Select `app.py` as the main application file.
5. Open **App Settings → Secrets**.
6. Add your API keys:

```toml
GOOGLE_API_KEY = "your_gemini_api_key"
TAVILY_API_KEY = "your_tavily_api_key"
```

7. Deploy your application.

**Important:** Never upload your `.env` file or expose API keys in your public GitHub repository. Add `.env` and `.venv/` to `.gitignore`.

## 🎯 How to Use

1. Open the Multi-Agent Research Assistant.
2. Enter your desired research topic.
3. Start the research process.
4. The Search Agent gathers relevant information.
5. The Reader Agent extracts detailed content.
6. The Writer Agent generates a structured report.
7. The Critic Agent evaluates the report.
8. Review your final research report and feedback.

## 🔮 Future Improvements

- Export research reports as PDF.
- Add research history and session management.
- Support multiple research sources.
- Improve source verification and citation handling.
- Add downloadable reports.
- Enhance the user interface with custom CSS and JavaScript.

## 👨‍💻 Author

**Nikhil Singh**

Computer Engineering Student | Python | Generative AI | Machine Learning | LangChain | RAG

GitHub: https://github.com/NikSingh-Code

---

⭐ If you find this project useful, consider giving the repository a star!
