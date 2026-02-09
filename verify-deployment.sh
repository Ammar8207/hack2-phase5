#!/bin/bash

set -e

echo "🔍 Phase V Deployment Verification"
echo "===================================="

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

ERRORS=0

check() {
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ $1${NC}"
    else
        echo -e "${RED}❌ $1${NC}"
        ((ERRORS++))
    fi
}

echo -e "${BLUE}📋 Checking Prerequisites...${NC}"

command -v minikube >/dev/null 2>&1
check "Minikube installed"

command -v kubectl >/dev/null 2>&1
check "kubectl installed"

command -v helm >/dev/null 2>&1
check "Helm installed"

command -v dapr >/dev/null 2>&1
check "Dapr CLI installed"

echo ""
echo -e "${BLUE}🎯 Checking Minikube Status...${NC}"

minikube status >/dev/null 2>&1
check "Minikube running"

echo ""
echo -e "${BLUE}📦 Checking Dapr Installation...${NC}"

kubectl get namespace dapr-system >/dev/null 2>&1
check "Dapr namespace exists"

DAPR_PODS=$(kubectl get pods -n dapr-system --no-headers 2>/dev/null | wc -l)
if [ "$DAPR_PODS" -ge 4 ]; then
    echo -e "${GREEN}✅ Dapr pods running ($DAPR_PODS pods)${NC}"
else
    echo -e "${RED}❌ Dapr pods not running (expected 4+, found $DAPR_PODS)${NC}"
    ((ERRORS++))
fi

echo ""
echo -e "${BLUE}🚀 Checking Application Deployment...${NC}"

kubectl get deployment todo-backend >/dev/null 2>&1
check "Backend deployment exists"

kubectl get deployment todo-frontend >/dev/null 2>&1
check "Frontend deployment exists"

kubectl get deployment redis >/dev/null 2>&1
check "Redis deployment exists"

echo ""
echo -e "${BLUE}📊 Checking Pods Status...${NC}"

BACKEND_READY=$(kubectl get pods -l app=todo-backend --no-headers 2>/dev/null | grep -c "Running" || echo 0)
if [ "$BACKEND_READY" -ge 1 ]; then
    echo -e "${GREEN}✅ Backend pods running ($BACKEND_READY pods)${NC}"
else
    echo -e "${RED}❌ Backend pods not running${NC}"
    ((ERRORS++))
fi

FRONTEND_READY=$(kubectl get pods -l app=todo-frontend --no-headers 2>/dev/null | grep -c "Running" || echo 0)
if [ "$FRONTEND_READY" -ge 1 ]; then
    echo -e "${GREEN}✅ Frontend pods running ($FRONTEND_READY pods)${NC}"
else
    echo -e "${RED}❌ Frontend pods not running${NC}"
    ((ERRORS++))
fi

REDIS_READY=$(kubectl get pods -l app=redis --no-headers 2>/dev/null | grep -c "Running" || echo 0)
if [ "$REDIS_READY" -ge 1 ]; then
    echo -e "${GREEN}✅ Redis pod running${NC}"
else
    echo -e "${RED}❌ Redis pod not running${NC}"
    ((ERRORS++))
fi

echo ""
echo -e "${BLUE}🔧 Checking Dapr Components...${NC}"

kubectl get component pubsub >/dev/null 2>&1
check "Pub/Sub component exists"

kubectl get component statestore >/dev/null 2>&1
check "State store component exists"

kubectl get component reminder-cron >/dev/null 2>&1
check "Cron binding component exists"

kubectl get component kubernetes-secrets >/dev/null 2>&1
check "Secrets component exists"

echo ""
echo -e "${BLUE}📈 Checking Auto-Scaling...${NC}"

kubectl get hpa todo-backend-hpa >/dev/null 2>&1
check "Backend HPA exists"

kubectl get hpa todo-frontend-hpa >/dev/null 2>&1
check "Frontend HPA exists"

echo ""
echo -e "${BLUE}🌐 Checking Services...${NC}"

kubectl get service todo-backend >/dev/null 2>&1
check "Backend service exists"

kubectl get service todo-frontend >/dev/null 2>&1
check "Frontend service exists"

kubectl get service redis >/dev/null 2>&1
check "Redis service exists"

echo ""
echo -e "${BLUE}🔍 Checking Dapr Sidecars...${NC}"

BACKEND_POD=$(kubectl get pods -l app=todo-backend -o jsonpath='{.items[0].metadata.name}' 2>/dev/null)
if [ -n "$BACKEND_POD" ]; then
    CONTAINERS=$(kubectl get pod $BACKEND_POD -o jsonpath='{.spec.containers[*].name}' 2>/dev/null)
    if echo "$CONTAINERS" | grep -q "daprd"; then
        echo -e "${GREEN}✅ Dapr sidecar injected in backend${NC}"
    else
        echo -e "${RED}❌ Dapr sidecar not found in backend${NC}"
        ((ERRORS++))
    fi
fi

echo ""
echo -e "${BLUE}📊 Resource Status:${NC}"
echo ""
kubectl get pods
echo ""
kubectl get svc
echo ""
kubectl get hpa

echo ""
echo "=================================="
if [ $ERRORS -eq 0 ]; then
    echo -e "${GREEN}✅ All checks passed!${NC}"
    echo ""
    echo -e "${BLUE}🌐 Access the application:${NC}"
    minikube service todo-frontend --url
    echo ""
    echo -e "${YELLOW}💡 Useful commands:${NC}"
    echo "  dapr dashboard -k              # Open Dapr dashboard"
    echo "  kubectl get pods -w            # Watch pods"
    echo "  kubectl logs -f <pod> daprd    # View Dapr logs"
    echo "  kubectl get hpa --watch        # Watch auto-scaling"
    echo ""
    exit 0
else
    echo -e "${RED}❌ $ERRORS check(s) failed${NC}"
    echo ""
    echo -e "${YELLOW}🔧 Troubleshooting:${NC}"
    echo "  kubectl get pods               # Check pod status"
    echo "  kubectl describe pod <name>    # Get pod details"
    echo "  kubectl logs <pod> <container> # View logs"
    echo "  dapr status -k                 # Check Dapr status"
    echo ""
    exit 1
fi
