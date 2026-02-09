# 🚀 Phase V Quick Start Guide

## What's New in Phase V?

Phase V adds **advanced features** and **event-driven architecture** with **Dapr** to the Todo application, plus **multi-cloud deployment** capabilities.

### New Features
- ✅ Task priorities (High/Medium/Low)
- ✅ Tags with colors
- ✅ Full-text search
- ✅ Advanced filtering
- ✅ Recurring tasks (Daily/Weekly/Monthly)
- ✅ Due dates and reminders
- ✅ Event-driven notifications
- ✅ Auto-scaling (HPA)
- ✅ Multi-cloud support (Azure/GCP/Oracle)
- ✅ CI/CD pipeline

## 🎯 Quick Deploy (5 Minutes)

### Prerequisites Check

```bash
# Check if you have everything
docker --version          # Docker Desktop
minikube version         # Minikube
kubectl version          # kubectl CLI
helm version             # Helm 3.x
dapr --version           # Dapr CLI (install if missing)
```

### Install Dapr CLI (if needed)

```bash
# macOS/Linux
wget -q https://raw.githubusercontent.com/dapr/cli/master/install/install.sh -O - | /bin/bash

# Windows (PowerShell as Admin)
powershell -Command "iwr -useb https://raw.githubusercontent.com/dapr/cli/master/install/install.ps1 | iex"

# Verify
dapr --version
```

### Deploy Everything

```bash
# One command to deploy everything!
./deploy-minikube.sh
```

This script will:
1. ✅ Start Minikube (4 CPUs, 8GB RAM)
2. ✅ Install Dapr on Kubernetes
3. ✅ Deploy Redis for Dapr
4. ✅ Build Docker images
5. ✅ Deploy application with Dapr sidecars
6. ✅ Configure auto-scaling
7. ✅ Show you the URL to access the app

### Access the Application

```bash
# The script will show you the URL, or run:
minikube service todo-frontend --url

# Open Dapr dashboard to see events
dapr dashboard -k
# Access at http://localhost:8080
```

## 🧪 Test Advanced Features

### 1. Create a Task with Priority and Tags

```bash
# Get the app URL
URL=$(minikube service todo-frontend --url)

# Create a high-priority task with tags
curl -X POST $URL/api/user1/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Important Meeting",
    "description": "Quarterly review with stakeholders",
    "priority": "high",
    "due_date": "2026-02-15T10:00:00Z",
    "tags": ["work", "meeting", "urgent"]
  }'
```

### 2. Create a Recurring Task

```bash
# Weekly standup meeting
curl -X POST $URL/api/user1/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Weekly Team Standup",
    "description": "Every Monday at 9 AM",
    "priority": "medium",
    "recurrence_pattern": "WEEKLY",
    "tags": ["work", "recurring"]
  }'
```

### 3. Search and Filter Tasks

```bash
# Search for "meeting"
curl "$URL/api/user1/tasks?search=meeting"

# Filter by high priority
curl "$URL/api/user1/tasks?priority=high"

# Filter by tags
curl "$URL/api/user1/tasks?tags=work,urgent"

# Combine filters
curl "$URL/api/user1/tasks?priority=high&tags=work&search=meeting"
```

### 4. View Events in Dapr Dashboard

```bash
# Open Dapr dashboard
dapr dashboard -k

# Navigate to:
# - Components: See pub/sub, state store, cron binding
# - Applications: See todo-backend with Dapr sidecar
# - Logs: See event publishing in real-time
```

## 📊 Monitor Auto-Scaling

### Watch HPA in Action

```bash
# Watch auto-scaling
kubectl get hpa --watch

# In another terminal, generate load
kubectl run -i --tty load-generator --rm --image=busybox --restart=Never -- /bin/sh

# Inside the pod, generate requests
while true; do wget -q -O- http://todo-backend:8000; done

# Watch pods scale up
kubectl get pods -w
```

## 🔍 Useful Commands

### View Application Status

