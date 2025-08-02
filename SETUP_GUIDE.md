# LinkedIn MCP Server - Complete Setup & Running Guide

## 🚀 Quick Start (5 minutes)

### Step 1: Prerequisites Check
```bash
# Check Python version (needs 3.8+)
python --version

# Check if pip is installed
pip --version

# Check if Chrome browser is installed
# On macOS: /Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --version
# On Windows: chrome --version
# On Linux: google-chrome --version
```

### Step 2: Install Dependencies
```bash
# Install all required packages
pip install -r requirements.txt

# Or install with development dependencies
pip install -r requirements.txt
pip install pytest black flake8
```

### Step 3: Run Quick Demo
```bash
# See what the server can do
python quick_start.py
```

### Step 4: Start the Server
```bash
# Run the MCP server
python linkedin_mcp_server.py
```

---

## 📋 Detailed Setup Guide

### Prerequisites Installation

#### 1. Python Installation
```bash
# On macOS (using Homebrew)
brew install python@3.11

# On Ubuntu/Debian
sudo apt update
sudo apt install python3.11 python3.11-pip

# On Windows
# Download from https://www.python.org/downloads/
```

#### 2. Chrome Browser Installation
```bash
# On macOS
brew install --cask google-chrome

# On Ubuntu/Debian
wget -q -O - https://dl.google.com/linux/linux_signing_key.pub | sudo apt-key add -
echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" | sudo tee /etc/apt/sources.list.d/google-chrome.list
sudo apt update
sudo apt install google-chrome-stable

# On Windows
# Download from https://www.google.com/chrome/
```

#### 3. Git Installation (for cloning)
```bash
# On macOS
brew install git

# On Ubuntu/Debian
sudo apt install git

# On Windows
# Download from https://git-scm.com/
```

### Project Setup

#### Option 1: Clone from Repository
```bash
# Clone the repository
git clone <your-repository-url>
cd linkedin-mcp-server

# Install dependencies
pip install -r requirements.txt
```

#### Option 2: Use Existing Files
```bash
# Navigate to your project directory
cd /path/to/your/linkedin-mcp-server

# Install dependencies
pip install -r requirements.txt
```

### Environment Setup

#### 1. Create Virtual Environment (Recommended)
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate

# Install dependencies in virtual environment
pip install -r requirements.txt
```

#### 2. Verify Installation
```bash
# Check if all packages are installed
python -c "import selenium, mcp, requests; print('All packages installed successfully!')"

# Check Chrome WebDriver
python -c "from webdriver_manager.chrome import ChromeDriverManager; print('ChromeDriver ready!')"
```

---

## 🏃‍♂️ Running the Server

### Method 1: Direct Python Execution

#### Step 1: Basic Run
```bash
# Start the server
python linkedin_mcp_server.py
```

**Expected Output:**
```
INFO:root:LinkedIn MCP Server starting...
INFO:root:Server initialized successfully
```

#### Step 2: Test with MCP Client
```bash
# In another terminal, test the server
python -c "
import asyncio
from linkedin_mcp_server import LinkedInMCPServer

async def test():
    server = LinkedInMCPServer()
    # Test listing tools
    tools_request = type('MockRequest', (), {})()
    result = await server.list_tools(tools_request)
    print(f'Available tools: {len(result.tools)}')

asyncio.run(test())
"
```

### Method 2: Using Make Commands

#### Step 1: Setup Development Environment
```bash
# Setup everything
make setup-dev

# Run quick demo
make demo

# Start server
make run
```

#### Step 2: Run Tests
```bash
# Run all tests
make test

# Run with coverage
make test-coverage
```

### Method 3: Docker Deployment

#### Step 1: Build Docker Image
```bash
# Build the image
docker build -t linkedin-mcp-server .

# Or use docker-compose
docker-compose build
```

#### Step 2: Run Container
```bash
# Run with docker-compose
docker-compose up -d

# Or run directly
docker run -it linkedin-mcp-server
```

---

## 🧪 Testing the Server

### Step 1: Run Unit Tests
```bash
# Run all tests
python test_linkedin_mcp.py

# Run with verbose output
python -m pytest test_linkedin_mcp.py -v

# Run specific test
python -m pytest test_linkedin_mcp.py::TestLinkedInMCPServer::test_server_initialization -v
```

### Step 2: Run Integration Tests
```bash
# Run example usage
python example_usage.py

# Run quick demo
python quick_start.py
```

### Step 3: Manual Testing
```python
# Create a test script: test_manual.py
import asyncio
from linkedin_mcp_server import LinkedInMCPServer

async def manual_test():
    server = LinkedInMCPServer()
    
    # Test listing tools
    tools_request = type('MockRequest', (), {})()
    tools_result = await server.list_tools(tools_request)
    print(f"Available tools: {len(tools_result.tools)}")
    
    for tool in tools_result.tools:
        print(f"- {tool.name}: {tool.description}")

