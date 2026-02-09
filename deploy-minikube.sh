#!/bin/bash

set -e

echo "🚀 Phase V: Advanced Cloud Deployment - Minikube Setup"
echo "========================================================"

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Check prerequisites
echo -e "${BLUE}📋 Checking prerequisites...${NC}"

command -v minikube >/dev/null 2>&1 || { echo "❌ minikube not found"; exit 1; }
command -v kubectl >/dev/null 2>&1 || { echo "❌ kubectl not found"; exit 1; }
command -v helm >/dev/null 2>&1 || { echo "❌ helm not found"; exit 1; }
command -v dapr >/dev/null 2>&1 || { echo "❌ dapr CLI not found. Install from https://docs.dapr.io/getting-started/install-dapr-cli/"; exit 1; }

echo -e "${GREEN}✅ All prerequisites met${NC}"

# Start Minikube
echo -e "${BLUE}🎯 Starting Minikube...${NC}"
minikube start --cpus=4 --memory=8192 --driver=docker

# Enable addons
echo -e "${BLUE}🔧 Enabling Minikube addons...${NC}"
minikube addons enable metrics-server
minikube addons enable ingress

# Configure Docker environment
echo -e "${BLUE}🐳 Configuring Docker environment...${NC}"
eval $(minikube docker-env)

# Install Dapr on Kubernetes
echo -e "${BLUE}📦 Installing Dapr on Kubernetes...${NC}"
dapr init -k --wait

# Verify Dapr installation
echo -e "${BLUE}✅ Verifying Dapr installation...${NC}"
kubectl get pods -n dapr-system

# Build Docker images
echo -e "${BLUE}🏗️  Building Docker images...${NC}"
docker build -t todo-backend:latest ./backend
docker build -t todo-frontend:latest ./frontend

# Deploy Redis
echo -e "${BLUE}📦 Deploying Redis...${NC}"
kubectl apply -f k8s/redis.yaml

# Deploy Dapr components
echo -e "${BLUE}📦 Deploying Dapr components...${NC}"
kubectl apply -f dapr/components/

# Deploy application
echo -e "${BLUE}🚀 Deploying application...${NC}"
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secret.yaml
kubectl apply -f k8s/backend-deployment.yaml
kubectl apply -f k8s/backend-service.yaml
kubectl apply -f k8s/frontend-deployment.yaml
kubectl apply -f k8s/frontend-service.yaml

# Deploy HPA
echo -e "${BLUE}📊 Deploying Horizontal Pod Autoscaler...${NC}"
kubectl apply -f k8s/hpa.yaml

# Wait for pods
echo -e "${BLUE}⏳ Waiting for pods to be ready...${NC}"
kubectl wait --for=condition=ready pod -l app=redis --timeout=120s
kubectl wait --for=condition=ready pod -l app=todo-backend --timeout=120s
kubectl wait --for=condition=ready pod -l app=todo-frontend --timeout=120s

# Show status
echo -e "${GREEN}✅ Deployment complete!${NC}"
echo ""
echo -e "${BLUE}📊 Cluster Status:${NC}"
kubectl get pods
echo ""
kubectl get svc
echo ""
kubectl get hpa

# Get URL
echo ""
echo -e "${GREEN}🌐 Access the application:${NC}"
minikube service todo-frontend --url

echo ""
echo -e "${YELLOW}💡 Useful commands:${NC}"
echo "  kubectl get pods                    # View pods"
echo "  kubectl logs -f <pod-name>          # View logs"
echo "  kubectl logs -f <pod-name> daprd    # View Dapr sidecar logs"
echo "  dapr dashboard -k                   # Open Dapr dashboard"
echo "  kubectl get components              # View Dapr components"
echo "  kubectl describe hpa                # View autoscaler status"
echo ""
echo -e "${GREEN}✨ Phase V deployment successful!${NC}"
