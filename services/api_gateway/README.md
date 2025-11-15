# API Gateway Service

The API Gateway serves as the entry point for all Omega-RAG services. It provides routing, rate limiting, authentication, and request/response handling.

## Features

- **HTTP Request Routing**: Route requests to appropriate backend services
- **Rate Limiting**: Token bucket algorithm with configurable limits per client IP
- **Middleware Support**: Logging, authentication, CORS, and metrics
- **Configuration**: File-based and environment variable configuration
- **Performance**: Written in Zig for maximum efficiency

## Building

```bash
cd services/api_gateway
zig build
```

## Running

```bash
# Run with defaults (localhost:8080)
zig build run

# Run tests
zig build test
```

## Configuration

Default configuration:
- Host: `127.0.0.1`
- Port: `8080`
- Rate Limit: 100 requests/minute per IP
- Burst Size: 20 requests

## Architecture

```
api_gateway/
├── build.zig         # Build configuration
├── build.zig.zon     # Package dependencies
└── src/
    ├── main.zig           # Entry point and ApiGateway struct
    ├── config.zig         # Configuration management
    ├── router.zig         # HTTP routing logic
    ├── rate_limiter.zig   # Token bucket rate limiter
    └── middleware.zig     # Request middleware chain
```

## Usage

The API Gateway will:
1. Listen for incoming HTTP connections
2. Apply rate limiting based on client IP
3. Route requests to appropriate handlers
4. Apply middleware (logging, auth, metrics)
5. Return responses to clients

## Integration with Other Services

The gateway will proxy requests to:
- Vector Store Service
- Embedding Service
- Working Memory Service
- Episodic Memory Service
- Semantic Memory Service
- Meta-Planner Service
- Executor Service

## Future Enhancements

- [ ] JWT authentication
- [ ] API key validation
- [ ] Request validation
- [ ] Response caching
- [ ] Circuit breaker pattern
- [ ] Distributed tracing integration
- [ ] Prometheus metrics export
- [ ] WebSocket support
- [ ] gRPC support
