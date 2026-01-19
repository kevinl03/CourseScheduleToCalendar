#!/bin/bash
# Quick setup script for Calendar Automation

echo "📅 Calendar Automation Setup"
echo "============================"
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3 first."
    exit 1
fi

echo "✓ Python 3 found: $(python3 --version)"
echo ""

# Install dependencies
echo "📦 Installing dependencies..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✓ Dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Get Google Calendar API credentials:"
echo "   - Go to https://console.cloud.google.com/"
echo "   - Enable Google Calendar API"
echo "   - Create OAuth 2.0 credentials (Desktop app)"
echo "   - Download and save as 'credentials.json' in the credentials/ directory"
echo ""
echo "2. Prepare your assignment CSV file"
echo "   - Use 'python3 create_csv_template.py' to create a template (saves to csv/ folder)"
echo "   - Or create manually with the format shown in README.md"
echo ""
echo "3. Run the automation:"
echo "   python3 calendar_automation.py csv/your_assignments.csv"
echo "   Or use scripts in the scripts/ folder"
echo ""

