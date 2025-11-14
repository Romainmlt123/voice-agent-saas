#!/bin/bash

###############################################################################
# Voice Agent SaaS - Local Development Startup Script
# 
# This script:
# 1. Checks environment configuration
# 2. Starts the FastAPI server
# 3. Launches ngrok to expose the local server
# 4. Displays the ngrok URL for Twilio configuration
###############################################################################

set -e  # Exit on error

echo "🚀 Starting Voice Agent SaaS..."
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found!"
    echo "📝 Creating .env from template..."
    cp .env.template .env
    echo "✅ .env file created. Please edit it with your API keys."
    echo ""
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Virtual environment not found. Creating one..."
    python3 -m venv venv
    echo "✅ Virtual environment created."
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install/update dependencies
echo "📦 Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

# Check if ngrok is installed
if ! command -v ngrok &> /dev/null; then
    echo "⚠️  ngrok is not installed!"
    echo "📥 Install it from: https://ngrok.com/download"
    echo ""
    echo "Or use these commands:"
    echo "  # macOS"
    echo "  brew install ngrok"
    echo ""
    echo "  # Linux"
    echo "  curl -s https://ngrok-agent.s3.amazonaws.com/ngrok.asc | sudo tee /etc/apt/trusted.gpg.d/ngrok.asc >/dev/null"
    echo "  echo 'deb https://ngrok-agent.s3.amazonaws.com buster main' | sudo tee /etc/apt/sources.list.d/ngrok.list"
    echo "  sudo apt update && sudo apt install ngrok"
    echo ""
    SKIP_NGROK=true
else
    SKIP_NGROK=false
fi

# Check database connection
echo "🗄️  Checking database connection..."
python3 -c "from app.core.database import check_db_connection; import sys; sys.exit(0 if check_db_connection() else 1)" 2>/dev/null || {
    echo "⚠️  Database connection failed. Make sure your DATABASE_URL in .env is correct."
    echo "💡 You can use docker-compose to start a local PostgreSQL:"
    echo "   docker-compose -f docker-compose.dev.yml up -d postgres"
    echo ""
}

# Initialize database tables
echo "🗄️  Initializing database tables..."
python3 -c "from app.core.database import init_db; init_db()" || {
    echo "⚠️  Failed to initialize database. Check your configuration."
}

echo ""
echo "✅ Setup complete!"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🎙️  VOICE AGENT SAAS - DEVELOPMENT SERVER"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Start server in background
echo "🌐 Starting FastAPI server on http://localhost:8000..."
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 &
SERVER_PID=$!

# Wait for server to start
echo "⏳ Waiting for server to start..."
sleep 3

# Check if server started successfully
if ! kill -0 $SERVER_PID 2>/dev/null; then
    echo "❌ Failed to start server. Check the logs above."
    exit 1
fi

echo "✅ Server started successfully!"
echo ""

# Start ngrok if available
if [ "$SKIP_NGROK" = false ]; then
    echo "🌍 Starting ngrok tunnel..."
    ngrok http 8000 > /dev/null &
    NGROK_PID=$!
    
    # Wait for ngrok to start
    sleep 2
    
    # Get ngrok URL
    NGROK_URL=$(curl -s http://localhost:4040/api/tunnels | python3 -c "import sys, json; print(json.load(sys.stdin)['tunnels'][0]['public_url'])" 2>/dev/null || echo "")
    
    if [ -n "$NGROK_URL" ]; then
        echo "✅ Ngrok tunnel established!"
        echo ""
        echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
        echo "📱 TWILIO CONFIGURATION"
        echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
        echo ""
        echo "🔗 Public URL: $NGROK_URL"
        echo ""
        echo "Configure your Twilio phone number with:"
        echo "  Webhook URL: ${NGROK_URL}/twilio/webhook"
        echo ""
        echo "🌐 Ngrok Inspector: http://localhost:4040"
        echo ""
    else
        echo "⚠️  Could not retrieve ngrok URL"
        echo "💡 Check ngrok manually at: http://localhost:4040"
        echo ""
    fi
else
    echo "⚠️  Ngrok not available. Server is running on http://localhost:8000"
    echo "💡 To test Twilio integration, you'll need to expose your local server."
    echo ""
fi

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📚 USEFUL LINKS"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "  • API Docs:       http://localhost:8000/docs"
echo "  • Health Check:   http://localhost:8000/health"
echo "  • Admin API:      http://localhost:8000/admin/business"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "💡 Press Ctrl+C to stop all services"
echo ""

# Trap Ctrl+C to cleanup
trap cleanup INT

cleanup() {
    echo ""
    echo "🛑 Stopping services..."
    
    # Kill server
    if [ -n "$SERVER_PID" ]; then
        kill $SERVER_PID 2>/dev/null || true
    fi
    
    # Kill ngrok
    if [ -n "$NGROK_PID" ]; then
        kill $NGROK_PID 2>/dev/null || true
    fi
    
    echo "✅ All services stopped."
    exit 0
}

# Wait for interrupt
wait