```bash
# All resources
kubectl get all

# Just pods
kubectl get pods

# HPA status
kubectl get hpa

# Dapr components
kubectl get components
```

### View Logs

```bash
# Backend application logs
kubectl logs -f deployment/todo-backend backend

# Dapr sidecar logs (see events!)
kubectl logs -f deployment/todo-backend daprd

# All logs from a pod
kubectl logs -f <pod-name> --all-containers
```

### Dapr Dashboard

```bash
# Open dashboard
dapr dashboard -k

# Features:
# - View all Dapr components
# - See applications with Dapr
# - Monitor event flow
# - Check state store
# - View logs
```

## 🌐 Deploy to Cloud (Optional)

### Oracle Cloud (Recommended - Always Free!)

```bash
# 1. Sign up at https://www.oracle.com/cloud/free/
# 2. Create OKE cluster (Always Free: 4 OCPUs, 24GB RAM)
# 3. Download kubeconfig
# 4. Deploy

kubectl apply -f k8s/redis.yaml
dapr init -k
kubectl apply -f dapr/components/
kubectl apply -f k8s/
kubectl apply -f k8s/hpa.yaml
```

### Azure or Google Cloud

See [CLOUD_DEPLOYMENT.md](CLOUD_DEPLOYMENT.md) for detailed instructions.

## 🤖 Setup CI/CD (Optional)

### 1. Fork the Repository

### 2. Add GitHub Secrets

Go to Settings → Secrets and variables → Actions

**For Oracle Cloud:**
- `KUBE_CONFIG`: Base64 encoded kubeconfig

**For Azure:**
- `AZURE_CREDENTIALS`: Service principal JSON

**For Google Cloud:**
- `GCP_CREDENTIALS`: Service account key JSON

### 3. Add GitHub Variables

- `CLOUD_PROVIDER`: `oracle`, `azure`, or `gcp`

### 4. Push to Main

```bash
git push origin main
```

The pipeline will automatically build and deploy!

## 🧹 Cleanup

```bash
# Delete everything
kubectl delete -f k8s/
kubectl delete -f dapr/components/
dapr uninstall -k
minikube stop
minikube delete
```

## 🐛 Troubleshooting

### Dapr Not Working

```bash
# Check Dapr status
dapr status -k

# Should show:
# - dapr-operator
# - dapr-sidecar-injector
# - dapr-sentry
# - dapr-placement-server

# If not, reinstall
dapr uninstall -k
dapr init -k --wait
```

### Pods Not Starting

```bash
# Check pod status
kubectl get pods

# Describe problematic pod
kubectl describe pod <pod-name>

# Check logs
kubectl logs <pod-name>

# Check Dapr sidecar
kubectl logs <pod-name> daprd
```

### Can't Access Application

```bash
# Get service URL
minikube service todo-frontend --url

# Or use port-forward
kubectl port-forward svc/todo-frontend 8080:80

# Then access at http://localhost:8080
```

### Auto-Scaling Not Working

```bash
# Check metrics server
kubectl get apiservice v1beta1.metrics.k8s.io

# If not ready, enable it
minikube addons enable metrics-server

# Check HPA
kubectl describe hpa todo-backend-hpa
```

## 📚 Learn More

- **README.md**: Full feature list and architecture
- **CLOUD_DEPLOYMENT.md**: Comprehensive cloud deployment guide
- **specs/phase5-advanced-cloud.md**: Technical specification
- **Dapr Docs**: https://docs.dapr.io/

## 🎉 Success!

You now have:
- ✅ Todo app with advanced features running
- ✅ Event-driven architecture with Dapr
- ✅ Auto-scaling configured
- ✅ Monitoring with Dapr dashboard
- ✅ Ready for cloud deployment

**Next Steps:**
1. Test all the advanced features
2. Watch events in Dapr dashboard
3. Test auto-scaling with load
4. Deploy to cloud (Oracle recommended)
5. Setup CI/CD pipeline

**Questions?** Check the documentation or open an issue!

---

**Made with ❤️ using Spec-Driven Development**
