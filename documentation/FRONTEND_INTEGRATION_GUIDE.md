# OmRAG Frontend Integration Guide

**Version:** 1.0.0
**Last Updated:** November 25, 2025
**Status:** Production-Ready System

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [System Overview](#system-overview)
3. [Authentication & Security](#authentication--security)
4. [Core Feature Integration](#core-feature-integration)
5. [API Reference by Feature](#api-reference-by-feature)
6. [Data Models & Schemas](#data-models--schemas)
7. [Frontend Architecture Recommendations](#frontend-architecture-recommendations)
8. [Example Implementations](#example-implementations)
9. [Error Handling & Edge Cases](#error-handling--edge-cases)
10. [Performance Optimization](#performance-optimization)
11. [Monitoring & Observability](#monitoring--observability)

---

## Executive Summary

**OmRAG** (Omega-RAG) is a production-grade Retrieval-Augmented Generation (RAG) system exposing **14 microservices** across **6 tiers** with **150+ API endpoints**. This guide provides everything you need to build a modern frontend application that integrates with the OmRAG backend.

### What You Can Build

The OmRAG API enables you to create applications for:

- **AI-Powered Task Planning & Execution**: Submit problems, get LLM-generated plans, execute with tools
- **Intelligent Memory Management**: Store, retrieve, and consolidate task memories across sessions
- **Semantic Search & Retrieval**: Find similar past tasks, principles, and patterns
- **User Management & Authentication**: JWT-based auth with RBAC
- **Real-time Monitoring**: System health, metrics, and operational insights
- **Document Embedding & Search**: Generate embeddings, perform similarity search

### Quick Start

```bash
# 1. Start all services
docker-compose up -d

# 2. Create a user account
curl -X POST http://localhost:8013/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "demo_user",
    "email": "demo@example.com",
    "password": "SecurePass123!",
    "full_name": "Demo User"
  }'

# 3. Login to get JWT token
curl -X POST http://localhost:8013/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "demo_user",
    "password": "SecurePass123!"
  }'

# 4. Use the returned access_token for subsequent requests
curl -H "Authorization: Bearer <access_token>" \
  http://localhost:8010/plan
```

---

## System Overview

### Architecture at a Glance

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend Application                     │
│              (React/Vue/Angular/Svelte)                      │
└─────────────┬───────────────────────────────────────────────┘
              │
              │ HTTP/REST API
              │
┌─────────────▼───────────────────────────────────────────────┐
│                  API Gateway (Port 8080)                     │
│              Rate Limiting • Routing (Future)                │
└─────────────┬───────────────────────────────────────────────┘
              │
     ┌────────┴────────┬──────────────┬────────────┐
     │                 │              │            │
┌────▼─────┐  ┌───────▼──────┐  ┌───▼────┐  ┌───▼─────┐
│   Auth   │  │   Memory     │  │  Meta  │  │ Monitor │
│ (8013)   │  │  Services    │  │ Planner│  │ (8012)  │
└──────────┘  │ (8003-8007)  │  │ (8010) │  └─────────┘
              └──────────────┘  └────┬───┘
                                     │
                                ┌────▼─────┐
                                │ Executor │
                                │  (8011)  │
                                └──────────┘
```

### Service Tiers & Responsibilities

| Tier | Services | Ports | Purpose | Frontend Use Cases |
|------|----------|-------|---------|-------------------|
| **Security** | Auth Service | 8013 | User auth, RBAC | Login, registration, profile management |
| **Storage** | Vector Store, Working/Episodic/Semantic Memory | 8001, 8003-8005 | Data persistence | Search, retrieval, session state |
| **ML** | Embedding Service | 8002 | Text embeddings | Document similarity, search |
| **Infrastructure** | Caching, API Gateway | 8006, 8080 | Performance, routing | Transparent (backend optimization) |
| **Orchestration** | Memory Manager, Meta-Planner, Executor | 8007, 8010-8011 | Task execution | Submit tasks, view plans, track execution |
| **Intelligence** | Consolidation, Distillation | 8008-8009 | Pattern extraction, ranking | View insights, trigger analysis |
| **Monitoring** | Monitoring Aggregator | 8012 | System health | Dashboard, alerts, status pages |

### Base URLs

**Development:**
```javascript
const API_CONFIG = {
  auth: 'http://localhost:8013',
  planner: 'http://localhost:8010',
  executor: 'http://localhost:8011',
  episodicMemory: 'http://localhost:8004',
  semanticMemory: 'http://localhost:8005',
  embedding: 'http://localhost:8002',
  monitoring: 'http://localhost:8012',
  // Add others as needed
};
```

**Production:**
```javascript
const API_CONFIG = {
  baseURL: 'https://api.your-domain.com',
  // Route through API Gateway when fully implemented
};
```

---

## Authentication & Security

### Authentication Flow

OmRAG uses **JWT-based authentication** with access and refresh tokens.

#### 1. Registration

```javascript
async function registerUser(userData) {
  const response = await fetch('http://localhost:8013/api/v1/auth/register', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      username: userData.username,
      email: userData.email,
      password: userData.password,
      full_name: userData.fullName // optional
    })
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Registration failed');
  }

  const data = await response.json();
  return {
    user: data.user,
    tokens: {
      accessToken: data.access_token,
      refreshToken: data.refresh_token,
      expiresIn: data.expires_in // seconds
    }
  };
}
```

**Response:**
```json
{
  "user": {
    "user_id": "uuid-string",
    "username": "demo_user",
    "email": "demo@example.com",
    "roles": ["user"],
    "is_active": true,
    "created_at": "2025-11-25T10:00:00Z"
  },
  "access_token": "eyJhbGci...",
  "refresh_token": "eyJhbGci...",
  "token_type": "bearer",
  "expires_in": 900
}
```

#### 2. Login

```javascript
async function login(username, password) {
  const response = await fetch('http://localhost:8013/api/v1/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password })
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Login failed');
  }

  const data = await response.json();

  // Store tokens securely
  localStorage.setItem('access_token', data.access_token);
  localStorage.setItem('refresh_token', data.refresh_token);
  localStorage.setItem('token_expiry', Date.now() + data.expires_in * 1000);

  return data;
}
```

#### 3. Token Refresh

```javascript
async function refreshAccessToken() {
  const refreshToken = localStorage.getItem('refresh_token');

  const response = await fetch('http://localhost:8013/api/v1/auth/refresh', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh_token: refreshToken })
  });

  if (!response.ok) {
    // Refresh token expired, redirect to login
    localStorage.clear();
    window.location.href = '/login';
    throw new Error('Session expired');
  }

  const data = await response.json();
  localStorage.setItem('access_token', data.access_token);
  localStorage.setItem('token_expiry', Date.now() + data.expires_in * 1000);

  return data.access_token;
}
```

#### 4. Authenticated Requests

```javascript
async function authenticatedFetch(url, options = {}) {
  let accessToken = localStorage.getItem('access_token');
  const expiry = localStorage.getItem('token_expiry');

  // Refresh if token expires in < 1 minute
  if (Date.now() > expiry - 60000) {
    accessToken = await refreshAccessToken();
  }

  const response = await fetch(url, {
    ...options,
    headers: {
      ...options.headers,
      'Authorization': `Bearer ${accessToken}`,
      'Content-Type': 'application/json'
    }
  });

  // Handle 401 Unauthorized
  if (response.status === 401) {
    try {
      accessToken = await refreshAccessToken();
      // Retry request
      return fetch(url, {
        ...options,
        headers: {
          ...options.headers,
          'Authorization': `Bearer ${accessToken}`,
          'Content-Type': 'application/json'
        }
      });
    } catch (err) {
      // Redirect to login
      window.location.href = '/login';
      throw err;
    }
  }

  return response;
}
```

#### 5. Logout

```javascript
async function logout() {
  const accessToken = localStorage.getItem('access_token');

  await fetch('http://localhost:8013/api/v1/auth/logout', {
    method: 'POST',
    headers: { 'Authorization': `Bearer ${accessToken}` }
  });

  localStorage.clear();
  window.location.href = '/login';
}
```

### User Profile Management

```javascript
async function getCurrentUser() {
  const response = await authenticatedFetch('http://localhost:8013/api/v1/users/me');
  return await response.json();
}

async function changePassword(currentPassword, newPassword) {
  const response = await authenticatedFetch('http://localhost:8013/api/v1/users/me/password', {
    method: 'POST',
    body: JSON.stringify({
      current_password: currentPassword,
      new_password: newPassword
    })
  });
  return await response.json();
}
```

### Role-Based Access Control (RBAC)

**Roles:**
- `user`: Standard user (default)
- `admin`: Administrator with elevated privileges

**Admin-Only Endpoints:**
- `GET /api/v1/users` - List all users
- `GET /api/v1/users/{user_id}` - Get user by ID
- `POST /api/v1/admin/users/{user_id}/roles` - Assign roles
- `DELETE /api/v1/admin/users/{user_id}` - Delete user

```javascript
async function listUsers(limit = 50, offset = 0) {
  // Requires admin role
  const response = await authenticatedFetch(
    `http://localhost:8013/api/v1/users?limit=${limit}&offset=${offset}`
  );
  return await response.json();
}
```

---

## Core Feature Integration

### Feature 1: AI-Powered Task Planning

**User Story:** User enters a problem, system generates an execution plan using LLM with memory retrieval.

#### Step 1: Create a Plan

```javascript
async function createPlan(problemDescription, options = {}) {
  const response = await authenticatedFetch('http://localhost:8010/plan', {
    method: 'POST',
    body: JSON.stringify({
      problem: problemDescription,
      domain: options.domain || null,      // e.g., "coding", "research"
      category: options.category || null,  // e.g., "data_analysis"
      metadata: options.metadata || {}     // Custom key-value pairs
    })
  });

  if (!response.ok) {
    throw new Error('Plan generation failed');
  }

  const plan = await response.json();
  return plan;
}
```

**Request:**
```json
{
  "problem": "Analyze sales data and create a summary report",
  "domain": "business_analytics",
  "category": "data_analysis",
  "metadata": {
    "priority": "high",
    "deadline": "2025-11-30"
  }
}
```

**Response:**
```json
{
  "problem": "Analyze sales data and create a summary report",
  "strategy": "Load sales data, perform statistical analysis, generate visualizations, create summary report",
  "subtasks": [
    {
      "description": "Read sales data file",
      "tool": "file_read",
      "parameters": {
        "path": "data/sales.csv"
      },
      "expected_output": "CSV data loaded",
      "timeout": 30.0,
      "retry_count": 3
    },
    {
      "description": "Analyze sales trends",
      "tool": "analyze",
      "parameters": {
        "data": "{{step_0_output}}",
        "analysis_type": "trend"
      },
      "expected_output": "Trend analysis results",
      "timeout": 60.0,
      "retry_count": 2
    },
    {
      "description": "Generate summary report",
      "tool": "file_write",
      "parameters": {
        "path": "reports/sales_summary.md",
        "content": "{{step_1_output}}"
      },
      "expected_output": "Report written successfully",
      "timeout": 30.0,
      "retry_count": 3
    }
  ],
  "estimated_duration": 120.0,
  "confidence": 0.85,
  "grounding_context": {
    "retrieved_episodes": 3,
    "retrieved_principles": 2,
    "constraints_validated": true
  },
  "metadata": {
    "llm_provider": "openai",
    "model": "gpt-4",
    "retrieval_enabled": true
  }
}
```

#### Step 2: Validate Plan (Optional)

```javascript
async function validatePlan(plan, problem) {
  const response = await authenticatedFetch('http://localhost:8010/plan/validate', {
    method: 'POST',
    body: JSON.stringify({ plan, problem })
  });

  return await response.json();
}
```

**Response:**
```json
{
  "valid": true,
  "issues": [],
  "grounding_context": {
    "constraints_met": true,
    "feasibility_score": 0.9
  }
}
```

#### Step 3: Execute Plan

```javascript
async function executePlan(plan, sessionId = null) {
  const response = await authenticatedFetch('http://localhost:8011/execute', {
    method: 'POST',
    body: JSON.stringify({
      plan: plan,
      session_id: sessionId,
      metadata: {
        source: "frontend_app",
        timestamp: new Date().toISOString()
      }
    })
  });

  if (!response.ok) {
    throw new Error('Execution failed');
  }

  return await response.json();
}
```

**Response:**
```json
{
  "execution_id": "exec-uuid-123",
  "success": true,
  "steps": [
    {
      "step_number": 0,
      "description": "Read sales data file",
      "tool": "file_read",
      "success": true,
      "output": "CSV data with 1000 rows loaded",
      "duration": 2.5,
      "retry_count": 0
    },
    {
      "step_number": 1,
      "description": "Analyze sales trends",
      "tool": "analyze",
      "success": true,
      "output": "Upward trend: +15% YoY growth",
      "duration": 45.2,
      "retry_count": 0
    },
    {
      "step_number": 2,
      "description": "Generate summary report",
      "tool": "file_write",
      "success": true,
      "output": "Report written to reports/sales_summary.md",
      "duration": 1.8,
      "retry_count": 0
    }
  ],
  "total_duration": 49.5,
  "error": null,
  "metadata": {
    "episode_stored": true,
    "episode_id": "ep-uuid-456"
  }
}
```

#### React Component Example

```jsx
import React, { useState } from 'react';

function TaskPlanner() {
  const [problem, setProblem] = useState('');
  const [plan, setPlan] = useState(null);
  const [execution, setExecution] = useState(null);
  const [loading, setLoading] = useState(false);

  async function handleGeneratePlan() {
    setLoading(true);
    try {
      const generatedPlan = await createPlan(problem);
      setPlan(generatedPlan);
    } catch (err) {
      console.error('Plan generation failed:', err);
      alert('Failed to generate plan');
    } finally {
      setLoading(false);
    }
  }

  async function handleExecutePlan() {
    setLoading(true);
    try {
      const result = await executePlan(plan);
      setExecution(result);
    } catch (err) {
      console.error('Execution failed:', err);
      alert('Failed to execute plan');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="task-planner">
      <h2>AI Task Planner</h2>

      <textarea
        value={problem}
        onChange={(e) => setProblem(e.target.value)}
        placeholder="Describe your task or problem..."
        rows={5}
      />

      <button onClick={handleGeneratePlan} disabled={loading || !problem}>
        {loading ? 'Generating...' : 'Generate Plan'}
      </button>

      {plan && (
        <div className="plan-view">
          <h3>Generated Plan</h3>
          <p><strong>Strategy:</strong> {plan.strategy}</p>
          <p><strong>Estimated Duration:</strong> {plan.estimated_duration}s</p>
          <p><strong>Confidence:</strong> {(plan.confidence * 100).toFixed(1)}%</p>

          <h4>Subtasks ({plan.subtasks.length}):</h4>
          <ol>
            {plan.subtasks.map((subtask, idx) => (
              <li key={idx}>
                <strong>{subtask.tool}:</strong> {subtask.description}
              </li>
            ))}
          </ol>

          <button onClick={handleExecutePlan} disabled={loading}>
            {loading ? 'Executing...' : 'Execute Plan'}
          </button>
        </div>
      )}

      {execution && (
        <div className="execution-results">
          <h3>Execution Results</h3>
          <p>
            <strong>Status:</strong>{' '}
            <span className={execution.success ? 'success' : 'error'}>
              {execution.success ? 'Success' : 'Failed'}
            </span>
          </p>
          <p><strong>Duration:</strong> {execution.total_duration.toFixed(2)}s</p>

          <h4>Steps:</h4>
          {execution.steps.map((step, idx) => (
            <div key={idx} className="step">
              <strong>Step {step.step_number + 1}:</strong> {step.description}
              <br />
              <em>Output:</em> {step.output}
              <br />
              <em>Duration:</em> {step.duration.toFixed(2)}s
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default TaskPlanner;
```

---

### Feature 2: Memory & Search

**User Story:** User searches for past tasks, similar problems, or learned principles.

#### Search Episodes (Past Tasks)

```javascript
async function searchEpisodes(query, options = {}) {
  const response = await authenticatedFetch('http://localhost:8004/episodes/search', {
    method: 'POST',
    body: JSON.stringify({
      query_text: query,
      top_k: options.limit || 10,
      filters: {
        success_only: options.successOnly || false,
        domain: options.domain || null,
        category: options.category || null,
        min_quality_score: options.minQuality || 0.0
      }
    })
  });

  const data = await response.json();
  return data.results;
}
```

**Response:**
```json
{
  "results": [
    {
      "episode_id": "ep-123",
      "problem": {
        "text": "Analyze customer churn data",
        "domain": "business_analytics",
        "category": "data_analysis",
        "difficulty": 7
      },
      "outcome": {
        "success": true,
        "final_result": "Identified key churn factors",
        "error": null
      },
      "quality_score": 0.92,
      "timestamp": "2025-11-20T14:30:00Z",
      "similarity_score": 0.87,
      "metadata": {
        "execution_time": 120.5,
        "tools_used": ["file_read", "analyze", "file_write"]
      }
    }
  ],
  "count": 1
}
```

#### Search Principles (Learned Patterns)

```javascript
async function searchPrinciples(query, options = {}) {
  const response = await authenticatedFetch('http://localhost:8005/principles/search', {
    method: 'POST',
    body: JSON.stringify({
      query_text: query,
      top_k: options.limit || 10,
      domain: options.domain || null,
      category: options.category || null,
      min_confidence: options.minConfidence || 0.7
    })
  });

  const data = await response.json();
  return data.results;
}
```

**Response:**
```json
{
  "results": [
    {
      "principle_id": "prin-456",
      "title": "Data Analysis Best Practices",
      "description": "When analyzing time-series data, always check for seasonality and trends before applying statistical models. Use visualization to identify outliers.",
      "domain": "data_analysis",
      "category": "methodology",
      "confidence": 0.89,
      "usage_count": 15,
      "source_episodes": ["ep-101", "ep-203", "ep-305"],
      "created_at": "2025-11-15T10:00:00Z",
      "last_used": "2025-11-24T16:45:00Z"
    }
  ],
  "count": 1
}
```

#### Get Episode Details

```javascript
async function getEpisode(episodeId) {
  const response = await authenticatedFetch(`http://localhost:8004/episodes/${episodeId}`);
  return await response.json();
}
```

#### React Search Component

```jsx
function MemorySearch() {
  const [query, setQuery] = useState('');
  const [searchType, setSearchType] = useState('episodes'); // or 'principles'
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);

  async function handleSearch() {
    setLoading(true);
    try {
      const data = searchType === 'episodes'
        ? await searchEpisodes(query, { limit: 20 })
        : await searchPrinciples(query, { limit: 20 });
      setResults(data);
    } catch (err) {
      console.error('Search failed:', err);
      alert('Search failed');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="memory-search">
      <h2>Search Memory</h2>

      <select value={searchType} onChange={(e) => setSearchType(e.target.value)}>
        <option value="episodes">Past Tasks</option>
        <option value="principles">Learned Principles</option>
      </select>

      <input
        type="text"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder="Search..."
      />

      <button onClick={handleSearch} disabled={loading || !query}>
        Search
      </button>

      {results.length > 0 && (
        <div className="results">
          <h3>Results ({results.length})</h3>
          {searchType === 'episodes' ? (
            results.map((ep) => (
              <div key={ep.episode_id} className="result-card">
                <h4>{ep.problem.text}</h4>
                <p>Domain: {ep.problem.domain} | Quality: {(ep.quality_score * 100).toFixed(0)}%</p>
                <p>Similarity: {(ep.similarity_score * 100).toFixed(0)}%</p>
                <p>{ep.outcome.success ? '✓ Success' : '✗ Failed'}</p>
              </div>
            ))
          ) : (
            results.map((prin) => (
              <div key={prin.principle_id} className="result-card">
                <h4>{prin.title}</h4>
                <p>{prin.description}</p>
                <p>Confidence: {(prin.confidence * 100).toFixed(0)}% | Used {prin.usage_count} times</p>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
}
```

---

### Feature 3: Document Embedding & Similarity

**User Story:** User uploads documents, generates embeddings, performs similarity search.

#### Generate Embeddings

```javascript
async function generateEmbeddings(texts) {
  const response = await fetch('http://localhost:8002/embed', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      texts: Array.isArray(texts) ? texts : [texts]
    })
  });

  const data = await response.json();
  return data.embeddings;
}
```

#### Compute Similarity

```javascript
async function computeSimilarity(embedding1, embedding2OrMultiple) {
  const response = await fetch('http://localhost:8002/similarity', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      embedding1: embedding1,
      embeddings2: Array.isArray(embedding2OrMultiple[0])
        ? embedding2OrMultiple
        : [embedding2OrMultiple]
    })
  });

  const data = await response.json();
  return data.similarities || [data.similarity];
}
```

#### Insert into Vector Store

```javascript
async function insertDocuments(collectionName, documents) {
  // 1. Generate embeddings
  const texts = documents.map(doc => doc.text);
  const embeddings = await generateEmbeddings(texts);

  // 2. Insert into vector store
  const response = await fetch('http://localhost:8001/vectors/insert', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      collection: collectionName,
      vectors: embeddings,
      ids: documents.map(doc => doc.id),
      metadata: documents.map(doc => doc.metadata || {})
    })
  });

  return await response.json();
}
```

#### Search Vector Store

```javascript
async function searchDocuments(collectionName, queryText, topK = 10) {
  // 1. Generate query embedding
  const [queryEmbedding] = await generateEmbeddings(queryText);

  // 2. Search vectors
  const response = await fetch('http://localhost:8001/vectors/search', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      collection: collectionName,
      vectors: [queryEmbedding],
      top_k: topK
    })
  });

  const data = await response.json();
  return data.results[0]; // Returns array of {id, distance, metadata}
}
```

---

### Feature 4: System Monitoring & Health

**User Story:** Admin views system health, service status, and metrics.

#### Get System Overview

```javascript
async function getSystemOverview() {
  const response = await fetch('http://localhost:8012/api/v1/overview');
  return await response.json();
}
```

**Response:**
```json
{
  "system_health": "healthy",
  "tiers": {
    "storage": {"status": "healthy", "service_count": 4},
    "ml": {"status": "healthy", "service_count": 1},
    "orchestration": {"status": "healthy", "service_count": 3}
  },
  "services": {
    "auth-service": {"status": "healthy", "tier": "security"},
    "vector-store-service": {"status": "healthy", "tier": "storage"}
  }
}
```

#### Get Service Health

```javascript
async function getServiceHealth(serviceName) {
  const response = await fetch(`http://localhost:8012/api/v1/services/${serviceName}`);
  return await response.json();
}
```

#### Get Actionable Events

```javascript
async function getActionableEvents(windowMinutes = 60) {
  const response = await fetch(
    `http://localhost:8012/api/v1/events/actionable?window_minutes=${windowMinutes}`
  );
  return await response.json();
}
```

#### Monitoring Dashboard Component

```jsx
function MonitoringDashboard() {
  const [overview, setOverview] = useState(null);
  const [events, setEvents] = useState([]);

  useEffect(() => {
    async function fetchData() {
      const [overviewData, eventsData] = await Promise.all([
        getSystemOverview(),
        getActionableEvents(60)
      ]);
      setOverview(overviewData);
      setEvents(eventsData.events || []);
    }

    fetchData();
    const interval = setInterval(fetchData, 30000); // Refresh every 30s
    return () => clearInterval(interval);
  }, []);

  if (!overview) return <div>Loading...</div>;

  return (
    <div className="monitoring-dashboard">
      <h2>System Health</h2>

      <div className={`health-badge ${overview.system_health}`}>
        {overview.system_health.toUpperCase()}
      </div>

      <h3>Service Tiers</h3>
      {Object.entries(overview.tiers).map(([tier, info]) => (
        <div key={tier} className="tier-card">
          <strong>{tier}:</strong> {info.status} ({info.service_count} services)
        </div>
      ))}

      <h3>Recent Events</h3>
      {events.length === 0 ? (
        <p>No actionable events</p>
      ) : (
        events.map((event, idx) => (
          <div key={idx} className="event-card">
            <strong>{event.type}:</strong> {event.message}
            <br />
            <em>{new Date(event.timestamp).toLocaleString()}</em>
          </div>
        ))
      )}
    </div>
  );
}
```

---

### Feature 5: Working Memory (Session State)

**User Story:** Store and retrieve session-specific data during task execution.

```javascript
const sessionId = 'user-session-123'; // Generate per user session

async function setSessionData(key, value, ttl = 3600) {
  const response = await fetch('http://localhost:8003/set', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      session_id: sessionId,
      key: key,
      value: JSON.stringify(value),
      ttl: ttl // seconds
    })
  });
  return await response.json();
}

async function getSessionData(key) {
  const response = await fetch('http://localhost:8003/get', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      session_id: sessionId,
      key: key
    })
  });

  const data = await response.json();
  return data.value ? JSON.parse(data.value) : null;
}

async function getAllSessionData() {
  const response = await fetch('http://localhost:8003/get_all', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id: sessionId })
  });

  const data = await response.json();
  const parsed = {};
  for (const [key, value] of Object.entries(data.values || {})) {
    parsed[key] = JSON.parse(value);
  }
  return parsed;
}

