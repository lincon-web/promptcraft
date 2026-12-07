
<h1 align="center">PromptCraft</h1>

<p align="center">
  <strong>Craft Better Prompts. Get Better Results.</strong>
</p>

<p align="center">
  An AI-powered prompt engineering platform designed to help users create, refine, optimize, and evaluate prompts using multiple AI providers and prompting strategies.
</p>

<p align="center">
  <a href="https://lincon-web.github.io/promptcraft/">Explore PromptCraft</a>
</p>

---

## Overview

PromptCraft is an AI-powered prompt engineering platform developed to make prompt creation and optimization more structured and effective.

It provides a workspace for experimenting with prompts, applying different prompting strategies, comparing AI-generated outputs, and refining instructions to improve their clarity and effectiveness.

The platform integrates multiple AI providers, allowing users to work with different language model services through a unified interface.

PromptCraft was built as a practical exploration of Generative AI, prompt engineering techniques, and AI API integration.

## Features

- **Prompt Creation:** Create and refine prompts for different tasks and use cases.
- **Prompt Optimization:** Improve existing prompts through AI-assisted refinement.
- **Multiple AI Providers:** Integrates OpenAI, Groq, OpenRouter, and Google Gemini.
- **Quick Optimize:** Uses Groq-powered optimization to help refine prompts.
- **Prompting Strategies:** Supports different approaches to prompt construction:
  - Zero-shot prompting
  - Few-shot prompting
  - Reasoning-guided prompting
  - Final Best strategy
- **Prompt Evaluation:** Assess prompt quality and compare improvements across iterations.
- **Prompt History:** Maintains a browser-local history of previous prompts.
- **Notifications:** Provides user feedback through application notifications.

## Prompting Strategies

PromptCraft supports several prompting approaches:

| Strategy | Purpose |
|---|---|
| Zero-shot | Generate instructions without providing examples. |
| Few-shot | Use examples to guide the expected response. |
| Reasoning-guided | Structure instructions to encourage more deliberate problem-solving. |
| Final Best | Apply a refined prompting approach to produce an improved prompt. |

These strategies provide different ways to structure instructions depending on the task and desired output.

## AI Provider Integrations

PromptCraft integrates with multiple AI services:

- **OpenAI**
- **Groq**
- **OpenRouter**
- **Google Gemini**

The platform also uses Groq for its Quick Optimize functionality.

Provider availability depends on the configured API credentials and service availability.

## Technology Stack

**Backend**
- Python
- FastAPI

**AI Integrations**
- OpenAI API
- Groq API
- OpenRouter API
- Google Gemini API

**Development Tools**
- Git
- GitHub
- Render
- GitHub Pages

## Application Architecture

PromptCraft uses a frontend and backend architecture.

**Frontend**

The frontend provides the user interface for prompt creation, optimization, strategy selection, and interaction with the platform.

**Backend**

The FastAPI backend handles application requests and coordinates communication with the integrated AI providers.

**AI Provider Integration**

The backend connects to external AI services to process prompts and return generated or optimized results.

## Getting Started

### Prerequisites

- Python
- pip
- Git
- API credentials for the AI providers you intend to use

### Clone the Repository

```bash
git clone https://github.com/lincon-web/promptcraft.git
```

Navigate into the project directory:

```bash
cd promptcraft
```

### Backend Setup

Install the Python dependencies using the project's dependency file.

Configure the required provider API credentials using the environment configuration expected by the backend.

Start the FastAPI application using the entry point configured in the repository.

**Note:** Refer to the project's backend configuration and dependency files for the exact environment variable names and startup command.

## Deployment

PromptCraft uses separate deployment services:

- **Frontend:** GitHub Pages
- **Backend:** Render

The frontend communicates with the deployed backend to access the platform's AI-powered functionality.

## Live Application

Try PromptCraft:

https://lincon-web.github.io/promptcraft/

---

<p align="center">
  <strong>Think Clearly. Prompt Better. Build Intelligently.</strong>
</p>
