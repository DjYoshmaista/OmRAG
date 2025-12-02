const std = @import("std");
const net = std.net;
const Config = @import("config.zig").Config;

pub const ClientEntry = struct {
    last_reset: i64,
    request_count: u32,
};

pub const RateLimiter = struct {
    allocator: std.mem.Allocator,
    config: Config.RateLimitConfig,
    clients: std.AutoHashMap(u32, ClientEntry),
    mutex: std.Thread.Mutex,

    pub fn init(allocator: std.mem.Allocator, config: Config.RateLimitConfig) !RateLimiter {
        return RateLimiter{
            .allocator = allocator,
            .config = config,
            .clients = std.AutoHashMap(u32, ClientEntry).init(allocator),
            .mutex = std.Thread.Mutex{},
        };
    }

    pub fn deinit(self: *RateLimiter) void {
        self.clients.deinit();
    }

    pub fn checkLimit(self: *RateLimiter, address: net.Address) !bool {
        self.mutex.lock();
        defer self.mutex.unlock();

        // Simple hash of IP address for tracking
        const ip_hash = self.hashAddress(address);
        const now = std.time.timestamp();
        const window_seconds: i64 = 60; // 1 minute window

        const entry = self.clients.get(ip_hash);

        if (entry) |e| {
            // Check if we're in a new time window
            if (now - e.last_reset >= window_seconds) {
                // Reset counter for new window
                try self.clients.put(ip_hash, .{
                    .last_reset = now,
                    .request_count = 1,
                });
                std.log.debug("Rate limit reset for IP hash {}", .{ip_hash});
                return true;
            }

            // Check if under limit
            if (e.request_count < self.config.requests_per_minute) {
                try self.clients.put(ip_hash, .{
                    .last_reset = e.last_reset,
                    .request_count = e.request_count + 1,
                });
                std.log.debug("Rate limit allowed for IP hash {}: {}/{}", .{ 
                    ip_hash, e.request_count + 1, self.config.requests_per_minute 
                });
                return true;
            }

            // Over limit
            std.log.warn("Rate limit blocked for IP hash {}: {}/{}", .{ 
                ip_hash, e.request_count, self.config.requests_per_minute 
            });
            return false;
        } else {
            // First request from this IP
            try self.clients.put(ip_hash, .{
                .last_reset = now,
                .request_count = 1,
            });
            std.log.debug("First request from IP hash {}", .{ip_hash});
            return true;
        }
    }

    fn hashAddress(self: *RateLimiter, address: net.Address) u32 {
        _ = self;
        // Simple hash based on IP address
        // For IPv4, use the address directly
        // For IPv6, hash the bytes
        switch (address.any.family) {
            std.posix.AF.INET => {
                // Access IPv4 address: address.in is sockaddr_in with sa field containing addr
                return @bitCast(address.in.sa.addr);
            },
            std.posix.AF.INET6 => {
                // Simple hash of IPv6 address
                // address.in6 is sockaddr_in6 with sa field containing addr array
                const addr_bytes = address.in6.sa.addr;
                var hash: u32 = 0;
                for (addr_bytes) |b| {
                    hash = hash *% 31 +% b;
                }
                return hash;
            },
            else => return 0,
        }
    }

    pub fn cleanup(self: *RateLimiter) !void {
        self.mutex.lock();
        defer self.mutex.unlock();

        const now = std.time.timestamp();
        const cleanup_threshold: i64 = 300; // 5 minutes

        var to_remove = std.ArrayList(u32).init(self.allocator);
        defer to_remove.deinit();

        var iter = self.clients.iterator();
        while (iter.next()) |entry| {
            if (now - entry.value_ptr.last_reset > cleanup_threshold) {
                try to_remove.append(entry.key_ptr.*);
            }
        }

        for (to_remove.items) |key| {
            _ = self.clients.remove(key);
        }
    }
};

