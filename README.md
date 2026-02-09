# Phase V: Advanced Cloud Deployment

Cloud-native deployment with advanced features, Dapr, and multi-cloud support (AKS/GKE/OKE).

## 🚀 Quick Start

```bash
# Local deployment with Dapr
./deploy-minikube.sh
```

**New to Phase V?** → Read [QUICKSTART.md](QUICKSTART.md) for a 5-minute guide!

## ✨ New Features in Phase V

### Advanced Task Management
- **Priorities**: High, Medium, Low priority levels
- **Tags**: Multiple tags per task with colors
- **Search**: Full-text search across tasks
- **Filter**: By status, priority, tags, dates
- **Sort**: By date, priority, title
- **Recurring Tasks**: Daily, weekly, monthly patterns
- **Due Dates**: Set and track due dates
- **Reminders**: Event-driven notifications

### Event-Driven Architecture
- **Dapr Integration**: Distributed application runtime
- **Pub/Sub**: Event streaming with Kafka/Redis
- **State Management**: Redis state store
- **Cron Bindings**: Scheduled reminder checks
- **Service Invocation**: Microservices communication

### Auto-Scaling
- **Horizontal Pod Autoscaler**: CPU and memory-based scaling
- **Cluster Autoscaler**: Node-level scaling
- **Min/Max replicas**: 2-10 for backend, 2-5 for frontend

### Multi-Cloud Support
- **Azure AKS**: $200 free credits
- **Google Cloud GKE**: $300 free credits
- **Oracle Cloud OKE**: Always Free tier (Recommended)

### CI/CD Pipeline
- **GitHub Actions**: Automated deployment
- **Multi-cloud**: Deploy to AKS, GKE, or OKE
- **Container Registry**: GitHub Container Registry
- **Automated Testing**: Build, test, deploy

## 📋 Prerequisites

- Docker Desktop (with Kubernetes enabled) or Minikube
- kubectl CLI
- Helm 3.x
- **Dapr CLI** (new)
- (Optional) Cloud provider account (Azure/GCP/Oracle)

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Kubernetes Cluster                       │
│                                                             │
│  ┌────────────────┐         ┌────────────────┐             │
│  │   Frontend     │         │    Backend     │             │
│  │   (Nginx)      │────────▶│   (FastAPI)    │             │
│  │   + Dapr       │         │   + Dapr       │             │
│  └────────────────┘         └────────┬───────┘             │
│                                      │                     │
│                      ┌───────────────▼───────────────┐     │
│                      │      Dapr Components          │     │
│                      │  • Pub/Sub (Redis/Kafka)      │     │
│                      │  • State Store (Redis)        │     │
│                      │  • Bindings (Cron)            │     │
│                      │  • Secrets (K8s)              │     │
│                      │  • Service Invocation         │     │
│                      └───────────────┬───────────────┘     │
│                                      │                     │
│  ┌────────────────┐         ┌───────▼────────┐            │
│  │  Redis         │         │   SQLite/      │            │
│  │  (Dapr)        │         │   PostgreSQL   │            │
│  └────────────────┘         └────────────────┘            │
└─────────────────────────────────────────────────────────────┘
```

## 📦 Project Structure

```
phase5/
├── backend/
│   ├── main.py              # Updated with advanced features
│   ├── models.py            # New: Tags, Reminders, Recurring
│   ├── schemas.py           # Updated schemas
│   ├── dapr_client.py       # New: Dapr integration
│   ├── recurrence.py        # New: Recurring task logic
│   └── requirements.txt     # Updated dependencies
├── frontend/
│   ├── index.html           # (To be updated with new UI)
│   └── ...
├── k8s/
│   ├── backend-deployment.yaml  # Updated with Dapr annotations
│   ├── redis.yaml               # New: Redis for Dapr
│   ├── hpa.yaml                 # New: Auto-scaling
│   └── ...
├── dapr/
│   └── components/
│       ├── pubsub.yaml          # Pub/Sub component
│       ├── statestore.yaml      # State store component
│       ├── cron.yaml            # Cron binding
│       └── secrets.yaml         # Secrets component
├── .github/
│   └── workflows/
│       └── deploy.yml           # CI/CD pipeline
├── specs/
│   └── phase5-advanced-cloud.md # Technical specification
├── CLOUD_DEPLOYMENT.md          # Comprehensive deployment guide
├── deploy-minikube.sh           # Local deployment script
└── README.md                    # This file
```

## 🎯 Deployment Options

### Option 1: Local (Minikube) with Dapr

```bash
# Install Dapr CLI
wget -q https://raw.githubusercontent.com/dapr/cli/master/install/install.sh -O - | /bin/bash

