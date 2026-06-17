# DevStatus Discord Bot (Code Comment Cleaner)

DevStatus Bot is a premium Discord bot designed to clean source code by stripping comments and docstrings. It supports both prefix commands (e.g., `!clean`) and slash commands (e.g., `/clean`).

## Key Features
- **Auto Language Detection**: Infers programming languages automatically from file extensions or pasted code block markdown identifiers.
- **Robust Parsing State Machines**: Safely strips comments without deleting comment characters located inside string literals.
- **Language Support**: Python, JavaScript, TypeScript, C/C++, Java, Rust, Go, HTML, CSS, Bash, YAML, TOML, and INI files.
- **Detailed Metrics**: Generates styled embeds listing character count reductions, line counts, and savings percentages.
- **Multiple Inputs**: Paste code blocks directly in Discord or upload files (e.g., `.js`, `.py`). Returns clean code inline or as a download.

---

## Getting Started

### 1. Prerequisites
Ensure you have **Python 3.8+** installed. You can check your version via:
```bash
python --version
```

### 2. Setup the Discord Bot Application
1. Visit the [Discord Developer Portal](https://discord.com/developers/applications).
2. Click **New Application** and give it a name (e.g., `DevStatus Bot`).
3. Navigate to the **Bot** tab on the left.
4. Click **Reset Token** and copy the bot token.
5. Scroll down to the **Privileged Gateway Intents** section:
   - Enable **Message Content Intent** (required to read code block content from messages).
6. Navigate to **OAuth2 -> URL Generator**:
   - Under scopes, check `bot` and `applications.commands`.
   - Under bot permissions, check:
     - `Send Messages`
     - `Embed Links`
     - `Attach Files`
     - `Read Message History`
   - Copy the generated URL at the bottom and open it in a web browser to invite the bot to your Discord server.

### 3. Installation
Clone or navigate to the project directory, then create a virtual environment and install the dependencies:

```bash
# Create a virtual environment
python -m venv .venv

# Activate it (Windows PowerShell)
.venv\Scripts\Activate.ps1

# Install requirements
pip install -r requirements.txt
```

### 4. Configuration
Rename `.env.example` to `.env` (or use the automatically created `.env` file) and paste your bot token:
```ini
DISCORD_TOKEN=your_copied_discord_bot_token_here
COMMAND_PREFIX=!
```

### 5. Running the Bot
Start the bot using:
```bash
python bot.py
```
You should see:
```
[INIT] Loading cleaner cog...
[INIT] Cleaner cog loaded successfully.
[INIT] Syncing slash commands globally...
[INIT] Synced 1 command(s) globally.
[READY] Logged in as: DevStatus Bot#1234 (ID: ...)
[READY] Default Prefix: !
[READY] DevStatus Discord Bot is active and running!
```

---

## How to Use

### Method 1: Pasting Code Blocks (Prefix or Slash)
Paste a formatted code block in a message. The bot will clean it and reply inline:

`!clean`
```py
# Single line comment
def add(a, b):
    """Adds two numbers"""
    return a + b  # Inline comment
```

#### Strip Python Docstrings
To also strip Python docstrings (like the one in the function above), add `--docstrings` (prefix command) or set the `remove_docstrings` option to `True` (slash command):
`/clean code: [paste code] remove_docstrings: True`

### Method 2: Uploading Files (Prefix or Slash)
Upload any code file (e.g., `script.js`) when invoking the command. The bot will clean it, compile size savings metrics, and return a new file named `cleaned_script.js`.

---

## File Structure
- `bot.py` - Core entry point. Loads configurations, cogs, and syncs commands.
- `cogs/cleaner_cog.py` - Handles Discord message listeners, arguments parsing, and sends responses.
- `utils/code_cleaner.py` - State machines and parser engines for syntax-aware comment stripping.
- `test_cleaner.py` - Local test script for verifying parser logic without running Discord.