async function clearSession() {
  const response = await fetch('http://localhost:8003/clear', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id: sessionId })
  });
  return await response.json();
}
```

**Use Cases:**
- Store conversation context
- Cache intermediate results
- Track user preferences
- Maintain multi-step workflow state

---

## Data Models & Schemas

### Episode Schema

```typescript
interface Episode {
  episode_id: string;
  problem: {
    text: string;
    domain: string;
    category: string;
    difficulty: number; // 1-10
  };
  plan: {
    strategy: string;
    subtasks: SubTask[];
  };
  trajectory: {
    steps: ExecutionStep[];
  };
  outcome: {
    success: boolean;
    final_result: string;
    error: string | null;
  };
  quality_score: number; // 0.0-1.0
  timestamp: string; // ISO 8601
  metadata: Record<string, string>;
}

interface SubTask {
  description: string;
  tool: string;
  parameters: Record<string, any>;
  expected_output: string;
  timeout: number;
  retry_count: number;
}

interface ExecutionStep {
  step_number: number;
  description: string;
  tool: string;
  success: boolean;
  output: string;
  duration: number;
  retry_count: number;
}
```

### Principle Schema

```typescript
interface Principle {
  principle_id: string;
  title: string;
  description: string;
  domain: string;
  category: string;
  source_episodes: string[];
  confidence: number; // 0.0-1.0
  usage_count: number;
  created_at: string;
  last_used: string;
  metadata: Record<string, string>;
}
```

### User Schema

```typescript
interface User {
  user_id: string;
  username: string;
  email: string;
  full_name?: string;
  roles: string[]; // ["user", "admin"]
  is_active: boolean;
  created_at: string;
  last_login?: string;
}
```

### Plan Schema

```typescript
interface Plan {
  problem: string;
  strategy: string;
  subtasks: SubTask[];
  estimated_duration: number;
  confidence: number;
  grounding_context: {
    retrieved_episodes: number;
    retrieved_principles: number;
    constraints_validated: boolean;
  };
  metadata: Record<string, any>;
}
```

---

## Frontend Architecture Recommendations

### Recommended Tech Stack

**Framework Options:**
- **React** + TypeScript + React Query (data fetching)
- **Vue 3** + TypeScript + Pinia (state management)
- **Svelte** + TypeScript + SvelteKit
- **Next.js** (React) for SSR/SSG

**State Management:**
- React Query / TanStack Query (server state)
- Zustand / Redux Toolkit (client state)
- Context API (simple cases)

**UI Libraries:**
- Tailwind CSS (styling)
- shadcn/ui or Chakra UI (components)
- Recharts or Chart.js (visualizations)

**HTTP Client:**
- Axios with interceptors
- Native fetch with wrapper

### Folder Structure

```
src/
├── api/
│   ├── auth.ts          # Auth API calls
│   ├── planner.ts       # Planner API calls
│   ├── executor.ts      # Executor API calls
│   ├── memory.ts        # Memory services API calls
│   ├── embedding.ts     # Embedding service API calls
│   ├── monitoring.ts    # Monitoring API calls
│   └── client.ts        # Base HTTP client with auth
├── components/
│   ├── auth/
│   │   ├── LoginForm.tsx
│   │   ├── RegisterForm.tsx
│   │   └── ProtectedRoute.tsx
│   ├── tasks/
│   │   ├── TaskPlanner.tsx
│   │   ├── PlanViewer.tsx
│   │   └── ExecutionTracker.tsx
│   ├── memory/
│   │   ├── MemorySearch.tsx
│   │   ├── EpisodeCard.tsx
│   │   └── PrincipleCard.tsx
│   ├── monitoring/
│   │   ├── HealthDashboard.tsx
│   │   ├── ServiceStatus.tsx
│   │   └── EventLog.tsx
│   └── common/
│       ├── Navbar.tsx
│       ├── Sidebar.tsx
│       └── LoadingSpinner.tsx
├── hooks/
│   ├── useAuth.ts       # Authentication hook
│   ├── usePlanner.ts    # Planning operations
│   ├── useMemory.ts     # Memory operations
│   └── useWebSocket.ts  # Future real-time updates
├── contexts/
│   ├── AuthContext.tsx  # Auth state
│   └── ThemeContext.tsx # Theme state
├── types/
│   ├── api.ts           # API types
│   ├── models.ts        # Data models
│   └── index.ts
├── utils/
│   ├── formatters.ts    # Date, number formatters
│   ├── validators.ts    # Input validation
│   └── constants.ts     # API URLs, config
├── pages/
│   ├── Login.tsx
│   ├── Dashboard.tsx
│   ├── TaskPlanner.tsx
│   ├── MemoryExplorer.tsx
│   ├── Monitoring.tsx
│   └── Profile.tsx
└── App.tsx
```

### API Client Setup

```typescript
// src/api/client.ts
import axios from 'axios';

