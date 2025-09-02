#!/bin/bash

# Enhanced Setup Script for Vidya Chat Agent with Advanced Features
# This script sets up the complete system including PostgreSQL, Redis, pgAdmin, Quadrant DB, and Quadrant UI

set -e  # Exit on any error

echo "🚀 Starting Enhanced Setup for Vidya Chat Agent..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if required tools are installed
check_requirements() {
    print_status "Checking system requirements..."
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    # Check Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    # Check UV
    if ! command -v uv &> /dev/null; then
        print_error "UV is not installed. Please install UV first."
        exit 1
    fi
    
    print_success "All requirements are satisfied"
}

# Check environment configuration
check_environment() {
    print_status "Checking environment configuration..."
    
    # Check if .env file exists
    if [ ! -f .env ]; then
        print_warning ".env file not found. Creating from config.example..."
        if [ -f config.example ]; then
            cp config.example .env
            print_success ".env file created from config.example"
        else
            print_error "config.example not found. Please create a .env file manually."
            exit 1
        fi
    fi
    
    # Check required environment variables
    source .env
    
    if [ -z "$GEMINI_API_KEY" ]; then
        print_error "GEMINI_API_KEY not set in .env file"
        exit 1
    fi
    
    if [ -z "$QUADRANT_API_KEY" ]; then
        print_warning "QUADRANT_API_KEY not set. Quadrant DB features will be limited."
    fi
    
    print_success "Environment configuration checked"
}

# Start Docker services
start_docker_services() {
    print_status "Starting Docker services..."
    
    # Start PostgreSQL, Redis, pgAdmin, Quadrant DB, and Quadrant UI
    docker-compose up -d postgres redis pgadmin quadrant quadrant_ui
    
    print_success "Docker services started"
}

# Wait for services to be ready
wait_for_services() {
    print_status "Waiting for services to be ready..."
    
    # Wait for PostgreSQL
    print_status "Waiting for PostgreSQL..."
    until docker-compose exec -T postgres pg_isready -U postgres; do
        sleep 2
    done
    print_success "PostgreSQL is ready"
    
    # Wait for Redis
    print_status "Waiting for Redis..."
    until docker-compose exec -T redis redis-cli ping; do
        sleep 2
    done
    print_success "Redis is ready"
    
    # Wait for Quadrant DB
    if [ ! -z "$QUADRANT_API_KEY" ]; then
        print_status "Waiting for Quadrant DB..."
        until curl -s -f "http://localhost:6333/health" > /dev/null; do
            sleep 2
        done
        print_success "Quadrant DB is ready"
    fi
    
    print_success "All services are ready"
}

# Install Python dependencies
install_dependencies() {
    print_status "Installing Python dependencies..."
    
    # Sync dependencies using UV
    uv sync
    
    print_success "Python dependencies installed"
}

# Initialize database
initialize_database() {
    print_status "Initializing database..."
    
    # Run database migrations
    uv run alembic upgrade head
    
    print_success "Database initialized"
}

# Initialize Quadrant DB
initialize_quadrant() {
    if [ ! -z "$QUADRANT_API_KEY" ]; then
        print_status "Initializing Quadrant DB..."
        
        # Run Quadrant initialization script
        uv run python init_quadrant.py
        
        print_success "Quadrant DB initialized"
    else
        print_warning "Skipping Quadrant DB initialization (no API key)"
    fi
}

# Test the setup
test_setup() {
    print_status "Testing the setup..."
    
    # Test basic imports
    uv run python test_setup.py
    
    # Test tools integration
    uv run python test_tools.py
    
    print_success "Setup tests completed"
}

# Main setup function
main() {
    print_status "Starting enhanced setup process..."
    
    check_requirements
    check_environment
    start_docker_services
    wait_for_services
    install_dependencies
    initialize_database
    initialize_quadrant
    test_setup
    
    print_success "🎉 Enhanced setup completed successfully!"
    
    echo ""
    echo "📋 Next steps:"
    echo "1. Start the FastAPI server: uv run python -m uvicorn src.vidya_chat_agent.main:app --reload"
    echo "2. Access the API at: http://localhost:8000"
    echo "3. Access pgAdmin at: http://localhost:5050 (admin@admin.com / admin)"
    echo "4. Access Quadrant UI at: http://localhost:3000"
    echo "5. View API documentation at: http://localhost:8000/docs"
    echo ""
    echo "🔧 Services running:"
    echo "- PostgreSQL: localhost:5432"
    echo "- Redis: localhost:6379"
    echo "- pgAdmin: localhost:5050"
    echo "- Quadrant DB: localhost:6333"
    echo "- Quadrant UI: localhost:3000"
    echo ""
    echo "📚 For more information, see:"
    echo "- ENHANCED_ARCHITECTURE.md"
    echo "- TOOLS_INTEGRATION.md"
    echo "- README.md"
}

# Run main function
main "$@"
