# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a simplified meeting assistant application that provides live, contextual suggestions during meetings based on uploaded documents. The application uses FastAPI as the backend with a clean HTML/CSS/JavaScript frontend.

## Commands

### Setup and Dependencies
```bash
# Install dependencies
python setup_simple.py
# Or manually install requirements
pip install -r requirements_simple.txt
```

### Running the Application
```bash
# Start the development server
python app.py
# Application will be available at http://localhost:8000
```

### Development Commands
```bash
# Check application health
curl http://localhost:8000/health

# Get available meeting types
curl http://localhost:8000/meeting-types
```

## Architecture

### Core Components

**FastAPI Application (`app.py:27`)**
- Main entry point with REST API endpoints
- Handles file uploads, meeting type selection, and suggestion generation
- Serves static files and the web interface

**Document Parser (`simple_document_parser.py:16`)**
- Extracts text from PDF, DOCX, and TXT files
- Uses pdfplumber/PyPDF2 for PDFs, python-docx for Word documents
- Provides fallback parsing strategies

**Suggestion Engine (`simple_suggestion_engine.py:15`)**
- Generates contextual suggestions using OpenAI API
- Falls back to mock suggestions when API key is not configured
- Customizes prompts based on meeting type (interview, general, office)

**Configuration (`simple_config.py:9`)**
- Centralized configuration management
- OpenAI API settings, file upload constraints, meeting types
- Environment variable support for API keys

### API Endpoints

- `POST /suggestions` - Generate suggestions based on files, message, and meeting type
- `GET /health` - Health check and API key status
- `GET /meeting-types` - Available meeting type options
- `GET /` - Serves the main web interface

### File Structure Logic

- `uploads/` - Auto-created directory for temporary file storage during processing
- `web/index.html` - Single-page application with drag-drop file upload
- `venv/` - Python virtual environment (excluded from version control)

### Meeting Types

The application supports three meeting contexts with different suggestion strategies:
- **interview** - Job interview assistance with personalized suggestions
- **general** - General conversation guidance
- **office** - Business meeting support

### Configuration Notes

- OpenAI API key can be set in `simple_config.py` or `OPENAI_API_KEY` environment variable
- Application works in mock mode without API key for testing
- File uploads limited to 10MB, supports PDF, DOCX, TXT formats
- Uses gpt-3.5-turbo model with 150 token limit for suggestions