#!/usr/bin/env python3
"""
Simple Setup Script for Meeting Assistant
"""

import subprocess
import sys
import os
from pathlib import Path

def install_requirements():
    """Install required packages."""
    print("📦 Installing requirements...")
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements_simple.txt"
        ])
        print("✅ Requirements installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing requirements: {e}")
        return False

def setup_config():
    """Setup configuration."""
    print("\n⚙️  Setting up configuration...")
    
    # Create .env file from example if it doesn't exist
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    if not env_file.exists() and env_example.exists():
        import shutil
        shutil.copy(env_example, env_file)
        print(f"✅ Created .env file from .env.example")
        
        # Check if user wants to set API key now
        response = input("\n🔑 Would you like to set your OpenAI API key now? (y/N): ")
        if response.lower() == 'y':
            api_key = input("Enter your OpenAI API key: ").strip()
            if api_key:
                # Update the .env file
                with open(env_file, 'r') as f:
                    content = f.read()
                
                content = content.replace('OPENAI_API_KEY=your-openai-api-key-here', f'OPENAI_API_KEY={api_key}')
                
                with open(env_file, 'w') as f:
                    f.write(content)
                
                print("✅ API key saved to .env file")
            else:
                print("⏭️  Skipped API key setup - you can edit .env file later")
        else:
            print("⏭️  You can edit .env file later to add your API key")
    
    elif env_file.exists():
        print("✅ .env file already exists")
    
    print("\n📝 Configuration files:")
    print("   • .env - Your environment variables (keep this private!)")
    print("   • .env.example - Template file (safe to share)")
    print("   • simple_config.py - Configuration loader")
    
    print("\n✅ Configuration ready!")

def main():
    """Main setup function."""
    print("🚀 Meeting Assistant - Simple Setup")
    print("=" * 40)
    
    # Install requirements
    if not install_requirements():
        return 1
    
    # Setup configuration
    setup_config()
    
    print("\n🎉 Setup complete!")
    print("\n📋 Next steps:")
    print("   1. Edit .env file to add your OpenAI API key (optional)")
    print("   2. Run: python app.py")
    print("   3. Open your browser to http://localhost:8000")
    print("   4. Upload documents and start getting suggestions!")
    
    print("\n🔐 Security Note:")
    print("   • Keep your .env file private (it contains your API keys)")
    print("   • Never commit .env to version control")
    print("   • Use .env.example as a template for others")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
