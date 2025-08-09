# Meeting Assistant - Simplified

A streamlined meeting assistant that provides live suggestions based on uploaded context files and meeting type.

## Core Features

1. **File Upload**: Upload relevant meeting documents (PDF, DOCX, TXT)
2. **Meeting Type Selection**: Choose between Interview, General Conversation, or Office Meeting
3. **Live Suggestions**: Get real-time suggestions during the meeting based on context

## Quick Start

1. Install dependencies:

```bash
pip install fastapi uvicorn openai PyPDF2 pdfplumber python-docx python-multipart websockets
```

2. Set your OpenAI API key in `config.py`:

```python
OPENAI_API_KEY = "your-api-key-here"
```

3. Run the application:

```bash
python app.py
```

4. Open your browser to `http://localhost:8000`

## Usage

1. **Upload Files**: Upload documents relevant to your meeting
2. **Select Meeting Type**: Choose Interview, General Conversation, or Office Meeting
3. **Start Meeting**: Begin your meeting and get live suggestions
4. **Get Suggestions**: Type what's being discussed to receive contextual suggestions

## File Structure

```
meeting-assistant/
├── app.py                 # Main application
├── config.py              # Configuration
├── document_parser.py     # File parsing
├── suggestion_engine.py   # AI suggestions
├── web/
│   └── index.html         # Web interface
└── uploads/               # Uploaded files
```

## Supported File Types

- PDF documents
- Word documents (.docx)
- Text files (.txt)

## Meeting Types

- **Interview**: Get personalized suggestions for job interviews
- **General Conversation**: Suggestions for casual discussions
- **Office Meeting**: Business meeting assistance
