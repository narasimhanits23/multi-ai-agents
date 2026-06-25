# Game Builder Crew - Usage Guide

## Overview

Game Builder Crew is an AI-powered game development tool that uses multiple AI agents to collaboratively create Python games. The system follows a software development workflow with specialized agents for coding, testing, and quality assurance.

## Quick Start

### 1. Installation

```bash
# Install dependencies
poetry install

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys
```

### 2. Basic Usage

```bash
# Generate a game using default template
poetry run gbc generate

# Generate with specific template
poetry run gbc generate --template example1_pacman

# Generate with custom description
poetry run gbc generate --custom "Create a Tetris game with falling blocks"

# Save output to file
poetry run gbc generate --output my_game.py

# Generate and test
poetry run gbc generate --test
```

## Features

### 1. Multiple Interfaces

#### Command Line Interface (CLI)
```bash
# List available templates
poetry run gbc list-templates

# Test an existing game
poetry run gbc test my_game.py

# Train the AI crew
poetry run gbc train --iterations 10

# Start web interface
poetry run gbc serve --port 8080
```

#### Web Interface
```bash
# Start web server
poetry run gbc serve

# Access at http://localhost:5000
```

#### Python API
```python
from game_builder_crew.crew import GameBuilderCrew

# Generate game
crew = GameBuilderCrew().crew()
result = crew.kickoff(inputs={'game': 'Create a Snake game'})
```

### 2. Game Testing Framework

The project includes a comprehensive testing framework:

```python
from game_builder_crew.testing.game_tester import GameTester

tester = GameTester()
test_results = tester.comprehensive_test(game_code)
report = tester.generate_test_report(test_results)
print(report)
```

Tests include:
- **Syntax validation**
- **Import checking**
- **Game structure analysis**
- **Code quality metrics**
- **Runtime testing**

### 3. Template Management

```python
from game_builder_crew.templates.template_manager import TemplateManager

manager = TemplateManager()

# Add new template
manager.add_template(
    name="tetris_game",
    description="Classic Tetris with falling blocks",
    category="puzzle"
)

# List templates
templates = manager.list_templates()

# Search templates
results = manager.search_templates("puzzle")

# Export template
manager.export_template("tetris_game", "tetris_template.yaml")
```

### 4. Configuration Management

The project uses YAML-based configuration:

```yaml
# settings.yaml
models:
  default_model: "gpt-4o"
  temperature: 0.7

output:
  save_generated_code: true
  output_directory: "generated_games"

qa:
  enable_code_review: true
  min_code_quality_score: 0.8
```

## Advanced Usage

### 1. Custom Agent Configuration

Modify `src/game_builder_crew/config/agents.yaml`:

```yaml
senior_engineer_agent:
  role: "Senior Game Developer"
  goal: "Create engaging and bug-free games"
  backstory: "Expert in Python game development with 10+ years experience"
```

### 2. Custom Task Configuration

Modify `src/game_builder_crew/config/tasks.yaml`:

```yaml
code_task:
  description: >
    Create a game with the following requirements:
    {game}
    
    Additional requirements:
    - Include sound effects
    - Add particle effects
    - Implement save/load functionality
```

### 3. Training and Improvement

```bash
# Train with multiple iterations
poetry run gbc train --iterations 20 --template example1_pacman

# Analyze training results
ls training_results/
```

### 4. Web Interface Features

The web interface provides:
- **Template selection**
- **Custom game descriptions**
- **Real-time generation**
- **Code testing**
- **Download functionality**
- **Test reports**

## Project Structure

```
game-builder-crew/
├── src/game_builder_crew/
│   ├── config/           # Configuration files
│   ├── testing/          # Testing framework
│   ├── templates/        # Template management
│   ├── web/             # Web interface
│   ├── crew.py          # Main crew definition
│   ├── main.py          # Entry point
│   └── cli.py           # Command line interface
├── docs/                # Documentation
├── generated_games/     # Output directory
└── training_results/    # Training outputs
```

## Best Practices

### 1. Template Design
- Use clear, descriptive names
- Include comprehensive game requirements
- Specify technical constraints
- Add examples when possible

### 2. Testing
- Always test generated code
- Review test reports for quality
- Use multiple iterations for complex games
- Validate game functionality

### 3. Configuration
- Set appropriate model parameters
- Configure quality thresholds
- Use environment variables for API keys
- Monitor usage and costs

### 4. Performance
- Use caching for repeated requests
- Implement timeouts for long operations
- Monitor memory usage
- Optimize for your use case

## Troubleshooting

### Common Issues

1. **API Key Errors**
   - Check `.env` file configuration
   - Verify API key validity
   - Ensure sufficient credits

2. **Generation Failures**
   - Check template syntax
   - Verify input format
   - Review error logs

3. **Test Failures**
   - Check Python syntax
   - Verify required imports
   - Review game structure

4. **Web Interface Issues**
   - Check port availability
   - Verify Flask installation
   - Review browser console

### Debug Mode

```bash
# Enable verbose output
poetry run gbc generate --verbose

# Check configuration
poetry run gbc list-templates

# Test individual components
python -m pytest tests/
```

## Contributing

1. **Adding New Templates**
   - Use the template manager
   - Follow naming conventions
   - Include comprehensive descriptions

2. **Improving Agents**
   - Modify agent configurations
   - Test with different prompts
   - Monitor performance metrics

3. **Enhancing Testing**
   - Add new test cases
   - Improve quality metrics
   - Extend coverage
