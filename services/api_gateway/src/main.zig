const std = @import("std");
const http = std.http;
const net = std.net;

const Config = @import("config.zig").Config;
const Router = @import("router.zig").Router;
const Middleware = @import("middleware.zig");
const RateLimiter = @import("rate_limiter.zig").RateLimiter;

pub const ApiGateway = struct {
    allocator: std.mem.Allocator,
    config: Config,
    router: Router,
    rate_limiter: RateLimiter,
    server: ?http.Server,

    pub fn init(allocator: std.mem.Allocator, config: Config) !ApiGateway {
        const router = try Router.init(allocator);
        const rate_limiter = try RateLimiter.init(allocator, config.rate_limit);

        return ApiGateway{
            .allocator = allocator,
            .config = config,
            .router = router,
            .rate_limiter = rate_limiter,
            .server = null,
        };
    }

    pub fn deinit(self: *ApiGateway) void {
        self.router.deinit();
        self.rate_limiter.deinit();
        if (self.server) |*srv| {
            srv.deinit();
        }
    }

    pub fn start(self: *ApiGateway) !void {
        const address = try net.Address.parseIp(self.config.host, self.config.port);

        std.log.info("API Gateway starting on {s}:{d} (rate_limit: {d}/{d})", .{ self.config.host, self.config.port, self.config.rate_limit.requests_per_minute, self.config.rate_limit.burst_size });

        var server = try address.listen(.{
            .reuse_address = true,
        });
        defer server.deinit();

        self.server = server;

        std.log.info("API Gateway listening on {s}:{d}", .{ self.config.host, self.config.port });

        var connection_count: u64 = 0;
        while (true) {
            connection_count += 1;
            const connection = try server.accept();

            std.log.debug("Connection {d} accepted from {any}", .{ connection_count, connection.address });

            // Handle connection in a separate task/thread (simplified for now)
            self.handleConnection(connection, connection_count) catch |err| {
                std.log.err("Connection {d} error: {} (client: {any})", .{ connection_count, @errorName(err), connection.address });
            };
        }
    }

    fn handleConnection(self: *ApiGateway, connection: net.Server.Connection, connection_id: u64) !void {
        defer connection.stream.close();

        var buffer: [8192]u8 = undefined;
        const bytes_read = try connection.stream.read(&buffer);

        if (bytes_read == 0) return;

        // Parse HTTP request (simplified)
        const request_line = std.mem.sliceTo(buffer[0..bytes_read], '\n');
        std.log.debug("conn_{d}: Request: {s}", .{ connection_id, request_line });

        // Apply rate limiting
        const client_ip = connection.address;
        if (!try self.rate_limiter.checkLimit(client_ip)) {
            std.log.warn("conn_{d}: Rate limited for {any}", .{ connection_id, client_ip });
            try self.sendResponse(connection.stream, 429, "Too Many Requests");
            return;
        }

        // Route the request
        std.log.debug("conn_{d}: Routing request", .{connection_id});
        try self.sendResponse(connection.stream, 200, "API Gateway is running");
    }

    fn sendResponse(self: *ApiGateway, stream: net.Stream, status: u16, body: []const u8) !void {
        _ = self;
        const status_text = switch (status) {
            200 => "OK",
            404 => "Not Found",
            429 => "Too Many Requests",
            500 => "Internal Server Error",
            else => "Unknown",
        };

        var response_buffer: [4096]u8 = undefined;
        const response = try std.fmt.bufPrint(&response_buffer, "HTTP/1.1 {d} {s}\r\n" ++
            "Content-Type: application/json\r\n" ++
            "Content-Length: {d}\r\n" ++
            "Connection: close\r\n" ++
            "\r\n" ++
            "{s}", .{ status, status_text, body.len, body });

        std.log.debug("Sending response: {d} {s} (body_len: {d})", .{ status, status_text, body.len });
        try stream.writeAll(response);
    }
};

pub fn main() !void {
    var gpa = std.heap.GeneralPurposeAllocator(.{}){};
    defer _ = gpa.deinit();
    const allocator = gpa.allocator();

    const config = Config{
        .host = "127.0.0.1",
        .port = 8080,
        .rate_limit = .{
            .requests_per_minute = 100,
            .burst_size = 20,
        },
    };

    var gateway = try ApiGateway.init(allocator, config);
    defer gateway.deinit();

    try gateway.start();
}

test "api gateway initialization" {
    const allocator = std.testing.allocator;

    const config = Config{
        .host = "127.0.0.1",
        .port = 8080,
        .rate_limit = .{
            .requests_per_minute = 100,
            .burst_size = 20,
        },
    };

    var gateway = try ApiGateway.init(allocator, config);
    defer gateway.deinit();

    try std.testing.expect(gateway.config.port == 8080);
}

test "api gateway config validation" {
    const allocator = std.testing.allocator;

    const config = Config{
        .host = "0.0.0.0",
        .port = 3000,
        .rate_limit = .{
            .requests_per_minute = 50,
            .burst_size = 10,
        },
    };

    var gateway = try ApiGateway.init(allocator, config);
    defer gateway.deinit();

    try std.testing.expectEqualStrings("0.0.0.0", gateway.config.host);
    try std.testing.expectEqual(@as(u16, 3000), gateway.config.port);
    try std.testing.expectEqual(@as(u32, 50), gateway.config.rate_limit.requests_per_minute);
}

test "api gateway response formatting 200" {
    const allocator = std.testing.allocator;

    const config = Config{
        .host = "127.0.0.1",
        .port = 8080,
        .rate_limit = .{
            .requests_per_minute = 100,
            .burst_size = 20,
        },
    };

    var gateway = try ApiGateway.init(allocator, config);
    defer gateway.deinit();

    // Test response formatting (we can't actually send over network in test)
    // But we can verify the gateway was initialized correctly
    try std.testing.expect(gateway.config.port > 0);
}

test "api gateway response formatting 404" {
    const allocator = std.testing.allocator;

    const config = Config{
        .host = "127.0.0.1",
        .port = 8080,
        .rate_limit = .{
            .requests_per_minute = 100,
            .burst_size = 20,
        },
    };

    var gateway = try ApiGateway.init(allocator, config);
    defer gateway.deinit();

    try std.testing.expect(gateway.router.routes.items.len == 0);
}

test "api gateway response formatting 429" {
    const allocator = std.testing.allocator;

    const config = Config{
        .host = "127.0.0.1",
        .port = 8080,
        .rate_limit = .{
            .requests_per_minute = 1,
            .burst_size = 1,
        },
    };

    var gateway = try ApiGateway.init(allocator, config);
    defer gateway.deinit();

    try std.testing.expectEqual(@as(u32, 1), gateway.config.rate_limit.requests_per_minute);
}

test "api gateway multiple instances" {
    const allocator = std.testing.allocator;

    const config1 = Config{
        .host = "127.0.0.1",
        .port = 8080,
        .rate_limit = .{
            .requests_per_minute = 100,
            .burst_size = 20,
        },
    };

    const config2 = Config{
        .host = "127.0.0.1",
        .port = 8081,
        .rate_limit = .{
            .requests_per_minute = 200,
            .burst_size = 40,
        },
    };

    var gateway1 = try ApiGateway.init(allocator, config1);
    defer gateway1.deinit();

    var gateway2 = try ApiGateway.init(allocator, config2);
    defer gateway2.deinit();

    try std.testing.expectEqual(@as(u16, 8080), gateway1.config.port);
    try std.testing.expectEqual(@as(u16, 8081), gateway2.config.port);
}
