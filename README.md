# Meeting Assistant - Simplified

A clean, simple meeting assistant that provides live suggestions based on uploaded documents and meeting type.

## What This Does

1. **Upload Documents**: Upload files relevant to your meeting (CV, job descriptions, meeting notes, etc.)
2. **Select Meeting Type**: Choose between Interview, General Conversation, or Office Meeting
3. **Get Live Suggestions**: Type what's being discussed and get contextual suggestions

## Quick Start

1. **Install dependencies:**
   ```bash
   python setup_simple.py
   ```

2. **Run the application:**
   ```bash
   python app.py
   ```

3. **Open your browser:** Go to http://localhost:8000

## Usage Example

### For Job Interviews:
1. Upload your CV and the job description
2. Select "Job Interview" as meeting type
3. Type interview questions you're hearing
4. Get personalized suggestions based on your background

### For Office Meetings:
1. Upload meeting agenda or relevant documents  
2. Select "Office Meeting" as meeting type
3. Type what's being discussed
4. Get professional meeting guidance

## Files Structure

```
meeting-assistant/
├── app.py                          # Main application
├── simple_config.py                # Configuration
├── simple_document_parser.py       # File parsing
├── simple_suggestion_engine.py     # AI suggestions
├── setup_simple.py                 # Setup script
├── requirements_simple.txt         # Dependencies
├── web/
│   └── index.html                  # Web interface
├── uploads/                        # Uploaded files (auto-created)
├── sample_cv.txt                   # Example CV for testing
└── sample_job_description.txt      # Example job description
```

## Configuration

Edit `simple_config.py` to set your OpenAI API key:

```python
OPENAI_API_KEY = "your-api-key-here"
```

Or set it as an environment variable:

```bash
export OPENAI_API_KEY="your-api-key-here"
```

Without an API key, the app will use mock suggestions for testing.

## Features

- **Simple Web Interface**: Clean, easy-to-use interface
- **File Upload Support**: PDF, DOCX, and TXT files
- **Three Meeting Types**: Interview, General, and Office meetings
- **Live Suggestions**: Real-time contextual suggestions
- **Mock Mode**: Works without API key for testing
- **Mobile Friendly**: Responsive design

## Example Screenshots

The web interface provides:
- File upload area with drag-and-drop
- Meeting type selector
- Chat interface for entering discussion points
- Live suggestions panel that updates as you type

## Troubleshooting

**Problem**: Can't parse PDF files
**Solution**: Make sure PyPDF2 and pdfplumber are installed

**Problem**: No suggestions appearing  
**Solution**: Check that files are uploaded and meeting type is selected

**Problem**: Error messages in suggestions
**Solution**: Either set your OpenAI API key or use mock mode for testing

## Support

This is a simplified, self-contained meeting assistant. All functionality is in the main files - no complex architecture or dependencies.
