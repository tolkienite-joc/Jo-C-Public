# Jo-C AI Companion

Jo-C is an AI anime companion with personality, memory systems, and multi-platform integration capabilities. This is a sanitized version suitable for collaboration and public sharing.

## Features

- 🧠 **Advanced Memory System**: Tiered memory management with conversation summaries and analytics
- 🎭 **Personality & Identity**: Customizable AI personality with experience tracking
- 🎮 **Live2D Avatar Integration**: VTuberStudio integration for visual avatar control
- 💬 **Multi-Platform Support**: Desktop GUI and Discord bot integration
- 🎤 **Speech-to-Text**: OpenAI Whisper integration for voice input
- 🔍 **Web Search**: Brave Search API integration for real-time information

## Setup Instructions

### Prerequisites
- Python 3.8+
- pip package manager

### Installation

1. **Clone/Download the repository**
   ```bash
   git clone <your-repo-url>
   cd jo-c-public
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -r stt_requirements.txt  # For speech-to-text features
   ```

3. **Configure environment variables**
   ```bash
   # Copy the example file
   cp .env.example .env
   
   # Edit .env and add your API keys:
   # - ANTHROPIC_API_KEY (required)
   # - OPENAI_API_KEY (for STT)
   # - BRAVE_SEARCH_API_KEY (optional)
   # - DISCORD_BOT_TOKEN (for Discord integration)
   ```

4. **Setup user configuration**
   ```bash
   # Copy and customize the config template
   cp config_template.json user_identities.json
   
   # Edit user_identities.json with your information
   ```

5. **Run the application**
   ```bash
   python main.py
   ```

## Project Structure

```
jo-c-public/
├── communication/        # Voice, vision, avatar, and search modules
├── config/              # Configuration management
├── conversation/        # Conversation engine
├── desktop/             # Desktop GUI interface
├── identity/            # Identity and experience management
├── memory/              # Memory system (tiered, operations)
├── platforms/           # Discord bot and security
├── system/              # System orchestrator
├── Documentation/       # Technical documentation
├── main.py              # Main entry point
├── requirements.txt     # Python dependencies
└── .env.example         # Environment variables template
```

## Configuration

### API Keys Required
- **Anthropic API**: For Claude AI conversations
- **OpenAI API**: For Whisper speech-to-text (optional)
- **Brave Search API**: For web search capabilities (optional)
- **Discord Bot Token**: For Discord integration (optional)

### Memory System
The AI maintains persistent memory through:
- Conversation summaries
- Experience tracking
- User relationship management
- Analytics and insights

## Usage

### Desktop Mode
Launch with `python main.py` for the desktop GUI interface.

### Discord Bot
Configure `DISCORD_BOT_TOKEN` in `.env` and the bot will automatically connect.

### Voice Input
Ensure microphone permissions are granted for speech-to-text functionality.

## Documentation

See the `Documentation/` folder for detailed technical documentation on:
- Memory system architecture
- Communication systems
- Platform integrations
- Modular system design

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Ensure no personal information is included
5. Submit a pull request

## Security Notes

This repository has been sanitized to remove:
- API keys and tokens
- Personal user data
- Discord user IDs and conversations
- Audio recordings
- Memory backups containing PII

Always use the provided `.env.example` and `config_template.json` as starting points.

## License

[Add your license information here]