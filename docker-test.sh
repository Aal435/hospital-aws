#!/bin/bash

# Hospital Management System - Local Docker Testing Script
# Test Docker containers before deployment to EC2

set -e

echo "🧪 Hospital Management System - Local Docker Test"
echo "=================================================="

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

print_step() { echo -e "${BLUE}📦 $1${NC}"; }
print_success() { echo -e "${GREEN}✅ $1${NC}"; }
print_error() { echo -e "${RED}❌ $1${NC}"; }
print_warning() { echo -e "${YELLOW}⚠️  $1${NC}"; }

# Check prerequisites
print_step "Checking prerequisites..."

if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed"
    exit 1
fi
print_success "Docker is installed"

if ! command -v docker-compose &> /dev/null; then
    print_error "Docker Compose is not installed"
    exit 1
fi
print_success "Docker Compose is installed"

if [ ! -f ".env" ]; then
    print_error ".env file not found"
    exit 1
fi
print_success ".env file exists"

# Check Docker daemon
print_step "Checking Docker daemon..."
if ! docker ps &> /dev/null; then
    print_error "Docker daemon is not running"
    exit 1
fi
print_success "Docker daemon is running"

# Clean up old containers
print_step "Cleaning up old containers..."
docker-compose down --remove-orphans 2>/dev/null || true

# Build images
print_step "Building Docker images..."
if ! docker-compose build; then
    print_error "Failed to build images"
    exit 1
fi
print_success "Images built successfully"

# Check image sizes
print_step "Image sizes:"
docker images | grep hospital

# Start containers
print_step "Starting containers..."
if ! docker-compose up -d; then
    print_error "Failed to start containers"
    exit 1
fi
print_success "Containers started"

# Wait for services
print_step "Waiting for services to become healthy..."
sleep 10

# Check container status
print_step "Container status:"
docker-compose ps

# Test backend health
print_step "Testing backend health..."
max_attempts=30
attempt=1
while [ $attempt -le $max_attempts ]; do
    if docker-compose exec -T backend curl -s http://localhost:5000/api/auth/me > /dev/null 2>&1; then
        print_success "Backend is responding"
        break
    fi
    if [ $attempt -eq $max_attempts ]; then
        print_error "Backend did not respond after ${max_attempts} attempts"
        print_warning "Checking backend logs..."
        docker-compose logs backend | tail -20
        exit 1
    fi
    echo -n "."
    sleep 1
    ((attempt++))
done

# Test frontend health
print_step "Testing frontend health..."
attempt=1
while [ $attempt -le $max_attempts ]; do
    if docker-compose exec -T frontend wget --quiet --tries=1 --spider http://localhost/ 2>/dev/null; then
        print_success "Frontend is responding"
        break
    fi
    if [ $attempt -eq $max_attempts ]; then
        print_error "Frontend did not respond after ${max_attempts} attempts"
        print_warning "Checking frontend logs..."
        docker-compose logs frontend | tail -20
        exit 1
    fi
    echo -n "."
    sleep 1
    ((attempt++))
done

# Test API endpoints
print_step "Testing API endpoints..."

# Test /health endpoint
if curl -s http://localhost:5000/api/health > /dev/null 2>&1; then
    print_success "Health endpoint is working"
else
    print_warning "Health endpoint returned unexpected response"
fi

# Test auth endpoint
if curl -s http://localhost:5000/api/auth/me > /dev/null 2>&1; then
    print_success "Auth endpoint is accessible"
else
    print_warning "Auth endpoint returned unexpected response (may require authentication)"
fi

# Test frontend rendering
print_step "Testing frontend rendering..."
frontend_check=$(curl -s http://localhost/ | grep -c "<!DOCTYPE" || echo 0)
if [ $frontend_check -gt 0 ]; then
    print_success "Frontend is serving HTML"
else
    print_warning "Frontend HTML content check inconclusive"
fi

# Test API proxy through frontend
print_step "Testing API proxy through frontend..."
if curl -s http://localhost/api/health > /dev/null 2>&1; then
    print_success "API proxy is working through frontend"
else
    print_warning "API proxy check returned unexpected response"
fi

# Network connectivity test
print_step "Testing inter-container connectivity..."
if docker-compose exec -T backend ping -c 1 frontend > /dev/null 2>&1; then
    print_success "Backend can reach frontend"
else
    print_warning "Backend cannot reach frontend (this is expected)"
fi

# Test backend can reach database
print_step "Testing database connectivity..."
db_test=$(docker-compose exec -T backend python3 << 'PYTHON'
from app import app, db
try:
    with app.app_context():
        result = db.session.execute("SELECT 1")
        print("✅ Database connection successful")
except Exception as e:
    print(f"❌ Database connection failed: {e}")
    exit(1)
PYTHON
)
echo "$db_test"

# Performance check
print_step "Checking container resource usage..."
docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}"

# View logs
echo ""
print_step "Recent logs:"
echo "--- Backend Logs (last 10 lines) ---"
docker-compose logs --tail=10 backend
echo ""
echo "--- Frontend Logs (last 10 lines) ---"
docker-compose logs --tail=10 frontend

# Summary
echo ""
echo "=================================================="
echo -e "${GREEN}✅ Local Docker Test Complete!${NC}"
echo "=================================================="
echo ""
echo "🌐 Application URLs:"
echo "  Frontend:        http://localhost"
echo "  Backend API:     http://localhost:5000"
echo "  API via Proxy:   http://localhost/api"
echo ""
echo "📊 Container Management:"
echo "  View logs:       docker-compose logs -f"
echo "  Stop:            docker-compose down"
echo "  Restart:         docker-compose restart"
echo "  Access backend:  docker-compose exec backend sh"
echo ""
echo "✨ Next Steps:"
echo "  1. Open http://localhost in your browser"
echo "  2. Test the application functionality"
echo "  3. Run: bash docker-deploy.sh to deploy to EC2"
echo ""
