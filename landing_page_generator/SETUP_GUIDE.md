# Landing Page Generator - Setup Guide

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Install Poetry if you haven't already
curl -sSL https://install.python-poetry.org | python3 -

# Install project dependencies
poetry install

# Verify installation
poetry run python test_setup.py
```

### 2. Set Up Environment Variables

Create a `.env` file in the project root:

```bash
# Copy the example file
cp .env.example .env

# Edit the .env file with your API keys
OPENAI_API_KEY=your_openai_api_key_here
BROWSERLESS_API_KEY=your_browserless_api_key_here
SERPER_API_KEY=your_serper_api_key_here
```

### 3. Add Templates

Download Tailwind UI templates and place them in the `./templates` directory:

```bash
# Create templates directory if it doesn't exist
mkdir -p templates

# Add your Tailwind UI templates here
# Example structure:
# templates/
# ├── tailwindui-spotlight/
# ├── tailwindui-protocol/
# ├── tailwindui-commit/
# └── ...
```

### 4. Test the Setup

```bash
# Run the test script
poetry run python test_setup.py

# If all tests pass, you're ready to go!
```

## 🎯 Usage

### Basic Usage

```bash
# Run the original landing page generator
poetry run landing_page_generator

# Run the enhanced version with all features
poetry run enhanced_landing_page_generator
```

### Programmatic Usage

```python
from landing_page_generator.enhanced_main import EnhancedLandingPageGenerator

# Initialize the generator
generator = EnhancedLandingPageGenerator()

# Generate a landing page
result = generator.generate_landing_page(
    "My amazing SaaS product",
    options={
        'seo_keywords': ['saas', 'software', 'automation'],
        'target_audience': 'small business owners',
        'brand_voice': 'professional',
        'create_ab_test': True,
        'optimize_content': True
    }
)

print(f"Success: {result['success']}")
print(f"Output: {result['output_path']}")
```

## 🔧 Troubleshooting

### Common Issues

#### 1. Import Errors

If you see import errors like `ModuleNotFoundError: No module named 'langchain_community'`:

```bash
# Reinstall dependencies
poetry install --sync

# Or update poetry.lock
poetry lock --no-update
poetry install
```

#### 2. Missing Environment Variables

If you get errors about missing API keys:

```bash
# Check if .env file exists
ls -la .env

# Create .env file if missing
cp .env.example .env
# Then edit .env with your actual API keys
```

#### 3. Template Issues

If you get "No templates found" error:

```bash
# Check templates directory
ls -la templates/

# Make sure you have at least one template folder
# Example: templates/tailwindui-spotlight/
```

#### 4. Permission Issues

If you get permission errors:

```bash
# Make sure you have write permissions
chmod -R 755 .

# Create necessary directories
mkdir -p workdir logs reports exports
```

### Debug Mode

Run with verbose output to see what's happening:

```bash
# Set debug environment variable
export DEBUG=1

# Run the generator
poetry run enhanced_landing_page_generator
```

## 📊 Testing

### Run All Tests

```bash
# Test the setup
poetry run python test_setup.py

# Expected output:
# 🧪 Testing Landing Page Generator Setup
# ==================================================
# Testing imports...
# ✓ Basic Python imports successful
# ✓ Requests import successful
# ✓ PyYAML import successful
# ✓ Python-dotenv import successful
# ✓ CrewAI imports successful
# ✓ CrewAI project imports successful
# ✓ LangChain community imports successful
# ✓ Unstructured imports successful
# 
# 🎉 All imports successful!
# 
# Testing custom modules...
# ✓ Security validator import successful
# ✓ Logger import successful
# ✓ Template manager import successful
# ✓ Content optimizer import successful
# ✓ Analytics tracker import successful
# ✓ A/B testing manager import successful
# ✓ Original crew import successful
# ✓ Enhanced main import successful
# 
# 🎉 All custom modules import successful!
# 
# Testing basic functionality...
# ✓ Path validation test: True - Valid path
# ✓ Content sanitization test: Hello
# ✓ Logger functionality test successful
# ✓ Content optimizer test: 4 words
# ✓ Analytics tracker test: Generation ID 1
# 
# 🎉 All basic functionality tests successful!
# 
# ==================================================
# 📊 Test Results:
# Imports: ✅ PASS
# Modules: ✅ PASS
# Functionality: ✅ PASS
# 
# 🎉 All tests passed! The setup is working correctly.
```

### Individual Module Tests

```python
# Test security validator
from landing_page_generator.security.security_validator import SecurityValidator
validator = SecurityValidator()
is_valid, message = validator.validate_path("./test.jsx", Path("."))
print(f"Path validation: {is_valid}")