if __name__ == "__main__":
    asyncio.run(manual_test())
```

```bash
# Run manual test
python test_manual.py
```

---

## 🔧 Configuration

### Step 1: Customize Configuration
```bash
# Edit config.json to customize settings
nano config.json
```

**Key Configuration Options:**
```json
{
  "linkedin_automation": {
    "browser_settings": {
      "headless_default": false,  // Set to true for background operation
      "delay_between_actions": 2  // Increase for slower, safer operation
    },
    "automation_settings": {
      "rate_limiting": {
        "requests_per_minute": 20,  // Reduce for safer operation
        "delay_between_requests": 3
      }
    }
  }
}
```

### Step 2: Environment Variables (Optional)
```bash
# Set environment variables
export LINKEDIN_HEADLESS=true
export LINKEDIN_DELAY=5
export LINKEDIN_MAX_REQUESTS=10
```

---

## 🚨 Troubleshooting

### Common Issues & Solutions

#### Issue 1: Chrome WebDriver Not Found
```bash
# Solution: Install Chrome and ChromeDriver
# On macOS:
brew install --cask google-chrome
brew install --cask chromedriver

# On Ubuntu:
sudo apt install google-chrome-stable
pip install webdriver-manager
```

#### Issue 2: Permission Denied
```bash
# Solution: Fix permissions
chmod +x linkedin_mcp_server.py
chmod +x quick_start.py
```

#### Issue 3: Import Errors
```bash
# Solution: Install missing dependencies
pip install -r requirements.txt --upgrade
pip install selenium webdriver-manager mcp requests
```

#### Issue 4: Chrome Crashes
```bash
# Solution: Update Chrome and ChromeDriver
# On macOS:
brew upgrade google-chrome
brew upgrade chromedriver

# Clear Chrome cache
rm -rf ~/Library/Caches/Google/Chrome
```

#### Issue 5: Rate Limiting Issues
```bash
# Solution: Increase delays in config.json
{
  "automation_settings": {
    "delay_between_actions": 5,
    "rate_limiting": {
      "requests_per_minute": 10,
      "delay_between_requests": 5
    }
  }
}
```

### Debug Mode
```bash
# Enable debug logging
export PYTHONPATH=.
python -c "
import logging
logging.basicConfig(level=logging.DEBUG)
from linkedin_mcp_server import LinkedInMCPServer
server = LinkedInMCPServer()
print('Debug mode enabled')
"
```

---

## 📊 Monitoring & Logs

### Step 1: Enable Logging
```bash
# Create logs directory
mkdir -p logs

# Run with logging
python linkedin_mcp_server.py 2>&1 | tee logs/server.log
```

### Step 2: Monitor Performance
```bash
# Check resource usage
top -p $(pgrep -f linkedin_mcp_server.py)

# Monitor logs in real-time
tail -f logs/server.log
```

---

## 🔐 Security Best Practices

### Step 1: Secure Credentials
```bash
# Create .env file for credentials
echo "LINKEDIN_EMAIL=your-email@example.com" > .env
echo "LINKEDIN_PASSWORD=your-password" >> .env

# Add .env to .gitignore
echo ".env" >> .gitignore
```

### Step 2: Use Headless Mode for Production
```json
{
  "browser_settings": {
    "headless_default": true
  }
}
```

### Step 3: Implement Rate Limiting
```json
{
  "automation_settings": {
    "rate_limiting": {
      "requests_per_minute": 15,
      "delay_between_requests": 4
    }
  }
}
```

---

## 🎯 Next Steps

### After Successful Setup:

1. **Test Basic Functionality:**
   ```bash
   python quick_start.py
   ```

2. **Run Full Test Suite:**
   ```bash
   python test_linkedin_mcp.py
   ```

3. **Start Development:**
   ```bash
   # Edit the server
   nano linkedin_mcp_server.py
   
   # Run with your changes
   python linkedin_mcp_server.py
   ```

4. **Deploy to Production:**
   ```bash
   # Using Docker
   docker-compose up -d
   
   # Or using systemd service
   sudo cp linkedin-mcp-server.service /etc/systemd/system/
   sudo systemctl enable linkedin-mcp-server
   sudo systemctl start linkedin-mcp-server
   ```

### Production Checklist:
- [ ] All tests passing
- [ ] Configuration optimized
- [ ] Logging enabled
- [ ] Monitoring setup
- [ ] Security measures implemented
- [ ] Backup strategy in place

---

## 📞 Support

If you encounter issues:

1. **Check the logs:** `tail -f logs/server.log`
2. **Run tests:** `python test_linkedin_mcp.py`
3. **Check configuration:** `cat config.json`
4. **Verify dependencies:** `pip list | grep -E "(selenium|mcp|requests)"`

For additional help, refer to the `README.md` file or create an issue in the repository. 