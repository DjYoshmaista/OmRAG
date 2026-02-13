pub const packages = struct {
    pub const @"../../shared/zig_libs" = struct {
        pub const build_root = "/home/yosh/gitrepos/OmRAG/services/api_gateway/../../shared/zig_libs";
        pub const build_zig = @import("../../shared/zig_libs");
        pub const deps: []const struct { []const u8, []const u8 } = &.{
        };
    };
};

pub const root_deps: []const struct { []const u8, []const u8 } = &.{
    .{ "zig_libs", "../../shared/zig_libs" },
};
