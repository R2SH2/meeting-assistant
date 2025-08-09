#!/usr/bin/env python3
"""
Cleanup script to remove complex files and keep only the simple meeting assistant.
"""

import os
import shutil
from pathlib import Path

def remove_files_and_dirs():
    """Remove complex files and directories."""
    
    # Files to remove (complex implementation files)
    files_to_remove = [
        'main.py',
        'install_deps.py',
        'quick_setup.py',
        'demo_runner.py',
        'interview_demo.py',
        'integrated_server.py',
        'start_meeting.py',
        'test_meeting.py',
        'test_quick.py',
        'test_suggestions.py',
        'save_transcript.py',
        'setup.sh',
        'DEPLOYMENT.md',
        'QUICKSTART.md',
        'requirements.txt',  # Keep requirements_simple.txt instead
    ]
    
    # Directories to remove (complex implementation)
    dirs_to_remove = [
        'src',
        'tests',
        'logs',
        '__pycache__',
        'agendas',
        'web_interface',  # Keep web/ instead
    ]
    
    # Remove files
    for file_path in files_to_remove:
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
                print(f"✅ Removed file: {file_path}")
            except Exception as e:
                print(f"❌ Error removing file {file_path}: {e}")
    
    # Remove directories
    for dir_path in dirs_to_remove:
        if os.path.exists(dir_path) and os.path.isdir(dir_path):
            try:
                shutil.rmtree(dir_path)
                print(f"✅ Removed directory: {dir_path}")
            except Exception as e:
                print(f"❌ Error removing directory {dir_path}: {e}")
    
    print("\n🧹 Cleanup completed!")

def create_final_readme():
    """Create the final README for the simplified version."""
    readme_content = """# Meeting Assistant - Simplified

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
"""
    
    with open('README.md', 'w') as f:
        f.write(readme_content)
    
    print("📝 Created simplified README.md")

def main():
    """Main cleanup function."""
    print("🧹 Cleaning up Meeting Assistant - Removing Complex Files")
    print("=" * 60)
    
    response = input("This will remove complex files and keep only the simple version. Continue? (y/N): ")
    if response.lower() != 'y':
        print("Cleanup cancelled.")
        return
    
    remove_files_and_dirs()
    create_final_readme()
    
    print("\n🎉 Cleanup complete!")
    print("Your simplified meeting assistant is ready to use:")
    print("   python app.py")
    print("   Open: http://localhost:8000")

if __name__ == "__main__":
    main()
