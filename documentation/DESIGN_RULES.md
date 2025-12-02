## Key Design Decisions

### Why Zig?
- Zero-cost abstractions for hot paths (vector/matrix ops)
- Manual memory control for predictable performance
- C interop for BLAS/LAPACK integration potential
- Compile-time safety without runtime overhead

### Why Protocol Buffers?
- Cross-language support (Python, Zig, Go, C++)
- Schema evolution and version compatibility
- Efficient binary serialization
- Strong typing with code generation

### Microservices Rationale
- Independent scaling of services (planned architecture)
- Technology diversity (right tool per service)
- Fault isolation with circuit breakers
- Parallel development of components

## Common Patterns

### Zig Error Handling
All fallible operations return error unions. Always handle or propagate errors:
```zig
const result = try operation_that_might_fail();
```

### Vector Operations
Caller owns memory for vectors. Use arena allocator for batches:
```zig
var arena = std.heap.ArenaAllocator.init(allocator);
defer arena.deinit();
const vectors = try allocate_vectors(arena.allocator());
```

### Protocol Buffer Optional Fields
Use helper functions to handle proto3 optional field pattern:
```python
from shared.schemas.python.filter_helpers import create_episode_filter
filter = create_episode_filter(min_reward=0.5)  # Only sets fields provided
```

### Connection Pool Usage
Always use async context manager:
```python
manager = get_pool_manager()
async with manager.get_redis_connection("pool_name") as conn:
    await conn.set("key", "value")
```

### Authentication with Middleware
Protect service endpoints using AuthMiddleware:
```python
from shared.utils.python import AuthMiddleware, public, require_role

# Setup middleware
auth_middleware = AuthMiddleware(auth_service_url="http://localhost:8013")
app.middlewares.append(auth_middleware.middleware)

# Mark public endpoints
@public
async def health_check(request):
    return web.json_response({"status": "healthy"})

# Require authentication
@require_role("admin")
async def admin_endpoint(self, request):
    user_id = request['user_id']  # Available in request context
    return web.json_response({"admin_action": "completed"})
```

### Service-to-Service Authentication
Use ServiceAuth helper for inter-service calls:
```python
from shared.utils.python import ServiceAuth

service_auth = ServiceAuth(
    auth_service_url="http://localhost:8013",
    service_name="my-service",
    service_secret="CHANGE_THIS_SERVICE_SECRET"
)

async with httpx.AsyncClient() as client:
    headers = await service_auth.get_auth_headers()
    response = await client.get(
        "http://other-service:8001/api/endpoint",
        headers=headers
    )
```

## Performance Considerations

- Vector operations are optimized for batch processing - prefer `batchCosineSimilarity` over loops
- Distance computation uses squared distances where possible to avoid sqrt
- Matrix operations use row-major storage for cache efficiency
- Connection pools maintain minimum connections for latency reduction
- Circuit breakers prevent cascade failures under load
