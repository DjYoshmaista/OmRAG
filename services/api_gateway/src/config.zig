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