const API_BASE = {
  auth: 'http://localhost:8013',
  planner: 'http://localhost:8010',
  executor: 'http://localhost:8011',
  episodicMemory: 'http://localhost:8004',
  semanticMemory: 'http://localhost:8005',
  embedding: 'http://localhost:8002',
  monitoring: 'http://localhost:8012'
};

// Create axios instance with auth interceptor
export const createApiClient = (baseURL: string) => {
  const client = axios.create({ baseURL });

  // Request interceptor: Add auth token
  client.interceptors.request.use((config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  });

  // Response interceptor: Handle token refresh
  client.interceptors.response.use(
    (response) => response,
    async (error) => {
      const originalRequest = error.config;

      if (error.response?.status === 401 && !originalRequest._retry) {
        originalRequest._retry = true;

        try {
          const refreshToken = localStorage.getItem('refresh_token');
          const { data } = await axios.post(`${API_BASE.auth}/api/v1/auth/refresh`, {
            refresh_token: refreshToken
          });

          localStorage.setItem('access_token', data.access_token);
          originalRequest.headers.Authorization = `Bearer ${data.access_token}`;

          return client(originalRequest);
        } catch (refreshError) {
          // Redirect to login
          localStorage.clear();
          window.location.href = '/login';
          return Promise.reject(refreshError);
        }
      }

      return Promise.reject(error);
    }
  );

  return client;
};

