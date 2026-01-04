# AI-Powered Payment Reporting Platform

An intelligent platform that transforms static Visa/Mastercard payment reports into interactive, insight-driven dashboards using Generative AI and RAG (Retrieval-Augmented Generation).

## 🚀 Features

- **AI Chatbot**: Natural language queries about payment data ("What's the decline rate for Visa?")
- **Dynamic Dashboard**: Real-time visualizations of authorization, settlement, and clearing metrics
- **Cross-Report Analysis**: Compare authorization vs settlement data for reconciliation
- **AI Insights**: Automated trend detection, anomaly alerts, and recommendations
- **Forecasting**: Time-series predictions for transaction volumes and fees
- **Multi-Format Support**: CSV, Excel report ingestion

## 📋 Prerequisites

- **Node.js** 18+ (for frontend)
- **Python** 3.9+ (for backend)
- **Google API Key** (for Gemini AI features)

## 🛠️ Setup Instructions

### 1. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file with your API key
echo "GOOGLE_API_KEY=your_api_key_here" > .env

# Start the backend server
uvicorn main:app --reload --port 8000
```

The backend will be available at `http://localhost:8000`. API docs at `http://localhost:8000/docs`.

### 2. Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

The frontend will be available at `http://localhost:3000`.

## 📊 Sample Data

The platform comes with sample payment reports in `data/reports/`:

- **authorization_report.csv**: Transaction authorization data with approvals/declines
- **settlement_report.csv**: Batch settlement data with fees
- **clearing_report.csv**: TC33-style clearing records

## 🔌 API Endpoints

### Chat
- `POST /api/chat/` - Send natural language queries
- `GET /api/chat/suggestions` - Get suggested questions
- `POST /api/chat/insights` - Generate AI insights

### Analytics
- `GET /api/analytics/overview` - Dashboard metrics
- `GET /api/analytics/trends` - Time-series data
- `GET /api/analytics/scheme-comparison` - Visa vs Mastercard
- `GET /api/analytics/forecast/volume` - Transaction forecast
- `GET /api/analytics/anomalies` - Anomaly detection

### Reports
- `GET /api/reports/list` - List available reports
- `POST /api/reports/upload` - Upload new reports
- `GET /api/reports/schema/{filename}` - Get report schema

## 🏗️ Architecture

```
┌─────────────────┐      ┌─────────────────┐
│   Next.js UI    │◄────►│  FastAPI Server │
│  (Dashboard,    │      │  (RAG Pipeline, │
│   Chat, Charts) │      │   Analytics)    │
└─────────────────┘      └────────┬────────┘
                                  │
                    ┌─────────────┴─────────────┐
                    │                           │
              ┌─────▼─────┐             ┌───────▼───────┐
              │ ChromaDB  │             │  Gemini LLM   │
              │ (Vectors) │             │ (Generation)  │
              └───────────┘             └───────────────┘
```

## 📝 Usage Examples

### Ask the AI Assistant
- "What is the overall authorization approval rate?"
- "Show me the top decline reasons"
- "Compare Visa vs Mastercard settlement amounts"
- "What merchants have the highest transaction volume?"

### Dashboard Features
- View real-time metrics for authorization, settlement, clearing
- Interactive charts with drill-down capabilities
- AI-generated insights panel with recommendations
- Anomaly detection alerts

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `GOOGLE_API_KEY` | Google Gemini API key | Yes (for AI features) |

## 📁 Project Structure

```
visa_hackathon/
├── backend/
│   ├── main.py              # FastAPI entry point
│   ├── requirements.txt     # Python dependencies
│   ├── services/
│   │   ├── rag_engine.py    # Document ingestion & retrieval
│   │   ├── llm_service.py   # Gemini integration
│   │   ├── analytics_service.py
│   │   └── forecast_service.py
│   └── routes/
│       ├── chat_routes.py
│       ├── analytics_routes.py
│       └── report_routes.py
├── frontend/
│   ├── app/
│   │   ├── page.tsx         # Main dashboard
│   │   ├── layout.tsx
│   │   └── globals.css
│   └── components/
│       ├── Dashboard.tsx    # Charts & metrics
│       ├── ChatInterface.tsx
│       ├── InsightsPanel.tsx
│       └── Sidebar.tsx
└── data/
    └── reports/             # Sample payment reports
```

## 🎯 Hackathon Challenge Coverage

| Requirement | Implementation |
|-------------|----------------|
| Report Discovery | Sample Visa/Mastercard-style reports included |
| AI Analysis Strategy | RAG with ChromaDB + Gemini LLM |
| Insights & Forecasting | Analytics service with trend/anomaly detection |
| Interactive Platform | Next.js dashboard with AI chatbot |

## 📜 License

Built for the Visa Hackathon 2026
