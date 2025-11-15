const std = @import("std");

pub fn build(b: *std.Build) void {
    const target = b.standardTargetOptions(.{});
    const optimize = b.standardOptimizeOption(.{});

    const mod = b.addModule("zig_libs", .{
        .root_source_file = b.path("src/root.zig"),
        .target = target,
    });

    const exe = b.addExecutable(.{
        .name = "zig_libs",
        .root_module = b.createModule(.{
            .root_source_file = b.path("src/main.zig"),
            .target = target,
            .optimize = optimize,
            .imports = &.{
                .{ .name = "zig_libs", .module = mod },
            },
        }),
    });

    b.installArtifact(exe);

    const run_step = b.step("run", "Run the app");
    const run_cmd = b.addRunArtifact(exe);
    run_step.dependOn(&run_cmd.step);
    run_cmd.step.dependOn(b.getInstallStep());

    if (b.args) |args| {
        run_cmd.addArgs(args);
    }

    const mod_tests = b.addTest(.{
        .root_module = mod,
    });

    const run_mod_tests = b.addRunArtifact(mod_tests);

    const exe_tests = b.addTest(.{
        .root_module = exe.root_module,
    });

    const run_exe_tests = b.addRunArtifact(exe_tests);

    const test_step = b.step("test", "Run tests");
    test_step.dependOn(&run_mod_tests.step);
    test_step.dependOn(&run_exe_tests.step);

    // == Run all tests in the tests/ directory ==
    const test_files = [_][]const u8{
        "test_distance.zig",
        "test_matrix_ops.zig",
        "test_ring_buffer.zig",
        "test_similarity.zig",
        "test_vector_ops.zig",
    };

    inline for (test_files) |test_file_name| {
        const test_module = b.createModule(.{
            .root_source_file = b.path(std.fs.path.join(b.allocator, &.{"tests", test_file_name}) catch @panic("OOM")),
            .target = target,
            .optimize = optimize,
            .imports = &.{.{ .name = "zig_libs", .module = mod }},
        });

        const test_exe = b.addTest(.{
            .root_module = test_module,
        });

        const run_test_exe = b.addRunArtifact(test_exe);
        test_step.dependOn(&run_test_exe.step);
    }
}