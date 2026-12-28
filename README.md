# CodeSense — Ask Any GitHub Repo

An AI-powered Retrieval-Augmented Generation (RAG) codebase assistant that lets you ask natural-language questions about any public GitHub repository and inspect the exact source lines behind every answer.

**Live Demo:** https://vercel.app

> **No link handy?** Try the built-in 1-click demo repositories directly on the home page: **My Expense Tracker**, **ItsDangerous**, and **MarkupSafe**.

## ✨ Features

- **Two-Step Repo Indexing & Q&A:** Paste any public GitHub repository URL to index the codebase once, then ask unlimited questions about its architecture, logic, and implementation.
- **Line-Level Code Citations:** Every answer is grounded in the source code with exact file paths, line numbers, and similarity scores for retrieved chunks.
- **Interactive Split-Screen Code Viewer:** Click any citation to open the referenced file side-by-side with automatic line highlighting.
- **1-Click Demo Repositories:** Explore pre-indexed projects (**My Expense Tracker**, **ItsDangerous**, and **MarkupSafe**) with sample prompts—no setup required.

## ⚙️ How It Works

1. **Prepare a Repository:** Paste a public GitHub repository link and click **Prepare repository** to fetch, chunk, and embed the codebase into vector storage (needed once per project).
2. **Ask a Question:** Enter a question (e.g., *"What does this project do?"*, *"How is a signature verified?"*, or *"Where are errors defined?"*) to retrieve the most relevant code chunks and generate a grounded response with line citations.

## 📁 Project Structure

```text
codesense/
├── backend/       # Python FastAPI server, repo ingestion, chunking, and RAG pipeline
├── frontend/      # Next.js, TypeScript, and Tailwind CSS web interface
└── .gitignore
```

## 🛠️ Tech Stack

- **Frontend:** Next.js, React, TypeScript, Tailwind CSS
- **Backend:** Python, FastAPI
- **AI & Retrieval:** Retrieval-Augmented Generation (RAG), Code Chunking, Vector Embeddings

## 🚀 Run Locally

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
cd codesense
```

### 2. Start the Backend (`backend/`)

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env      # Add your LLM and vector database credentials
uvicorn main:app --reload
```

### 3. Start the Frontend (`frontend/`)

Open a new terminal in the project directory.

```bash
cd frontend
npm install
cp .env.example .env.local  # Set NEXT_PUBLIC_API_URL to your backend URL
npm run dev
```

Open https://codesense-azure.vercel.app/  in your browser.

## 👩‍💻 Developer

**Aaditi Deshmukh**

- **GitHub:** https://github.com/AaditiDeshmukh01
- **LinkedIn:** https://www.linkedin.com/in/aaditi-deshmukh-038671372
