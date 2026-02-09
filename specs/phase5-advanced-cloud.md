# Phase V: Advanced Cloud Deployment

## Objective
Implement advanced features with event-driven architecture using Dapr and Kafka, deploy locally to Minikube, then to production on AKS/GKE/OKE.

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Cloud Provider (AKS/GKE/OKE)                     │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                    Ingress Controller                        │  │
│  └────────────────────────────┬─────────────────────────────────┘  │
│                               │                                     │
│  ┌────────────────────────────▼─────────────────────────────────┐  │
│  │                      Kubernetes Cluster                      │  │
│  │                                                              │  │
│  │  ┌────────────────┐         ┌────────────────┐              │  │
│  │  │   Frontend     │         │    Backend     │              │  │
│  │  │   (Nginx)      │────────▶│   (FastAPI)    │              │  │
│  │  │   + Dapr       │         │   + Dapr       │              │  │
│  │  └────────────────┘         └────────┬───────┘              │  │
│  │                                      │                      │  │
│  │                      ┌───────────────▼───────────────┐      │  │
│  │                      │      Dapr Components          │      │  │
│  │                      │  • Pub/Sub (Kafka/Redis)      │      │  │
│  │                      │  • State Store (Redis)        │      │  │
│  │                      │  • Bindings (Cron)            │      │  │
│  │                      │  • Secrets (K8s/Vault)        │      │  │
│  │                      │  • Service Invocation         │      │  │
│  │                      └───────────────┬───────────────┘      │  │
│  │                                      │                      │  │
│  │  ┌────────────────┐         ┌───────▼────────┐             │  │
│  │  │  Kafka/Redis   │         │   PostgreSQL   │             │  │
│  │  │  (Pub/Sub)     │         │   (State)      │             │  │
│  │  └────────────────┘         └────────────────┘             │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  Monitoring: Prometheus + Grafana + Cloud Native Logging    │  │
│  └──────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
```

## Part A: Advanced Features

### 1. Intermediate Features
- **Priorities**: High, Medium, Low priority levels
- **Tags**: Multiple tags per task, tag filtering
- **Search**: Full-text search across tasks
- **Filter**: By status, priority, tags, dates
- **Sort**: By date, priority, title

### 2. Advanced Features
- **Recurring Tasks**: Daily, weekly, monthly patterns
- **Due Dates**: Set and track due dates
- **Reminders**: Event-driven notifications via Kafka
- **Notifications**: Email/webhook notifications

### 3. Event-Driven Architecture
- **Kafka Integration**: Task events (created, updated, completed, deleted)
- **Event Topics**:
  - `tasks.created`
  - `tasks.updated`
  - `tasks.completed`
  - `tasks.deleted`
  - `reminders.due`

### 4. Dapr Components
- **Pub/Sub**: Kafka or Redis for event streaming
- **State Store**: Redis for caching and state
- **Bindings**: Cron for scheduled reminders
- **Secrets**: Kubernetes secrets or Vault
- **Service Invocation**: Service-to-service calls

## Part B: Local Deployment (Minikube)

### Prerequisites
- Docker Desktop
- Minikube
- kubectl
- Helm 3.x
- Dapr CLI

### Components
1. **Minikube Cluster**
   - 4 CPUs, 8GB RAM minimum
   - Ingress addon enabled
   - Metrics server enabled

2. **Dapr Installation**
   ```bash
   dapr init -k
   ```

3. **Infrastructure**
   - PostgreSQL (StatefulSet)
   - Redis (for Dapr state + pub/sub)
   - Kafka (optional, can use Redis pub/sub)

4. **Application**
   - Backend with Dapr sidecar
   - Frontend with Dapr sidecar
   - Dapr components configured

## Part C: Cloud Deployment

### Cloud Provider Options

#### Option 1: Oracle Cloud (OKE) - Recommended
- **Always Free Tier**: 4 OCPUs, 24GB RAM
- **No time limit**: Free forever
- **No credit card charges**
- **Best for learning**

#### Option 2: Azure (AKS)
- **Free Trial**: $200 credits for 30 days
- **12 months free services**
- **Easy integration with Azure services**

#### Option 3: Google Cloud (GKE)
- **Free Trial**: $300 credits for 90 days
- **Always Free tier available**
- **Excellent Kubernetes support**

### Deployment Steps

1. **Cluster Setup**
   - Create Kubernetes cluster
   - Configure kubectl
   - Install Dapr
   - Install Helm

2. **External Services**
   - **Kafka**: Confluent Cloud or Redpanda Cloud
   - **Database**: Managed PostgreSQL
   - **Redis**: Managed Redis (optional)

3. **Dapr Configuration**
   - Pub/Sub component (Kafka)
   - State store component (Redis/PostgreSQL)
   - Cron binding for reminders
   - Secrets management
   - Service invocation

4. **CI/CD Pipeline**
   - GitHub Actions workflow
   - Build Docker images
   - Push to container registry
   - Deploy to Kubernetes
   - Run tests

5. **Monitoring**
   - Prometheus for metrics
   - Grafana for dashboards
   - Dapr dashboard
   - Cloud provider monitoring

## Database Schema Updates

```sql
-- Add new columns to tasks table
ALTER TABLE tasks ADD COLUMN priority VARCHAR(10) DEFAULT 'medium';
ALTER TABLE tasks ADD COLUMN tags TEXT[];
ALTER TABLE tasks ADD COLUMN due_date TIMESTAMP;
ALTER TABLE tasks ADD COLUMN recurrence_pattern VARCHAR(50);
ALTER TABLE tasks ADD COLUMN next_occurrence TIMESTAMP;
ALTER TABLE tasks ADD COLUMN parent_task_id INTEGER;
ALTER TABLE tasks ADD COLUMN search_vector TSVECTOR;

