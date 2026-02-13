# API Gateway Dockerfile (Zig)
# Multi-stage build for production deployment

# Stage 1: Builder
FROM alpine:3.18 as builder

# Install Zig compiler
RUN apk add --no-cache \
    wget \
    xz \
    && wget https://ziglang.org/download/0.11.0/zig-linux-x86_64-0.11.0.tar.xz \
    && tar -xf zig-linux-x86_64-0.11.0.tar.xz \
    && mv zig-linux-x86_64-0.11.0 /usr/local/zig \
    && ln -s /usr/local/zig/zig /usr/local/bin/zig

WORKDIR /build

# Copy source code
COPY build.zig build.zig.zon ./
COPY src/ ./src/

# Build the application (optimize for size)
RUN zig build -Doptimize=ReleaseSmall -Dstrip=true

# Stage 2: Runtime
FROM alpine:3.18

WORKDIR /app

# Install runtime dependencies
RUN apk add --no-cache \
    libstdc++ \
    && adduser -D -u 1000 gatewayuser

# Copy binary from builder
COPY --from=builder /build/zig-out/bin/api_gateway /app/api_gateway

# Set ownership
RUN chown -R gatewayuser:gatewayuser /app

USER gatewayuser

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD wget --no-verbose --tries=1 --spider http://localhost:8000/health || exit 1

# Run service
CMD ["./api_gateway"]
