const std = @import("std");
const root = @import("zig_libs");

pub fn main() !void {
    // Simple version that just validates the library compiles
    // The library itself is the important part, not this demo executable
    _ = root;
    _ = std;

    // TODO: Update this when Zig 0.16.0 stable is released
    // For now, just ensure the library compiles successfully
}