# Deploy everything
./deploy-minikube.sh

# Access application
minikube service todo-frontend --url

# Open Dapr dashboard
dapr dashboard -k
```

### Option 2: Oracle Cloud (OKE) - Recommended

**Why Oracle Cloud?**
- ✅ Always Free tier: 4 OCPUs, 24GB RAM
- ✅ No time limit
- ✅ No credit card charges
- ✅ Best for learning

```bash
# 1. Sign up at https://www.oracle.com/cloud/free/
# 2. Create OKE cluster via console
# 3. Download kubeconfig
# 4. Deploy

kubectl apply -f k8s/redis.yaml
kubectl apply -f dapr/components/
kubectl apply -f k8s/
kubectl apply -f k8s/hpa.yaml
```

### Option 3: Azure (AKS)

```bash
# Create cluster
az aks create \
  --resource-group todo-app-rg \
  --name todo-app-aks \
  --node-count 2

# Get credentials
az aks get-credentials \
  --resource-group todo-app-rg \
  --name todo-app-aks

# Install Dapr
dapr init -k

# Deploy
kubectl apply -f k8s/
```

### Option 4: Google Cloud (GKE)

```bash
# Create cluster
gcloud container clusters create todo-app-gke \
  --num-nodes 2 \
  --machine-type e2-medium

# Get credentials
gcloud container clusters get-credentials todo-app-gke

# Install Dapr
dapr init -k

# Deploy
kubectl apply -f k8s/
```

## 🤖 CI/CD Setup

### 1. Fork Repository

### 2. Configure Secrets

Go to Settings → Secrets and variables → Actions

**For Azure:**
- `AZURE_CREDENTIALS`: Service principal JSON

**For Google Cloud:**
- `GCP_CREDENTIALS`: Service account key JSON

**For Oracle Cloud:**
- `KUBE_CONFIG`: Base64 encoded kubeconfig

### 3. Configure Variables

- `CLOUD_PROVIDER`: `azure`, `gcp`, or `oracle`
- Cloud-specific variables (see CLOUD_DEPLOYMENT.md)

### 4. Push to Main Branch

```bash
git push origin main
```

Pipeline will automatically build and deploy!

## 📊 Monitoring

### Dapr Dashboard

```bash
dapr dashboard -k
# Access at http://localhost:8080
```

### Kubernetes Dashboard

```bash
# Minikube
minikube dashboard

# Cloud
kubectl proxy
```

### View Logs

```bash
# Application logs
kubectl logs -f deployment/todo-backend backend

# Dapr sidecar logs
kubectl logs -f deployment/todo-backend daprd

# All containers
kubectl logs -f <pod-name> --all-containers
```

### Monitor Auto-Scaling

```bash
# Watch HPA
kubectl get hpa --watch

# Check metrics
kubectl top pods
kubectl top nodes
```

## 🧪 Testing Advanced Features

### Create Task with Priority and Tags

```bash
curl -X POST http://<url>/api/user1/tasks \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Important Meeting",
    "description": "Quarterly review",
    "priority": "high",
    "due_date": "2026-02-15T10:00:00Z",
    "tags": ["work", "meeting"]
  }'
```

### Create Recurring Task

```bash
curl -X POST http://<url>/api/user1/tasks \
  -H "Authorization: Bearer <token>" \
  -d '{
    "title": "Weekly Standup",
    "recurrence_pattern": "WEEKLY",
    "tags": ["work"]
  }'
```

### Search and Filter

```bash
# Search
curl "http://<url>/api/user1/tasks?search=meeting"

# Filter by priority
curl "http://<url>/api/user1/tasks?priority=high"