# Test content optimizer
from landing_page_generator.content_optimizer.content_optimizer import ContentOptimizer
co = ContentOptimizer()
co.set_seo_keywords(['test'])
optimized = co.optimize_content_for_seo("This is a test.")
print(f"Optimized content: {optimized}")

# Test analytics tracker
from landing_page_generator.analytics.analytics_tracker import AnalyticsTracker
at = AnalyticsTracker()
stats = at.get_real_time_stats()
print(f"Real-time stats: {stats}")
```

## 🛠️ Development

### Adding New Features

1. **Create a new module** in `src/landing_page_generator/`
2. **Add `__init__.py`** file to make it a package
3. **Update imports** in `enhanced_main.py`
4. **Add dependencies** to `pyproject.toml` if needed
5. **Test the changes** with `test_setup.py`

### Project Structure

```
landing_page_generator/
├── src/
│   └── landing_page_generator/
│       ├── security/
│       │   ├── __init__.py
│       │   └── security_validator.py
│       ├── utils/
│       │   ├── __init__.py
│       │   └── logger.py
│       ├── template_manager/
│       │   ├── __init__.py
│       │   └── template_manager.py
│       ├── content_optimizer/
│       │   ├── __init__.py
│       │   └── content_optimizer.py
│       ├── analytics/
│       │   ├── __init__.py
│       │   └── analytics_tracker.py
│       ├── ab_testing/
│       │   ├── __init__.py
│       │   └── ab_testing_manager.py
│       ├── config/
│       │   ├── agents.yaml
│       │   ├── tasks.yaml
│       │   ├── templates.json
│       │   └── enhanced_templates.json
│       ├── tools/
│       │   ├── __init__.py
│       │   ├── browser_tools.py
│       │   ├── file_tools.py
│       │   ├── search_tools.py
│       │   └── template_tools.py
│       ├── crew.py
│       ├── main.py
│       └── enhanced_main.py
├── templates/
├── workdir/
├── logs/
├── reports/
├── exports/
├── pyproject.toml
├── test_setup.py
├── SETUP_GUIDE.md
└── ENHANCED_FEATURES.md
```

## 🔍 Monitoring

### Check Logs

```bash
# View info logs
tail -f logs/info.log

# View error logs
tail -f logs/errors.log

# View performance logs
tail -f logs/performance.log
```

### Analytics Database

```bash
# Check analytics database
sqlite3 analytics.db ".tables"

# View recent generations
sqlite3 analytics.db "SELECT * FROM generations ORDER BY created_at DESC LIMIT 5;"
```

### Performance Reports

```bash
# View latest generation report
ls -la reports/

# View analytics report
cat analytics_report.json
```

## 🚀 Production Deployment

### Environment Setup

```bash
# Set production environment
export ENVIRONMENT=production

# Set proper permissions
chmod 755 workdir logs reports exports

# Create systemd service (Linux)
sudo nano /etc/systemd/system/landing-page-generator.service
```

### Service File Example

```ini
[Unit]
Description=Landing Page Generator
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/path/to/landing_page_generator
Environment=PATH=/path/to/landing_page_generator/.venv/bin
ExecStart=/path/to/landing_page_generator/.venv/bin/python -m landing_page_generator.enhanced_main
Restart=always

[Install]
WantedBy=multi-user.target
```

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install Poetry
RUN pip install poetry

# Copy project files
COPY pyproject.toml poetry.lock ./
COPY src/ ./src/
COPY templates/ ./templates/

# Install dependencies
RUN poetry config virtualenvs.create false
RUN poetry install --no-dev

# Create necessary directories
RUN mkdir -p workdir logs reports exports

# Set environment variables
ENV PYTHONPATH=/app/src

# Run the application
CMD ["python", "-m", "landing_page_generator.enhanced_main"]
```

## 📞 Support

If you encounter issues:

1. **Check the logs** in the `logs/` directory
2. **Run the test script** to verify setup
3. **Check environment variables** are set correctly
4. **Verify templates** are in the correct location
5. **Check dependencies** are installed properly

### Common Error Messages

- `ModuleNotFoundError`: Run `poetry install` to install dependencies
- `No templates found`: Add Tailwind UI templates to `./templates/`
- `Missing environment variables`: Create and configure `.env` file
- `Permission denied`: Check file permissions and create directories

---