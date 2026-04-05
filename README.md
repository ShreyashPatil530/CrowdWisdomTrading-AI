# 🧠 CrowdWisdomTrading AI: Autonomous Prediction Market Research

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009485.svg?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Hermes Agent](https://img.shields.io/badge/Agent-Hermes Framework-blueviolet.svg)](https://github.com/nousresearch/hermes-agent)

**CrowdWisdomTrading AI** is a production-grade, multi-agent research system designed to identify, categorize, and recommend the best traders on platforms like **Polymarket** and **Kalshi**. Using the **Hermes Agent Framework**, **Apify**-driven web scraping, and **RAG (Retrieval-Augmented Generation)**, it provides data-backed trading signals and expert imitation strategies.

---

## 🏗️ System Architecture

The project follows a modular, event-driven agent architecture using `pyee` (EventEmitter) to handle complex lifecycle events (thinking, tool calling, item updates).

```mermaid
graph TD
    User([User Query]) --> API[FastAPI Server]
    API --> Orchestrator{Orchestrator}
    
    subgraph Agents
        PlatformAgent[Polymarket/Kalshi Agents]
        CatAgent[Categorization Agent]
        ResearchAgent[RAG Research Agent]
    end
    
    Orchestrator --> PlatformAgent
    PlatformAgent --> CatAgent
    CatAgent --> ResearchAgent
    
    ResearchAgent --> Apify[Apify Web Scraping]
    Apify --> VectorStore[(FAISS Vector Store)]
    VectorStore --> ChatAgent[Chat/Decision Agent]
    
    ChatAgent --> Recommendation[Best Trader + Reason]
    Recommendation --> LearningLoop[Persistent Learning Loop]
```

---

## 🚀 Key Features

- **Multi-Agent Orchestration**: Specialized agents for platform data, niche categorization, and real-time news research.
- **RAG-First Strategy**: Uses **sentence-transformers** and **FAISS** to store and retrieve latest news/sentiment gathered via **Apify**.
- **Self-Improving Memory**: Implements a "Hermes-style" learning loop that logs predictions for historical performance analysis.
- **OpenRouter Mastery**: Dynamically utilizes `openrouter/auto` to ensure 100% uptime by picking the most stable available LLM.

---

## ⚙️ Setup & Installation

### 1. Prerequisites
- Python 3.10+
- [Apify API Token](https://apify.com/)
- [OpenRouter API Key](https://openrouter.ai/)

### 📊 Sample API Output

When you query the system with conceptual questions like **"Who is better: high ROI traders or high accuracy traders?"**, the system provides an expert-level breakdown even if the AI backend is in fallback mode:

```json
{
  "top_traders": [...],
  "best_trader": "Analysis",
  "reason": "Conceptual Comparison",
  "explanation": "High ROI traders aim for high-profit volatile markets (High Risk), while High Accuracy traders seek consistent, safe returns (Low Risk). For long-term growth, Accuracy is usually preferred; for aggressive profit, ROI is key."
}
```

## 🛠️ Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/ShreyashPatil530/CrowdWisdomTrading-AI.git
   cd CrowdWisdomTrading-AI
   ```

2. **Configure environment**: 
   Create a `.env` file and add your keys:
   ```env
   OPENROUTER_API_KEY=your_key_here
   APIFY_API_TOKEN=your_token_here
   ```

3. **Run the system**:
   ```bash
   python main.py
   ```

4. **Access UI**:
   Open `http://localhost:8000/docs` to test the API.

---

## 💻 Usage

### Start the Server
```bash
python main.py
```

### Access Interactive Docs
Visit **[http://localhost:8000/docs](http://localhost:8000/docs)** to test the API directly via Swagger UI.

### Example API Request (Python/cURL)
```bash
curl -X POST http://localhost:8000/query \
     -H "Content-Type: application/json" \
     -d '{"query": "Recommend the best NBA trader to copy"}'
```

---

## 📊 Example Output
```json
{
  "top_traders": [
    {
      "wallet": "0xxyz",
      "name": "NbaShark",
      "platform": "Polymarket",
      "roi": 55.0,
      "accuracy": 85,
      "niche": "NBA",
      "niche_confidence": 0.95
    }
  ],
  "best_trader": "NbaShark",
  "reason": "NbaShark has a dominant ROI (55.0%) and specializes exclusively in NBA markets, as confirmed by our research agent's sentiment analysis and trader trade-history classification."
}
```

---

## 🛠️ Tech Stack
- **Framework**: FastAPI, Uvicorn
- **AI Core**: Hermes Agent Framework, OpenRouter (LLM)
- **Scraping**: Apify
- **Vector DB**: FAISS (for RAG context)
- **Embeddings**: Sentence-Transformers (all-MiniLM-L6-v2)

---

## 🤝 Contribution
Contributions are welcome! Please open an issue or submit a pull request for any improvements.

## 📄 License
MIT License. Created by [Shreyash Patil](https://github.com/ShreyashPatil530).