export const authClient = createApiClient(API_BASE.auth);
export const plannerClient = createApiClient(API_BASE.planner);
export const executorClient = createApiClient(API_BASE.executor);
export const memoryClient = createApiClient(API_BASE.episodicMemory);
export const embeddingClient = createApiClient(API_BASE.embedding);
export const monitoringClient = createApiClient(API_BASE.monitoring);
```

### Custom Hooks

```typescript
// src/hooks/useAuth.ts
import { useState, useEffect, createContext, useContext } from 'react';
import { authClient } from '../api/client';

interface AuthContextType {
  user: User | null;
  login: (username: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  isAuthenticated: boolean;
  loading: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadUser() {
      const token = localStorage.getItem('access_token');
      if (token) {
        try {
          const { data } = await authClient.get('/api/v1/users/me');
          setUser(data);
        } catch (err) {
          localStorage.clear();
        }
      }
      setLoading(false);
    }
    loadUser();
  }, []);

  async function login(username: string, password: string) {
    const { data } = await authClient.post('/api/v1/auth/login', {
      username,
      password
    });

    localStorage.setItem('access_token', data.access_token);
    localStorage.setItem('refresh_token', data.refresh_token);
    setUser(data.user);
  }

  async function logout() {
    await authClient.post('/api/v1/auth/logout');
    localStorage.clear();
    setUser(null);
  }

  return (
    <AuthContext.Provider value={{
      user,
      login,
      logout,
      isAuthenticated: !!user,
      loading
    }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
}
```

```typescript
// src/hooks/usePlanner.ts
import { useMutation, useQuery } from '@tanstack/react-query';
import { plannerClient, executorClient } from '../api/client';

export function usePlanner() {
  const createPlanMutation = useMutation({
    mutationFn: async (problem: string) => {
      const { data } = await plannerClient.post('/plan', { problem });
      return data;
    }
  });

  const executePlanMutation = useMutation({
    mutationFn: async (plan: Plan) => {
      const { data } = await executorClient.post('/execute', { plan });
      return data;
    }
  });

  return {
    createPlan: createPlanMutation.mutate,
    executePlan: executePlanMutation.mutate,
    isCreatingPlan: createPlanMutation.isPending,
    isExecuting: executePlanMutation.isPending,
    planData: createPlanMutation.data,
    executionData: executePlanMutation.data
  };
}
```

---

## Error Handling & Edge Cases

### Common Error Responses

```typescript
interface ErrorResponse {
  error: string;
  detail?: string;
  error_code?: string;
}
```

### HTTP Status Codes

| Code | Meaning | Frontend Action |
|------|---------|----------------|
| 200 | Success | Display result |
| 201 | Created | Display success message |
| 400 | Bad Request | Show validation errors |
| 401 | Unauthorized | Refresh token or redirect to login |
| 403 | Forbidden | Show "Access Denied" message |
| 404 | Not Found | Show "Resource not found" |
| 429 | Rate Limited | Retry after delay, show warning |
| 500 | Server Error | Show error, retry with exponential backoff |

### Error Handling Utility

```typescript
export class ApiError extends Error {
  constructor(
    public status: number,
    public message: string,
    public detail?: string,
    public code?: string
  ) {
    super(message);
  }
}

export async function handleApiResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new ApiError(
      response.status,
      error.error || 'Request failed',
      error.detail,
      error.error_code
    );
  }
  return response.json();
}

