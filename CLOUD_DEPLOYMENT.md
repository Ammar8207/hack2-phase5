# Phase V: Cloud Deployment Guide

## Overview
This guide covers deploying the Todo application with Dapr to Azure AKS, Google Cloud GKE, or Oracle Cloud OKE.

## Prerequisites

### Common Requirements
- Docker Desktop
- kubectl CLI
- Helm 3.x
- Dapr CLI
- Git
- GitHub account (for CI/CD)

### Cloud-Specific Requirements

#### Azure (AKS)
- Azure account with $200 free credits
- Azure CLI installed
- Sign up: https://azure.microsoft.com/en-us/free/

#### Google Cloud (GKE)
- Google Cloud account with $300 free credits
- gcloud CLI installed
- Sign up: https://cloud.google.com/free

#### Oracle Cloud (OKE) - Recommended
- Oracle Cloud account (Always Free tier)
- OCI CLI installed (optional)
- Sign up: https://www.oracle.com/cloud/free/
- **Best option**: 4 OCPUs, 24GB RAM forever free

## Part A: Local Development (Minikube)

### 1. Install Dapr CLI

```bash
# macOS/Linux
wget -q https://raw.githubusercontent.com/dapr/cli/master/install/install.sh -O - | /bin/bash

# Windows (PowerShell)
powershell -Command "iwr -useb https://raw.githubusercontent.com/dapr/cli/master/install/install.ps1 | iex"

# Verify installation
dapr --version
```

### 2. Deploy to Minikube

```bash
# Run the automated deployment script
./deploy-minikube.sh
```

This script will:
- Start Minikube with 4 CPUs and 8GB RAM
- Install Dapr on Kubernetes
- Deploy Redis for Dapr state and pub/sub
- Deploy Dapr components
- Build and deploy the application
- Configure auto-scaling (HPA)

### 3. Verify Deployment

```bash
# Check pods
kubectl get pods

# Check Dapr components
kubectl get components

# Open Dapr dashboard
dapr dashboard -k

# View logs
kubectl logs -f <pod-name> backend
kubectl logs -f <pod-name> daprd

# Test auto-scaling
kubectl get hpa
```

### 4. Test Advanced Features

```bash
# Get the application URL
minikube service todo-frontend --url

# Test the application
# - Create tasks with priorities
# - Add tags to tasks
# - Set due dates
# - Create recurring tasks
# - Search and filter tasks
```

## Part B: Cloud Deployment

### Option 1: Oracle Cloud (OKE) - Recommended

#### Why Oracle Cloud?
- **Always Free tier**: 4 OCPUs, 24GB RAM
- **No time limit**: Free forever
- **No credit card charges** after trial
- **Best for learning**: No pressure from expiring credits

#### Setup Steps

1. **Create Oracle Cloud Account**
   ```bash
   # Visit https://www.oracle.com/cloud/free/
   # Sign up for free account
   # No credit card required for Always Free resources
   ```

2. **Create OKE Cluster**
   ```bash
   # Via OCI Console:
   # 1. Navigate to Developer Services > Kubernetes Clusters (OKE)
   # 2. Click "Create Cluster"
   # 3. Choose "Quick Create"
   # 4. Select:
   #    - Shape: VM.Standard.E2.1.Micro (Always Free)
   #    - Node Count: 2
   #    - Kubernetes Version: Latest
   # 5. Click "Create Cluster"
   ```

3. **Configure kubectl**
   ```bash
   # Download kubeconfig from OCI Console
   # Or use OCI CLI:
   oci ce cluster create-kubeconfig \
     --cluster-id <cluster-ocid> \
     --file $HOME/.kube/config \
     --region us-ashburn-1
   
   # Verify connection
   kubectl get nodes
   ```

4. **Install Dapr**
   ```bash
   dapr init -k --wait
   kubectl get pods -n dapr-system
   ```

5. **Deploy Application**
   ```bash
   # Deploy Redis
   kubectl apply -f k8s/redis.yaml
   
   # Deploy Dapr components
   kubectl apply -f dapr/components/
   
   # Deploy application
   kubectl apply -f k8s/
   
   # Deploy HPA
   kubectl apply -f k8s/hpa.yaml
   ```

6. **Access Application**
   ```bash
   # Get external IP
   kubectl get svc todo-frontend
   
   # Or use port-forward
   kubectl port-forward svc/todo-frontend 8080:80
   ```

### Option 2: Azure (AKS)

#### Setup Steps

1. **Install Azure CLI**
   ```bash
   # macOS
   brew install azure-cli
   
   # Linux
   curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash
   
   # Windows
   # Download from https://aka.ms/installazurecliwindows
   ```

