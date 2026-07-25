PullPilot AI -- AI-Powered GitHub Pull Request Reviewer



📌 Overview

PullPilot AI is an AI-powered GitHub Pull Request review platform thatanalyzes public GitHub Pull Requests using Google Gemini AI. It fetcheschanged files through the GitHub REST API, generates an intelligent codereview, stores review history in MongoDB Atlas, exports reports as PDF,and can post AI-generated reviews directly to GitHub Pull Requests.

✨ Features

AI-powered Pull Request review

Analyze public GitHub PR URLs

GitHub REST API integration

File-wise code review

PR Quality Score

Risk Level (Low / Medium / High)

Bug and Code Smell Detection

Maintainability & Performance Suggestions

Improvement Recommendations

Missing Test Case Suggestions

Positive Highlights

MongoDB Review History

PDF Report Download

Post Review to GitHub

Responsive UI

FastAPI AI Microservice

🛠 Tech Stack

Frontend

React.js

Vite

Tailwind CSS

Axios

React Hot Toast

Lucide React

jsPDF

Backend

Node.js

Express.js

MongoDB Atlas

Mongoose

GitHub REST API

dotenv

CORS

AI Service

FastAPI

Python

Uvicorn

Google Gemini API

google-genai

🌐 Live Demo

Frontend

https://pull-pilot-ai-ashen.vercel.app

Backend

https://pullpilot-ai-tizq.onrender.com

AI Service

https://pullpilot-ai-1.onrender.com

📂 Project Structure

PullPilot-AI/
│
├── client/
├── server/
├── ai-service/
├── README.md
└── .gitignore

⚙️ Installation

Clone Repository

git clone https://github.com/chinkikasana19-bit/PullPilot-AI.git
cd PullPilot-AI

Backend

cd server
npm install
npm run dev

Create .env

PORT=5000
MONGO_URI=your_mongodb_connection_string
GITHUB_TOKEN=your_github_token
AI_SERVICE_URL=https://pullpilot-ai-1.onrender.com

AI Service

cd ai-service
python -m venv venv
pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000

Create .env

GEMINI_API_KEY=your_api_key
MODEL_NAME=gemini-2.5-flash

Frontend

cd client
npm install
npm run dev

Create .env

VITE_API_BASE_URL=https://pullpilot-ai-tizq.onrender.com

🚀 Usage

Open the frontend.

Paste a public GitHub Pull Request URL.

Click Analyze PR.

View:

Overall Score

Risk Level

Summary

Issues

Recommendations

Missing Tests

Positive Points

Download the PDF report.

Post the review directly to GitHub.

Review previous analyses from MongoDB history.

🔌 API Endpoints

Method   Endpoint

GET      /POST     /api/pr/filesPOST     /api/pr/analyzeGET      /api/pr/historyGET      /api/pr/history/POST     /api/pr/comment

🔐 Environment Variables

Server

PORT=5000
MONGO_URI=your_connection_string
GITHUB_TOKEN=your_token
AI_SERVICE_URL=https://pullpilot-ai-1.onrender.com

Client

VITE_API_BASE_URL=https://pullpilot-ai-tizq.onrender.com

AI Service

GEMINI_API_KEY=your_key
MODEL_NAME=gemini-2.5-flash

🏗 Deployment

Frontend → Vercel

Backend → Render

AI Service → Render

Database → MongoDB Atlas

Architecture:

Frontend (Vercel)
        │
        ▼
https://pull-pilot-ai-ashen.vercel.app
        │
        ▼
Backend (Render)
https://pullpilot-ai-tizq.onrender.com
        │
        ├──► MongoDB Atlas
        ▼
AI Service (Render)
https://pullpilot-ai-1.onrender.com

⚠️ Limitations

Supports GitHub Pull Requests only

Private repositories require proper GitHub token permissions

GitHub OAuth not implemented

Inline review comments not supported

No CI/CD integration yet

🔮 Future Improvements

GitHub OAuth

Authentication

Private Repository Support

GitHub Webhooks

GitHub Actions

Docker

Slack Integration

Jira Integration

Repository Analytics

Team Dashboards

Inline Review Comments

AI Rule Customization

👩‍💻 Author

Chinki Kasana

GitHub: https://github.com/chinkikasana19-bit

📄 License

This project is licensed under the MIT License.

⭐ If you like this project, consider giving it a star on GitHub!
