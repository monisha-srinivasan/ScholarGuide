# ScholarGuide: Agentic RAG Scholarship and Government Scheme Finder

## About the Project
ScholarGuide is an AI-powered application designed to help students discover relevant scholarships and government schemes based on their profile. It uses Agentic AI and Retrieval-Augmented Generation (RAG) to retrieve scheme information and provide eligibility-related results.

## Features
- Scholarship and government scheme discovery
- Profile-based search
- AI-powered query processing
- Retrieval of relevant scheme information
- Eligibility analysis
- Scheme details and explanations

## Technologies Used
- Python
- Flask
- Retrieval-Augmented Generation (RAG)
- Agentic AI
- TF-IDF
- Scikit-learn
- Nexus API
- HTML

## Project Structure
- `app.py` – Web application
- `agents.py` – Agent-related logic
- `llm.py` – LLM integration
- `rag.py` – RAG functionality
- `retriever.py` – Information retrieval
- `data/` – Scheme dataset
- `templates/` – Web interface

## Setup

1. Clone this repository.
2. Install dependencies:

   `pip install -r requirements.txt`

3. Create a `.env` file and configure your Nexus API credentials using `.env.example` as a template.
4. Run the application:

   `python app.py`

## API Key Security
The API key is not included in this repository. Users must configure their own API key through environment variables.

## Disclaimer
Scheme information and eligibility details should be verified using the official government source before applying.