2. **Login to Azure**
   ```bash
   az login
   az account set --subscription <subscription-id>
   ```

3. **Create Resource Group**
   ```bash
   az group create \
     --name todo-app-rg \
     --location eastus
   ```

4. **Create AKS Cluster**
   ```bash
   az aks create \
     --resource-group todo-app-rg \
     --name todo-app-aks \
     --node-count 2 \
     --node-vm-size Standard_B2s \
     --enable-addons monitoring \
     --generate-ssh-keys
   ```

5. **Get Credentials**
   ```bash
   az aks get-credentials \
     --resource-group todo-app-rg \
     --name todo-app-aks
   
   kubectl get nodes
   ```

6. **Install Dapr**
   ```bash
   dapr init -k --wait
   ```

7. **Deploy Application**
   ```bash
   kubectl apply -f k8s/redis.yaml
   kubectl apply -f dapr/components/
   kubectl apply -f k8s/
   kubectl apply -f k8s/hpa.yaml
   ```

8. **Configure Ingress (Optional)**
   ```bash
   # Install NGINX Ingress Controller
   helm repo add ingress-nginx https://kubernetes.github.io/ingress-nginx
   helm install ingress-nginx ingress-nginx/ingress-nginx
   
   # Apply ingress
   kubectl apply -f k8s/ingress.yaml
   ```

### Option 3: Google Cloud (GKE)

#### Setup Steps

1. **Install gcloud CLI**
   ```bash
   # macOS
   brew install google-cloud-sdk
   
   # Linux
   curl https://sdk.cloud.google.com | bash
   
   # Windows
   # Download from https://cloud.google.com/sdk/docs/install
   ```

2. **Login to Google Cloud**
   ```bash
   gcloud auth login
   gcloud config set project <project-id>
   ```

3. **Create GKE Cluster**
   ```bash
   gcloud container clusters create todo-app-gke \
     --zone us-central1-a \
     --num-nodes 2 \
     --machine-type e2-medium \
     --enable-autoscaling \
     --min-nodes 2 \
     --max-nodes 5
   ```

4. **Get Credentials**
   ```bash
   gcloud container clusters get-credentials todo-app-gke \
     --zone us-central1-a
   
   kubectl get nodes
   ```

5. **Install Dapr**
   ```bash
   dapr init -k --wait
   ```

6. **Deploy Application**
   ```bash
   kubectl apply -f k8s/redis.yaml
   kubectl apply -f dapr/components/
   kubectl apply -f k8s/
   kubectl apply -f k8s/hpa.yaml
   ```

## Part C: CI/CD Setup

### 1. Configure GitHub Secrets

#### For Azure
```bash
# Create service principal
az ad sp create-for-rbac \
  --name "todo-app-sp" \
  --role contributor \
  --scopes /subscriptions/<subscription-id>/resourceGroups/todo-app-rg \
  --sdk-auth

# Add to GitHub Secrets:
# AZURE_CREDENTIALS: <output from above>
```

#### For Google Cloud
```bash
# Create service account
gcloud iam service-accounts create todo-app-sa

# Grant permissions
gcloud projects add-iam-policy-binding <project-id> \
  --member="serviceAccount:todo-app-sa@<project-id>.iam.gserviceaccount.com" \
  --role="roles/container.developer"

# Create key
gcloud iam service-accounts keys create key.json \
  --iam-account=todo-app-sa@<project-id>.iam.gserviceaccount.com

# Add to GitHub Secrets:
# GCP_CREDENTIALS: <contents of key.json>
```

#### For Oracle Cloud
```bash
# Download kubeconfig
# Add to GitHub Secrets:
# KUBE_CONFIG: <base64 encoded kubeconfig>
```

### 2. Configure GitHub Variables

Go to GitHub repository → Settings → Secrets and variables → Actions → Variables

Add the following variables:

#### For Azure
- `CLOUD_PROVIDER`: `azure`
- `AZURE_RESOURCE_GROUP`: `todo-app-rg`
- `AZURE_CLUSTER_NAME`: `todo-app-aks`

#### For Google Cloud
- `CLOUD_PROVIDER`: `gcp`
- `GCP_PROJECT_ID`: `<your-project-id>`
- `GKE_CLUSTER_NAME`: `todo-app-gke`
- `GKE_REGION`: `us-central1-a`

#### For Oracle Cloud
- `CLOUD_PROVIDER`: `oracle`

### 3. Push to GitHub

```bash
git add .
git commit -m "Add Phase V: Advanced Cloud Deployment"
git push origin main
```

