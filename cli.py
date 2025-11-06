"""CLI interface for the AI Assistant."""
import sys
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt

from config import CLI_WELCOME_MESSAGE, CLI_PROMPT
from agents.core_agent import CoreAgent
from utils.logger import setup_logger
from utils.parser import parse_command

console = Console()
logger = setup_logger(__name__)


class CLI:
    """Command-line interface for the AI Assistant."""

    def __init__(self):
        """Initialize the CLI."""
        self.agent = CoreAgent()
        self.running = False

    def display_welcome(self):
        """Display welcome message."""
        console.print(CLI_WELCOME_MESSAGE, style="bold cyan")

    def display_help(self):
        """Display help information."""
        help_text = """
# Vertex AI Assistant - Command Reference

## System Commands
- `help` - Show this help message
- `exit` or `quit` - Exit the assistant
- `clear` or `cls` - Clear the screen
- `pwd` - Show current working directory

## Natural Language Commands

Just type what you want - the AI understands natural language!

### File Operations
```bash
read core_agent.py
show me the config file
create a file named test.py and write about REST APIs
list files
what is in main.py
```

### Code Analysis
```bash
scan for bugs in the entire project
analyze main.py
find bugs in utils/
explain how authentication works
check all files for issues
```

### Directory Navigation
```bash
cd /path/to/your/project
cd c:\\Users\\username\\projects\\my-app
pwd
where am i
change directory to ~/Documents
```

### Terminal Commands (Direct Execution)
```bash
cls                    # Clear screen
mkdir new_folder       # Create directory
dir / ls              # List directory contents
whoami                # Show current user
git status            # Git commands
echo "hello"          # Echo text
```

### PDF Operations
```bash
read document.pdf
search document.pdf for "keyword"
extract metadata from report.pdf
```

### AI Content Generation
```bash
create api.py and write about FastAPI authentication in 30 lines
write to config.json with database connection settings
create test.py and write about unit testing best practices
```

## Traditional AI Commands

- `ai explain <file>` - Explain code in a file
- `ai edit <file> --task "<description>"` - Edit a file
- `ai run "<command>"` - Execute a command
- `ai commit "<message>"` - Git commit with AI-generated message
- `ai test` - Run tests with AI analysis
- `ai chat <message>` - General conversation

## Features

✨ **Fuzzy File Matching** - Handles typos (e.g., "read cor agnt" finds core_agent.py)
🧠 **NLP Understanding** - Natural language intent extraction
🔍 **AST Analysis** - Real code bug detection, no hallucinations
📂 **Multi-Directory** - Switch between projects without restarting
🛡️ **Response Validation** - Prevents AI from making up file contents

## Examples

```bash
vertex> : create utils/helper.py and write about string manipulation functions
vertex> : scan for bugs
vertex> : cd ~/projects/my-app
vertex> : read main py    # Fuzzy matching works!
vertex> : mkdir tests
vertex> : git status
```
        """
        console.print(Markdown(help_text))

    def process_command(self, user_input: str) -> str:
        """Process user command and return response."""
        try:
            parsed = parse_command(user_input)

            if parsed['type'] == 'help':
                self.display_help()
                return ""
            elif parsed['type'] == 'exit':
                self.running = False
                return "Goodbye! 👋"
            elif parsed['type'] == 'clear':
                console.clear()
                return ""
            elif parsed['type'] == 'ai':
                response = self.agent.process(user_input)
                return response
            else:
                return "Unknown command. Type 'help' for available commands."

        except Exception as e:
            logger.error(f"Error processing command: {e}")
            return f"❌ Error: {str(e)}"

    def run(self):
        """Start the CLI loop."""
        self.running = True
        self.display_welcome()

        while self.running:
            try:
                user_input = Prompt.ask(
                    f"[bold green]{CLI_PROMPT}[/bold green]").strip()

                if not user_input:
                    continue

                response = self.process_command(user_input)

                if response:
                    console.print(Panel(Markdown(response),
                                        border_style="blue",
                                        padding=(1, 2)))

            except KeyboardInterrupt:
                console.print("\n\nUse 'exit' to quit.", style="yellow")
            except EOFError:
                break
            except Exception as e:
                logger.error(f"Unexpected error: {e}")
                console.print(f"❌ Unexpected error: {e}", style="red")

        console.print("\n👋 Goodbye!", style="bold cyan")


def start_cli():
    """Start the CLI application."""
    cli = CLI()
    cli.run()


if __name__ == "__main__":
    start_cli()
