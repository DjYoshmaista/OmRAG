const std = @import("std");

// Python C API bindings for Zig
// Provides interface between Python and Zig code

pub const c = @cImport(@cInclude("Python.h"), .{});

// Python object wrapper
pub const PyObject = opaque {
    pub fn incref(self: *PyObject) void;
    pub fn decref(self: *PyObject) void;
};

// Python module definition
pub const PyModuleDef = extern struct {
    m_base: PyObject,
    m_name: [*:0]const u8,
    m_doc: [*:0]const u8,
    m_size: isize,
    m_methods: [*]PyMethodDef,
};

// Python method definition
pub const PyMethodDef = extern struct {
    ml_name: [*:0]const u8,
    ml_meth: c.PyCFunction,
    ml_flags: c_int,
    ml_doc: [*:0]const u8,
};

// Python C function type
pub const PyCFunction = ?*const fn (self: *PyObject, args: *PyObject) callconv(.C) *PyObject;

// Error handling
pub const PyErr = opaque {
    pub fn setString(err: *PyErr, message: [*:0]const u8) void;
    pub fn setStringAndString(err: *PyErr, object: [*:0]const u8, message: [*:0]const u8) void;
    pub fn clear(err: *PyErr) void;
    pub fn occurred(err: *PyErr) bool;
    pub fn fetch(err: *PyErr) *PyObject;
};

// Global error state
pub extern var PyErr_Occurred: *const fn () *PyErr;

// Module initialization
pub const PyInitFunc = ?*const fn () callconv(.C) *PyObject;

// Utility functions
pub fn createModule(name: [*:0]const u8, doc: [*:0]const u8, methods: [*]PyMethodDef) *PyModuleDef {
    // Implementation would create Python module
    // This is a placeholder for the actual implementation
    return undefined;
}

pub fn initPython() void {
    // Initialize Python interpreter
    // This is a placeholder for the actual implementation
}

pub fn shutdownPython() void {
    // Shutdown Python interpreter
    // This is a placeholder for the actual implementation
}
