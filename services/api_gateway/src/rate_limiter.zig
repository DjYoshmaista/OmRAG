const std = @import("std");
const net = std.net;
const Config = @import("config.zig");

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
                // Reset the counter for new window
                try self.clients.put(ip_hash, .{
                    .last_reset = now,
                    .request_count = 1,
                });
                return true;
            }

            // Check if under limit
            if (e.request_count < self.config.requests_per_minute) {
                try self.clients.put(ip_hash, .{
                    .last_reset = e.last_reset,
                    .request_count = e.request_count + 1,
                });
                return true;
            }

            // Over limit
            return false;
        } else {
            // First request from this IP
            try self.clients.put(ip_hash, .{
                .last_reset = now,
                .request_count = 1,
            });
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
                const ip4 = address.in.sa.addr;
                return ip4;
            },
            std.posix.AF.INET6 => {
                // Simple hash of IPv6 address
                const bytes = std.mem.asBytes(&address.in6.sa.addr);
                var hash: u32 = 0;
                for (bytes) |b| {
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