# Filter by tags
curl "http://<url>/api/user1/tasks?tags=work,urgent"
```

## 🔧 Configuration

### Dapr Components

Located in `dapr/components/`:

- **pubsub.yaml**: Redis pub/sub for events
- **statestore.yaml**: Redis state store
- **cron.yaml**: Cron binding for reminders (every 5 minutes)
- **secrets.yaml**: Kubernetes secrets

### Auto-Scaling

Located in `k8s/hpa.yaml`:

- **Backend**: 2-10 replicas, 70% CPU, 80% memory
- **Frontend**: 2-5 replicas, 70% CPU

### Environment Variables

- `DAPR_HTTP_PORT`: Dapr HTTP port (default: 3500)
- `JWT_SECRET`: JWT secret key
- `DATABASE_URL`: Database connection string

## 🧹 Cleanup

### Minikube

```bash
kubectl delete -f k8s/
dapr uninstall -k
minikube delete
```

### Azure

```bash
az aks delete --resource-group todo-app-rg --name todo-app-aks --yes
az group delete --name todo-app-rg --yes
```

### Google Cloud

```bash
gcloud container clusters delete todo-app-gke --zone us-central1-a
```

### Oracle Cloud

Delete via OCI Console or CLI

## 📚 Documentation

- [CLOUD_DEPLOYMENT.md](CLOUD_DEPLOYMENT.md) - Comprehensive cloud deployment guide
- [specs/phase5-advanced-cloud.md](specs/phase5-advanced-cloud.md) - Technical specification
- [Dapr Documentation](https://docs.dapr.io/)

## 🎓 Learning Outcomes

By completing Phase V, you've learned:

1. **Advanced Features**
   - Task priorities and tags
   - Search and filtering
   - Recurring tasks
   - Due dates and reminders

2. **Event-Driven Architecture**
   - Dapr framework
   - Pub/Sub messaging
   - State management
   - Cron bindings

3. **Auto-Scaling**
   - Horizontal Pod Autoscaler
   - Resource-based scaling
   - Load testing

4. **Multi-Cloud Deployment**
   - Azure AKS
   - Google Cloud GKE
   - Oracle Cloud OKE

5. **CI/CD**
   - GitHub Actions
   - Automated deployment
   - Multi-cloud pipelines

## 🚦 Next Steps

1. ✅ Deploy locally with Dapr
2. ✅ Test all advanced features
3. ✅ Deploy to cloud (Oracle recommended)
4. ✅ Configure CI/CD
5. 🚀 Add more features:
   - Email notifications
   - Webhook integrations
   - Analytics dashboard
   - Mobile app

## 💡 Pro Tips

1. **Use Oracle Cloud for learning** - Always Free tier with no time limit
2. **Monitor Dapr logs** - `kubectl logs -f <pod> daprd`
3. **Test auto-scaling** - Generate load to see HPA in action
4. **Use Dapr dashboard** - Visual monitoring of components
5. **Check events** - `kubectl get events --sort-by='.lastTimestamp'`

## 🐛 Troubleshooting

### Dapr Not Working

```bash
# Check Dapr status
dapr status -k

# Reinstall Dapr
dapr uninstall -k
dapr init -k
```

### Pods Not Starting

```bash
# Check pod status
kubectl describe pod <pod-name>

# Check Dapr sidecar
kubectl logs <pod-name> daprd
```

### Auto-Scaling Not Working

```bash
# Check metrics server
kubectl get apiservice v1beta1.metrics.k8s.io

# Check HPA
kubectl describe hpa
```

## 🎉 Success Criteria

- ✅ All advanced features working
- ✅ Dapr components deployed
- ✅ Events flowing through pub/sub
- ✅ Auto-scaling functional
- ✅ Deployed to cloud
- ✅ CI/CD pipeline working
- ✅ Monitoring active

## API Endpoints (Updated)

All endpoints require `Authorization: Bearer <JWT>` header.

### Tasks
- `GET /api/{user_id}/tasks?priority=high&tags=work&search=meeting`
- `POST /api/{user_id}/tasks` - Create with priority, tags, due_date, recurrence
- `PUT /api/{user_id}/tasks/{id}` - Update all fields
- `DELETE /api/{user_id}/tasks/{id}` - Delete task
- `PATCH /api/{user_id}/tasks/{id}/complete` - Mark complete

### Tags
- `GET /api/{user_id}/tags` - List all tags
- `POST /api/{user_id}/tags` - Create tag

### Dapr
- `GET /dapr/subscribe` - Dapr subscriptions
- `POST /events/reminders` - Handle reminder events
- `POST /cron/check-reminders` - Cron trigger for reminders

---

**Ready to deploy?**
```bash
./deploy-minikube.sh
```