test "rate limiter allows requests under limit" {
    const allocator = std.testing.allocator;

    const config = Config.RateLimitConfig{
        .requests_per_minute = 10,
        .burst_size = 5,
    };

    var limiter = try RateLimiter.init(allocator, config);
    defer limiter.deinit();

    const address = try net.Address.parseIp4("127.0.0.1", 8080);

    // Should allow first few requests
    for (0..5) |_| {
        const allowed = try limiter.checkLimit(address);
        try std.testing.expect(allowed);
    }
}

test "rate limiter blocks requests over limit" {
    const allocator = std.testing.allocator;

    const config = Config.RateLimitConfig{
        .requests_per_minute = 3,
        .burst_size = 2,
    };

    var limiter = try RateLimiter.init(allocator, config);
    defer limiter.deinit();

    const address = try net.Address.parseIp4("192.168.1.1", 8080);

    // Should allow up to the limit
    for (0..3) |_| {
        const allowed = try limiter.checkLimit(address);
        try std.testing.expect(allowed);
    }

    // Should block the 4th request
    const blocked = try limiter.checkLimit(address);
    try std.testing.expect(!blocked);
}

test "rate limiter multiple clients" {
    const allocator = std.testing.allocator;

    const config = Config.RateLimitConfig{
        .requests_per_minute = 5,
        .burst_size = 3,
    };

    var limiter = try RateLimiter.init(allocator, config);
    defer limiter.deinit();

    const addr1 = try net.Address.parseIp4("10.0.0.1", 8080);
    const addr2 = try net.Address.parseIp4("10.0.0.2", 8080);

    // Both clients should get their own limits
    for (0..3) |_| {
        const allowed1 = try limiter.checkLimit(addr1);
        const allowed2 = try limiter.checkLimit(addr2);
        try std.testing.expect(allowed1);
        try std.testing.expect(allowed2);
    }
}

test "rate limiter cleanup old entries" {
    const allocator = std.testing.allocator;

    const config = Config.RateLimitConfig{
        .requests_per_minute = 10,
        .burst_size = 5,
    };

    var limiter = try RateLimiter.init(allocator, config);
    defer limiter.deinit();

    const address = try net.Address.parseIp4("172.16.0.1", 8080);

    // Make some requests
    _ = try limiter.checkLimit(address);

    // Run cleanup
    try limiter.cleanup();

    // Should still be able to make requests
    const allowed = try limiter.checkLimit(address);
    try std.testing.expect(allowed);
}

test "rate limiter ipv6 addresses" {
    const allocator = std.testing.allocator;

    const config = Config.RateLimitConfig{
        .requests_per_minute = 10,
        .burst_size = 5,
    };

    var limiter = try RateLimiter.init(allocator, config);
    defer limiter.deinit();

    const address = try net.Address.parseIp6("::1", 8080);

    // Should handle IPv6 addresses
    for (0..3) |_| {
        const allowed = try limiter.checkLimit(address);
        try std.testing.expect(allowed);
    }
}

test "rate limiter initialization" {
    const allocator = std.testing.allocator;

    const config = Config.RateLimitConfig{
        .requests_per_minute = 100,
        .burst_size = 20,
    };

    var limiter = try RateLimiter.init(allocator, config);
    defer limiter.deinit();

    try std.testing.expectEqual(@as(u32, 100), limiter.config.requests_per_minute);
    try std.testing.expectEqual(@as(u32, 20), limiter.config.burst_size);
}

test "rate limiter high load" {
    const allocator = std.testing.allocator;

    const config = Config.RateLimitConfig{
        .requests_per_minute = 100,
        .burst_size = 50,
    };

    var limiter = try RateLimiter.init(allocator, config);
    defer limiter.deinit();

    const address = try net.Address.parseIp4("203.0.113.1", 8080);

    // Simulate high load
    var allowed_count: u32 = 0;
    for (0..150) |_| {
        const allowed = try limiter.checkLimit(address);
        if (allowed) {
            allowed_count += 1;
        }
    }

    // Should have allowed up to the limit
    try std.testing.expect(allowed_count == 100);
}
