#!/bin/bash

# Hospital Management System - Docker Deployment to EC2
# This script deploys the app using Docker containers

set -e

echo "🐳 Starting Docker Deployment to EC2..."

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Variables
REPO_URL="https://github.com/YOUR-USERNAME/hospital-management.git"
APP_DIR="/home/ubuntu/hospital-management"

# Function to print colored output
print_step() {
    echo -e "${BLUE}📦 $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Step 1: Update system
print_step "Updating system packages..."
sudo apt-get update
sudo apt-get upgrade -y

# Step 2: Install Docker
print_step "Installing Docker..."
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
rm get-docker.sh

# Add user to docker group
sudo usermod -aG docker ubuntu

# Step 3: Install Docker Compose
print_step "Installing Docker Compose..."
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Step 4: Install git
print_step "Installing Git..."
sudo apt-get install -y git

# Step 5: Clone or update repository
if [ ! -d "$APP_DIR" ]; then
    print_step "Cloning repository..."
    git clone $REPO_URL $APP_DIR
else
    print_step "Updating repository..."
    cd $APP_DIR
    git pull origin main
fi

cd $APP_DIR

# Step 6: Create .env file if not exists
if [ ! -f ".env" ]; then
    print_error ".env file not found!"
    echo "Please create .env file with AWS credentials"
    exit 1
fi

print_success ".env file found"

# Step 7: Build Docker images
print_step "Building Docker images..."
docker-compose build --no-cache

# Step 8: Start containers
print_step "Starting Docker containers..."
docker-compose up -d

# Wait for services to be ready
print_step "Waiting for services to start..."
sleep 10

# Step 9: Initialize database
print_step "Initializing database..."
docker-compose exec -T backend python3 << 'PYTHON'
from app import app, db
with app.app_context():
    db.create_all()
    print("✅ Database initialized!")
PYTHON

# Step 10: Health checks
print_step "Running health checks..."

# Check backend
if curl -s http://localhost:5000/api/auth/me > /dev/null 2>&1; then
    print_success "Backend is responding"
else
    print_error "Backend is not responding"
fi

# Check frontend
if curl -s http://localhost/ > /dev/null 2>&1; then
    print_success "Frontend is responding"
else
    print_error "Frontend is not responding"
fi

# Step 11: Display logs
print_step "Recent container logs:"
docker-compose logs --tail=20

# Step 12: Setup auto-restart
print_step "Creating systemd service for auto-restart..."
sudo tee /etc/systemd/system/hospital-docker.service > /dev/null <<EOF
[Unit]
Description=Hospital Management Docker Services
After=docker.service
Requires=docker.service

[Service]
Type=oneshot
WorkingDirectory=$APP_DIR
ExecStart=/usr/local/bin/docker-compose up -d
ExecStop=/usr/local/bin/docker-compose down
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable hospital-docker.service

print_success "Systemd service created"

# Final summary
echo ""
echo "================================"
echo -e "${GREEN}✅ Docker Deployment Complete!${NC}"
echo "================================"
echo ""
echo "📊 Container Status:"
docker-compose ps
echo ""
echo "🌐 Your app is available at: http://18.142.243.231"
echo ""
echo "📝 Useful Docker Commands:"
echo "  View all logs:          docker-compose logs -f"
echo "  View backend logs:      docker-compose logs -f backend"
echo "  View frontend logs:     docker-compose logs -f frontend"
echo "  Stop containers:        docker-compose down"
echo "  Start containers:       docker-compose up -d"
echo "  Rebuild images:         docker-compose build --no-cache"
echo "  SSH into backend:       docker-compose exec backend sh"
echo "  SSH into frontend:      docker-compose exec frontend sh"
echo ""
echo "📦 Docker Image Sizes:"
docker images | grep hospital
echo ""