The CI/CD pipeline will automatically:
1. Build Docker images
2. Push to GitHub Container Registry
3. Deploy to your Kubernetes cluster
4. Verify deployment

## Part D: Monitoring and Observability

### 1. Dapr Dashboard

```bash
# Open Dapr dashboard
dapr dashboard -k

# Access at http://localhost:8080
```

### 2. Kubernetes Dashboard

```bash
# For Minikube
minikube dashboard

# For cloud clusters
kubectl proxy
# Access at http://localhost:8001/api/v1/namespaces/kubernetes-dashboard/services/https:kubernetes-dashboard:/proxy/
```

### 3. View Logs

```bash
# Application logs
kubectl logs -f deployment/todo-backend backend

# Dapr sidecar logs
kubectl logs -f deployment/todo-backend daprd

# All logs from a pod
kubectl logs -f <pod-name> --all-containers
```

### 4. Monitor Auto-scaling

```bash
# Watch HPA
kubectl get hpa --watch

# Generate load to test auto-scaling
kubectl run -i --tty load-generator --rm --image=busybox --restart=Never -- /bin/sh
# Inside the pod:
while true; do wget -q -O- http://todo-backend:8000; done
```

## Testing Advanced Features

### 1. Create Task with Priority and Tags

```bash
curl -X POST http://<app-url>/api/user1/tasks \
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

### 2. Create Recurring Task

```bash
curl -X POST http://<app-url>/api/user1/tasks \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Weekly Team Standup",
    "description": "Every Monday at 9 AM",
    "priority": "medium",
    "recurrence_pattern": "WEEKLY",
    "tags": ["work", "recurring"]
  }'
```

### 3. Search and Filter

```bash
# Search tasks
curl "http://<app-url>/api/user1/tasks?search=meeting" \
  -H "Authorization: Bearer <token>"

# Filter by priority
curl "http://<app-url>/api/user1/tasks?priority=high" \
  -H "Authorization: Bearer <token>"

# Filter by tags
curl "http://<app-url>/api/user1/tasks?tags=work,urgent" \
  -H "Authorization: Bearer <token>"
```

## Troubleshooting

### Dapr Issues

```bash
# Check Dapr status
dapr status -k

# Restart Dapr
kubectl rollout restart deployment/todo-backend

# View Dapr logs
kubectl logs -f deployment/todo-backend daprd
```

### Pod Issues

```bash
# Describe pod
kubectl describe pod <pod-name>

# Check events
kubectl get events --sort-by='.lastTimestamp'

# Check resource usage
kubectl top pods
```

### Auto-scaling Not Working

```bash
# Check metrics server
kubectl get apiservice v1beta1.metrics.k8s.io -o yaml

# Check HPA status
kubectl describe hpa todo-backend-hpa

# Generate load
kubectl run -i --tty load-generator --rm --image=busybox --restart=Never -- /bin/sh
```

## Cleanup

### Minikube
```bash
kubectl delete -f k8s/
kubectl delete -f dapr/components/
dapr uninstall -k
minikube stop
minikube delete
```

### Azure
```bash
az aks delete --resource-group todo-app-rg --name todo-app-aks --yes
az group delete --name todo-app-rg --yes
```

### Google Cloud
```bash
gcloud container clusters delete todo-app-gke --zone us-central1-a --quiet
```

### Oracle Cloud
```bash
# Delete via OCI Console or CLI
oci ce cluster delete --cluster-id <cluster-ocid>
```

## Cost Optimization

### Oracle Cloud
- Use Always Free tier: **$0/month**
- No time limit

### Azure
- Use B-series VMs: ~$60/month
- Stop cluster when not in use
- Use Azure Dev/Test pricing

### Google Cloud
- Use e2-micro instances: ~$15/month
- Use preemptible nodes: 80% discount
- Enable cluster autoscaler

## Next Steps

1. ✅ Deploy to Minikube locally
2. ✅ Test all advanced features
3. ✅ Deploy to cloud (Oracle recommended)
4. ✅ Configure CI/CD pipeline
5. ✅ Setup monitoring
6. 🚀 Add more features:
   - Email notifications
   - Webhook integrations
   - Mobile app
   - Analytics dashboard

## Resources

- [Dapr Documentation](https://docs.dapr.io/)
- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [Azure AKS Documentation](https://docs.microsoft.com/en-us/azure/aks/)
- [Google GKE Documentation](https://cloud.google.com/kubernetes-engine/docs)
- [Oracle OKE Documentation](https://docs.oracle.com/en-us/iaas/Content/ContEng/home.htm)