-- Create index for full-text search
CREATE INDEX tasks_search_idx ON tasks USING GIN(search_vector);

-- Create tags table
CREATE TABLE tags (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL,
    color VARCHAR(7),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create task_tags junction table
CREATE TABLE task_tags (
    task_id INTEGER REFERENCES tasks(id) ON DELETE CASCADE,
    tag_id INTEGER REFERENCES tags(id) ON DELETE CASCADE,
    PRIMARY KEY (task_id, tag_id)
);

-- Create reminders table
CREATE TABLE reminders (
    id SERIAL PRIMARY KEY,
    task_id INTEGER REFERENCES tasks(id) ON DELETE CASCADE,
    reminder_time TIMESTAMP NOT NULL,
    sent BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## API Endpoints (New)

### Tasks
- `GET /api/{user_id}/tasks?priority=high&tags=work&search=meeting`
- `POST /api/{user_id}/tasks` - Create with priority, tags, due_date, recurrence
- `PUT /api/{user_id}/tasks/{id}` - Update all fields
- `GET /api/{user_id}/tasks/upcoming` - Tasks due soon
- `GET /api/{user_id}/tasks/overdue` - Overdue tasks

### Tags
- `GET /api/{user_id}/tags` - List all tags
- `POST /api/{user_id}/tags` - Create tag
- `DELETE /api/{user_id}/tags/{id}` - Delete tag

### Events (Dapr Pub/Sub)
- Publish events on task operations
- Subscribe to reminder events
- Handle recurring task generation

## Dapr Components Configuration

### 1. Pub/Sub (Kafka)
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: pubsub
spec:
  type: pubsub.kafka
  version: v1
  metadata:
  - name: brokers
    value: "kafka-broker:9092"
  - name: consumerGroup
    value: "todo-app"
```

### 2. State Store (Redis)
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: statestore
spec:
  type: state.redis
  version: v1
  metadata:
  - name: redisHost
    value: "redis:6379"
```

### 3. Cron Binding
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: reminder-cron
spec:
  type: bindings.cron
  version: v1
  metadata:
  - name: schedule
    value: "*/5 * * * *" # Every 5 minutes
```

### 4. Secrets
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: kubernetes-secrets
spec:
  type: secretstores.kubernetes
  version: v1
```

## CI/CD Pipeline

### GitHub Actions Workflow
```yaml
name: Deploy to Kubernetes

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  build-and-deploy:
    runs-on: ubuntu-latest
    steps:
      - Checkout code
      - Build Docker images
      - Push to registry
      - Deploy to Kubernetes
      - Run tests
      - Notify on failure
```

## Success Criteria

### Part A: Features
- ✅ All intermediate features implemented
- ✅ All advanced features implemented
- ✅ Event-driven architecture working
- ✅ Dapr integration complete

### Part B: Local Deployment
- ✅ Runs on Minikube
- ✅ All Dapr components working
- ✅ Events flowing through Kafka/Redis
- ✅ Reminders triggering correctly

### Part C: Cloud Deployment
- ✅ Deployed to cloud (AKS/GKE/OKE)
- ✅ Using managed Kafka (Confluent/Redpanda)
- ✅ CI/CD pipeline functional
- ✅ Monitoring and logging active
- ✅ Auto-scaling configured
- ✅ Production-ready

## Cost Estimates

### Oracle Cloud (OKE) - FREE
- Always Free tier: $0/month
- 4 OCPUs, 24GB RAM
- No time limit

### Azure (AKS)
- Cluster: ~$70/month
- Nodes: ~$60/month
- Services: ~$50/month
- Total: ~$180/month (after free credits)

### Google Cloud (GKE)
- Cluster: Free (Autopilot)
- Nodes: ~$50/month
- Services: ~$40/month
- Total: ~$90/month (after free credits)

### External Services
- Confluent Cloud Kafka: Free tier available
- Redpanda Cloud: Free tier available
- Managed PostgreSQL: ~$15-30/month
