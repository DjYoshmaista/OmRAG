const std = @import("std");

pub const RateLimitConfig = struct {
    requests_per_minute: u32,
    burst_size: u32,
};

pub const Config = struct {
    host: []const u8,
    port: u16,
    rate_limit: RateLimitConfig,

    /// Load configuration from environment variables or defaults
    pub fn loadFromEnv(allocator: std.mem.Allocator) !Config {
        _ = allocator;

        // TODO: Load from environment variables
        return Config{
            .host = "0.0.0.0",
            .port = 8080,
            .rate_limit = .{
                .requests_per_minute = 100,
                .burst_size = 20,
            },
        };
    }

    /// Load configuration from JSON file
    pub fn loadFromFile(allocator: std.mem.Allocator, path: []const u8) !Config {
        const file = try std.fs.cwd().openFile(path, .{});
        defer file.close();

        const file_size = (try file.stat()).size;
        const buffer = try allocator.alloc(u8, file_size);
        defer allocator.free(buffer);

        _ = try file.readAll(buffer);

        // TODO: Parse JSON configuration
        // For now, return defaults
        return Config{
            .host = "0.0.0.0",
            .port = 8080,
            .rate_limit = .{
                .requests_per_minute = 100,
                .burst_size = 20,
            },
        };
    }
};

test "config creation" {
    const config = Config{
        .host = "127.0.0.1",
        .port = 3000,
        .rate_limit = .{
            .requests_per_minute = 60,
            .burst_size = 10,
        },
    };

    try std.testing.expectEqualStrings("127.0.0.1", config.host);
    try std.testing.expectEqual(@as(u16, 3000), config.port);
    try std.testing.expectEqual(@as(u32, 60), config.rate_limit.requests_per_minute);
}

test "config default values" {
    const allocator = std.testing.allocator;

    const config = try Config.loadFromEnv(allocator);

    try std.testing.expectEqualStrings("0.0.0.0", config.host);
    try std.testing.expectEqual(@as(u16, 8080), config.port);
    try std.testing.expectEqual(@as(u32, 100), config.rate_limit.requests_per_minute);
    try std.testing.expectEqual(@as(u32, 20), config.rate_limit.burst_size);
}

test "rate limit config creation" {
    const rate_config = RateLimitConfig{
        .requests_per_minute = 50,
        .burst_size = 15,
    };

    try std.testing.expectEqual(@as(u32, 50), rate_config.requests_per_minute);
    try std.testing.expectEqual(@as(u32, 15), rate_config.burst_size);
}

test "config with different ports" {
    const config1 = Config{
        .host = "0.0.0.0",
        .port = 8000,
        .rate_limit = .{
            .requests_per_minute = 100,
            .burst_size = 20,
        },
    };

    const config2 = Config{
        .host = "0.0.0.0",
        .port = 9000,
        .rate_limit = .{
            .requests_per_minute = 100,
            .burst_size = 20,
        },
    };

    try std.testing.expectEqual(@as(u16, 8000), config1.port);
    try std.testing.expectEqual(@as(u16, 9000), config2.port);
}

test "config with different hosts" {
    const config1 = Config{
        .host = "127.0.0.1",
        .port = 8080,
        .rate_limit = .{
            .requests_per_minute = 100,
            .burst_size = 20,
        },
    };

    const config2 = Config{
        .host = "0.0.0.0",
        .port = 8080,
        .rate_limit = .{
            .requests_per_minute = 100,
            .burst_size = 20,
        },
    };

    try std.testing.expectEqualStrings("127.0.0.1", config1.host);
    try std.testing.expectEqualStrings("0.0.0.0", config2.host);
}

test "rate limit config variations" {
    const strict = RateLimitConfig{
        .requests_per_minute = 10,
        .burst_size = 2,
    };

    const moderate = RateLimitConfig{
        .requests_per_minute = 100,
        .burst_size = 20,
    };

    const lenient = RateLimitConfig{
        .requests_per_minute = 1000,
        .burst_size = 200,
    };

    try std.testing.expectEqual(@as(u32, 10), strict.requests_per_minute);
    try std.testing.expectEqual(@as(u32, 100), moderate.requests_per_minute);
    try std.testing.expectEqual(@as(u32, 1000), lenient.requests_per_minute);
}
