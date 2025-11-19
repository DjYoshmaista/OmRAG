const std = @import("std");

pub const HttpMethod = enum {
    GET,
    POST,
    PUT,
    DELETE,
    PATCH,
    OPTIONS,
    HEAD,
};

pub const RouteHandler = *const fn (
    allocator: std.mem.Allocator,
    request: []const u8,
) anyerror![]const u8;

pub const Route = struct {
    method: HttpMethod,
    path: []const u8,
    handler: RouteHandler,
};

pub const Router = struct {
    allocator: std.mem.Allocator,
    routes: std.ArrayList(Route),

    pub fn init(allocator: std.mem.Allocator) !Router {
        return Router{
            .allocator = allocator,
            .routes = std.ArrayList(Route).init(allocator),
        };
    }

    pub fn deinit(self: *Router) void {
        self.routes.deinit();
    }

    pub fn addRoute(
        self: *Router,
        method: HttpMethod,
        path: []const u8,
        handler: RouteHandler,
    ) !void {
        try self.routes.append(.{
            .method = method,
            .path = path,
            .handler = handler,
        });
    }

    pub fn match(
        self: *Router,
        method: HttpMethod,
        path: []const u8,
    ) ?Route {
        for (self.routes.items) |route| {
            if (route.method == method and std.mem.eql(u8, route.path, path)) {
                return route;
            }
        }
        return null;
    }

    pub fn route(
        self: *Router,
        allocator: std.mem.Allocator,
        method: HttpMethod,
        path: []const u8,
        request: []const u8,
    ) ![]const u8 {
        const matched_route = self.match(method, path);
        if (matched_route) |r| {
            return try r.handler(allocator, request);
        }
        return error.RouteNotFound;
    }
};

// Example handler
fn healthCheckHandler(allocator: std.mem.Allocator, request: []const u8) ![]const u8 {
    _ = request;
    return try std.fmt.allocPrint(allocator, "{{\"status\": \"healthy\"}}", .{});
}

test "router creation and route matching" {
    const allocator = std.testing.allocator;

    var router = try Router.init(allocator);
    defer router.deinit();

    try router.addRoute(.GET, "/health", healthCheckHandler);

    const route = router.match(.GET, "/health");
    try std.testing.expect(route != null);
    try std.testing.expectEqual(HttpMethod.GET, route.?.method);

    const not_found = router.match(.POST, "/unknown");
    try std.testing.expect(not_found == null);
}

test "router handler execution" {
    const allocator = std.testing.allocator;

    var router = try Router.init(allocator);
    defer router.deinit();

    try router.addRoute(.GET, "/health", healthCheckHandler);

    const response = try router.route(allocator, .GET, "/health", "");
    defer allocator.free(response);

    try std.testing.expect(response.len > 0);
}

test "router multiple routes" {
    const allocator = std.testing.allocator;

    var router = try Router.init(allocator);
    defer router.deinit();

    try router.addRoute(.GET, "/health", healthCheckHandler);
    try router.addRoute(.GET, "/status", healthCheckHandler);
    try router.addRoute(.POST, "/api/v1/users", healthCheckHandler);

    try std.testing.expectEqual(@as(usize, 3), router.routes.items.len);
}

test "router different http methods" {
    const allocator = std.testing.allocator;

    var router = try Router.init(allocator);
    defer router.deinit();

    try router.addRoute(.GET, "/api", healthCheckHandler);
    try router.addRoute(.POST, "/api", healthCheckHandler);
    try router.addRoute(.PUT, "/api", healthCheckHandler);
    try router.addRoute(.DELETE, "/api", healthCheckHandler);

    const get_route = router.match(.GET, "/api");
    try std.testing.expect(get_route != null);
    try std.testing.expectEqual(HttpMethod.GET, get_route.?.method);

    const post_route = router.match(.POST, "/api");
    try std.testing.expect(post_route != null);
    try std.testing.expectEqual(HttpMethod.POST, post_route.?.method);
}

test "router route not found error" {
    const allocator = std.testing.allocator;

    var router = try Router.init(allocator);
    defer router.deinit();

    try router.addRoute(.GET, "/health", healthCheckHandler);

    // Try to route to non-existent path
    const result = router.route(allocator, .GET, "/nonexistent", "");
    try std.testing.expectError(error.RouteNotFound, result);
}

test "router path matching exact" {
    const allocator = std.testing.allocator;

    var router = try Router.init(allocator);
    defer router.deinit();

    try router.addRoute(.GET, "/api/v1/users", healthCheckHandler);

    const exact_match = router.match(.GET, "/api/v1/users");
    try std.testing.expect(exact_match != null);

    const no_match = router.match(.GET, "/api/v1/user");
    try std.testing.expect(no_match == null);
}

test "router empty router" {
    const allocator = std.testing.allocator;

    var router = try Router.init(allocator);
    defer router.deinit();

    try std.testing.expectEqual(@as(usize, 0), router.routes.items.len);

    const result = router.match(.GET, "/any");
    try std.testing.expect(result == null);
}
