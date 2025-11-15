const std = @import("std");

// Python-Zig Bindings for Omega-RAG
// Provides high-performance Zig operations to Python services

pub const version = "0.1.0";

// Export all math operations
pub const math = @import("math.zig");

// Export data structures
pub const datastructures = @import("datastructures.zig");

// Export utilities
pub const utils = @import("utils.zig");

// Python C API bindings
pub const python_api = @import("python_api.zig");

// Module initialization
pub const module_init = @import("module_init.zig");

// Type conversion utilities
pub const type_conversion = @import("type_conversion.zig");

// Exception handling
pub const exception_handling = @import("exception_handling.zig");

// GIL management
pub const gil_management = @import("gil_management.zig");
