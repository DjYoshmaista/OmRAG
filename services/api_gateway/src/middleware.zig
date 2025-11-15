const std = @import("std");

pub const MiddlewareContext = struct {
    allocator: std.mem.Allocator,
    request_id: []const u8,
    client_ip: []const u8,
    start_time: i64,
};

pub const MiddlewareHandler = *const fn (
    ctx: *MiddlewareContext,
    request: []const u8,
) anyerror!void;

/// Logging middleware
pub fn loggingMiddleware(ctx: *MiddlewareContext, request: []const u8) !void {
    _ = request;
    std.log.info("[{s}] Request from {s}", .{ ctx.request_id, ctx.client_ip });
}

/// Authentication middleware (placeholder)
pub fn authMiddleware(ctx: *MiddlewareContext, request: []const u8) !void {
    _ = ctx;
    _ = request;
    // TODO: Implement authentication logic
    // Check for valid API key or JWT token
}

/// CORS middleware
pub fn corsMiddleware(ctx: *MiddlewareContext, request: []const u8) !void {
    _ = ctx;
    _ = request;
    // TODO: Add CORS headers
}

/// Metrics middleware
pub fn metricsMiddleware(ctx: *MiddlewareContext, request: []const u8) !void {
    _ = request;
    const now = std.time.timestamp();
    const duration = now - ctx.start_time;
    std.log.debug("[{s}] Request took {d}ms", .{ ctx.request_id, duration });
}

test "middleware context creation" {
    const allocator = std.testing.allocator;

    const ctx = MiddlewareContext{
        .allocator = allocator,
        .request_id = "test-123",
        .client_ip = "127.0.0.1",
        .start_time = std.time.timestamp(),
    };

    try std.testing.expectEqualStrings("test-123", ctx.request_id);
}