// Usage
try {
  const plan = await createPlan(problem);
} catch (err) {
  if (err instanceof ApiError) {
    if (err.status === 401) {
      // Handle auth error
    } else if (err.status === 429) {
      // Handle rate limit
    } else {
      // Generic error
      alert(`Error: ${err.message}`);
    }
  }
}
```

### Retry Logic

```typescript
async function retryWithBackoff<T>(
  fn: () => Promise<T>,
  maxRetries = 3,
  baseDelay = 1000
): Promise<T> {
  for (let i = 0; i < maxRetries; i++) {
    try {
      return await fn();
    } catch (err) {
      if (i === maxRetries - 1) throw err;

      const delay = baseDelay * Math.pow(2, i);
      await new Promise(resolve => setTimeout(resolve, delay));
    }
  }
  throw new Error('Max retries exceeded');
}
```

---

## Performance Optimization

### 1. Request Batching

```typescript
// Batch multiple episode retrievals
async function batchGetEpisodes(episodeIds: string[]) {
  // If API supports batch get, use it
  // Otherwise, use Promise.all
  const episodes = await Promise.all(
    episodeIds.map(id => getEpisode(id))
  );
  return episodes;
}
```

### 2. Caching Strategy

```typescript
import { useQuery } from '@tanstack/react-query';

