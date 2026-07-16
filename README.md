# JobMatch AI

## Overview

JobMatch AI is an AI-powered application that helps users evaluate how well their resumes match a job description.

## Features

- Resume upload
- Job description analysis
- Resume matching score
- Missing skills detection
- Resume improvement suggestions
- Interview question generation

## Tech Stack

- Python
- FastAPI
- DeepSeek API (OpenAI-compatible)
- PyMuPDF
- Pydantic

## Environment Variables

Copy `.env.example` to `.env` and configure:

```env
LLM_API_KEY=your_deepseek_api_key_here
LLM_MODEL=deepseek-chat
```

- `LLM_API_KEY`: API key used to authenticate with DeepSeek.
- `LLM_MODEL`: DeepSeek model name used for LLM requests.

## Roadmap

- [ ] Resume parser
- [ ] LLM integration
- [ ] Structured output
- [ ] FastAPI backend
- [ ] Frontenddi
