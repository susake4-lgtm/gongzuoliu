# AI Video Creation Workflow Project

This project implements an automated workflow for converting novel chapters into video scripts and storyboards using LLM agents.

## Project Structure

- `src/graphs/`: Contains the LangGraph workflow definitions and node implementations.
- `config/`: Configuration files for each agent (prompts, model settings).
- `input.md`: Input novel content.
- `output.md`: Generated output.

## Setup

1.  **Environment Variables**:
    The project uses environment variables for API keys. A `.env.example` file is provided.
    Copy it to `.env` and fill in your API key:
    ```bash
    cp .env.example .env
    ```
    Edit `.env`:
    ```
    API_KEY=your_actual_api_key
    BASE_URL=https://yinli.one/v1
    ```

2.  **Dependencies**:
    Ensure you have the required Python packages installed (langgraph, langchain-core, jinja2, etc.).

## Git & GitHub

This project is ready for version control.

### Initialize Git (if not already done)

```bash
git init
git add .
git commit -m "Initial commit"
```

### Push to GitHub

1.  Create a new repository on GitHub (do not initialize with README/gitignore as we have them).
2.  Run the following commands:

```bash
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git branch -M main
git push -u origin main
```

**Note**: The `.env` file containing your API key is ignored by git (via `.gitignore`) to prevent security leaks. Do not remove it from `.gitignore`.