function useEpisode(episodeId: string) {
  return useQuery({
    queryKey: ['episode', episodeId],
    queryFn: () => getEpisode(episodeId),
    staleTime: 5 * 60 * 1000, // 5 minutes
    cacheTime: 10 * 60 * 1000  // 10 minutes
  });
}
```

### 3. Pagination

```typescript
function useEpisodes(page = 0, limit = 20) {
  return useQuery({
    queryKey: ['episodes', page, limit],
    queryFn: async () => {
      const { data } = await memoryClient.post('/episodes/search', {
        query_text: '',
        top_k: limit,
        offset: page * limit
      });
      return data;
    }
  });
}
```

### 4. Debouncing Search

```typescript
import { useState, useEffect } from 'react';
import { debounce } from 'lodash';

function SearchInput() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);

  const debouncedSearch = debounce(async (q: string) => {
    if (q.length >= 3) {
      const data = await searchEpisodes(q);
      setResults(data);
    }
  }, 300);

  useEffect(() => {
    debouncedSearch(query);
  }, [query]);

  return (
    <input
      value={query}
      onChange={(e) => setQuery(e.target.value)}
      placeholder="Search..."
    />
  );
}
```

---

## Monitoring & Observability

### Health Check Component

```typescript
function useServiceHealth() {
  return useQuery({
    queryKey: ['health', 'overview'],
    queryFn: async () => {
      const { data } = await monitoringClient.get('/api/v1/overview');
      return data;
    },
    refetchInterval: 30000 // Refresh every 30s
  });
}
```

### Error Tracking Integration

```typescript
// src/utils/errorTracking.ts
import * as Sentry from '@sentry/react';

