# Episodic Memory Service

Long-term storage and retrieval of complete task execution episodes using Milvus vector database and Protocol Buffers.

## Features

- **Complete Episode Storage**: Stores problem, plan, trajectory, outcome, and metadata
- **Automatic Embedding**: Generates embeddings from episode text for similarity search
- **Similarity Search**: Find similar past episodes based on semantic similarity
- **Rich Filtering**: Filter by success, category, domain, reward, date range
- **Protocol Buffer Integration**: Uses Episode schema for structured storage
- **Statistics**: Track success rates and collection metrics
- **HTTP API**: RESTful API for all operations

## What is an Episode?

An episode represents a complete task execution trajectory:

- **Problem**: Description, category, difficulty, domain, context
- **Plan**: Strategy, subtasks, estimated duration, confidence
- **Trajectory**: Execution steps, duration, tool calls, retries
- **Outcome**: Success/failure, result, reward (-1.0 to 1.0), quality score
- **Metadata**: Tags, session ID, archived status
- **Embedding**: Vector representation for similarity search

## Installation

```bash
cd services/episodic_memory_service
pip install -r requirements.txt
```

## Configuration

Create a `.env` file:

```env
EPISODIC_MEMORY_HOST=0.0.0.0
EPISODIC_MEMORY_PORT=8004
EPISODIC_MEMORY_MILVUS__HOST=localhost
EPISODIC_MEMORY_MILVUS__PORT=19530
EPISODIC_MEMORY_COLLECTION__NAME=episodes
EPISODIC_MEMORY_COLLECTION__DIMENSION=768
EPISODIC_MEMORY_EMBEDDING__MODEL_NAME=sentence-transformers/all-mpnet-base-v2
EPISODIC_MEMORY_DEFAULT_TOP_K=10
EPISODIC_MEMORY_LOG_LEVEL=INFO
```

## Running

```bash
# Start Milvus first
docker run -d -p 19530:19530 milvusdb/milvus:latest

# Start the service
python main.py
```

## API Endpoints

### Health Check
```http
GET /health
```

### Store Episode
```http
POST /episodes
Content-Type: application/json

{
  "id": "episode-123",
  "problem": {
    "description": "Implement user authentication",
    "category": "coding",
    "difficulty": 7,
    "domain": "backend"
  },
  "plan": {
    "strategy": "Use JWT tokens with bcrypt hashing",
    "subtasks": [...]
  },
  "trajectory": {
    "steps": [...]
  },
  "outcome": {
    "success": true,
    "reward": 0.85,
    "quality_score": 0.9
  }
}
```

### Get Episode
```http
GET /episodes/{id}
```

### Search Episodes
```http
POST /episodes/search
Content-Type: application/json

{
  "query_text": "user authentication with JWT",
  "top_k": 5,
  "filters": {
    "success_only": true,
    "categories": ["coding"],
    "min_reward": 0.7
  }
}
```

Or search with pre-computed embedding:
```http
POST /episodes/search
Content-Type: application/json

{
  "query_embedding": [0.1, 0.2, ...],
  "top_k": 10
}
```

### Delete Episode
```http
DELETE /episodes/{id}
```

### Get Statistics
```http
GET /statistics
```

Response:
```json
{
  "total_episodes": 1234,
  "successful_episodes": 1050,
  "success_rate": 0.85,
  "collection_name": "episodes",
  "dimension": 768
}
```

## Architecture

```
episodic_memory_service/
├── config.py           # Configuration management
├── episodic_memory.py  # Core Milvus + Episode integration
├── main.py             # HTTP service
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

## Data Schema

Stored in Milvus:
- `id` (VARCHAR): Unique episode identifier
- `embedding` (FLOAT_VECTOR): Episode embedding
- `problem_description` (VARCHAR): Problem text
- `outcome_success` (BOOL): Success flag
- `outcome_reward` (FLOAT): Reward score
- `category` (VARCHAR): Task category
- `domain` (VARCHAR): Domain
- `created_at` (INT64): Timestamp
- `serialized_episode` (VARCHAR): Full Episode protobuf (hex-encoded)

## Use Cases

Episodic Memory is used for:
- **Few-Shot Learning**: Retrieve similar past episodes for context
- **Pattern Recognition**: Identify successful strategies
- **Failure Analysis**: Learn from past failures
- **Meta-Learning**: Improve planning based on history
- **Consolidation**: Source for semantic memory principles

## Integration with Other Services

- **Meta-Planner**: Retrieves similar episodes for planning
- **Executor**: Stores completed episodes
- **Consolidation Service**: Clusters episodes into principles
- **Memory Manager**: Decides what to consolidate

## Performance Considerations

- Automatic embedding generation using sentence-transformers
- Milvus IVF_FLAT index for fast similarity search
- Protocol Buffer serialization for efficient storage
- Batch operations supported (future)
- Embeddings cached in Milvus for fast retrieval

## Dependencies

- **pymilvus**: Milvus Python SDK
- **sentence-transformers**: Embedding generation
- **protobuf**: Episode schema
- **aiohttp**: Async HTTP server
- **pydantic**: Configuration validation
- **structlog**: Structured logging

## Future Enhancements

- [ ] Batch insertion of episodes
- [ ] Incremental embedding updates
- [ ] Episode clustering for consolidation
- [ ] Time-decay for relevance scoring
- [ ] Multi-collection support (per domain)
- [ ] Episode versioning
- [ ] Automatic archiving of old episodes
- [ ] Prometheus metrics
- [ ] Distributed tracing