export function initErrorTracking() {
  Sentry.init({
    dsn: 'YOUR_SENTRY_DSN',
    environment: process.env.NODE_ENV,
    integrations: [new Sentry.BrowserTracing()],
    tracesSampleRate: 1.0
  });
}

export function captureApiError(error: ApiError, context?: Record<string, any>) {
  Sentry.captureException(error, {
    tags: {
      api_status: error.status,
      error_code: error.code
    },
    contexts: {
      api: context
    }
  });
}
```

---

## Conclusion

This guide provides comprehensive integration patterns for all OmRAG services. Key takeaways:

1. **Authentication**: JWT-based with auto-refresh
2. **Core Features**: Task planning, execution, memory search, embeddings
3. **Error Handling**: Robust retry logic, status code handling
4. **Performance**: Caching, batching, pagination
5. **Monitoring**: Real-time health checks, event tracking

### Next Steps for Frontend Development

1. **Set up project structure** with recommended tech stack
2. **Implement authentication** flows (login, register, token refresh)
3. **Build core features**:
   - Task planner interface
   - Memory search and exploration
   - Execution tracker
4. **Add monitoring dashboard** for system health
5. **Implement error boundaries** and retry logic
6. **Add tests** (unit, integration, E2E)
7. **Optimize performance** with caching and lazy loading
8. **Deploy** to production environment

### Resources

- **API Documentation**: `/home/yosh/gitrepos/OmRAG/documentation/COMPREHENSIVE_REFERENCE.md`
- **Architecture**: `/home/yosh/gitrepos/OmRAG/documentation/ARCHITECTURE.md`
- **Service READMEs**: `/home/yosh/gitrepos/OmRAG/services/*/README.md`
- **Docker Compose**: `/home/yosh/gitrepos/OmRAG/docker-compose.yml`

---

**Document Version:** 1.0.0
**Generated:** November 25, 2025
**Maintainer:** OmRAG Development Team
