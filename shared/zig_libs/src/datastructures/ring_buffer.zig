//! /usr/bin/zig
/// shared/zig_libs/src/datastructures/ring_buffer.zig
const std = @import("std");
const Allocator = std.mem.Allocator;
const RingBufferError = error{
    BufferFull,
    BufferEmpty,
    InvalidCapacity,
};

/// A generic, fixed-size ring buffer (circular queue).
/// When the buffer is full, writing new items will overwrite the oldest items.
pub fn RingBuffer(comptime T: type) type {
    return struct {
        allocator: Allocator,
        items: []T,
        head: usize,
        tail: usize,
        count: usize,
        capacity: usize,

        const Self = @This();

        /// Initializes a new RingBuffer with the given capacity.
        /// The capacity must be greater than 0.
        pub fn init(allocator: Allocator, capacity: usize) !Self {
            if (capacity == 0) {
                return RingBufferError.InvalidCapacity;
            }
            const items = try allocator.alloc(T, capacity);
            return Self{
                .allocator = allocator,
                .items = items,
                .head = 0,
                .tail = 0,
                .count = 0,
                .capacity = capacity,
            };
        }

        /// Deinitializes the ring buffer, freeing its memory.
        pub fn deinit(self: *Self) void {
            self.allocator.free(self.items);
            self.* = undefined;
        }

        /// Writes an item to the buffer. If the buffer is full,
        /// it overwrites the oldest item.
        pub fn write(self: *Self, item: T) void {
            self.items[self.tail] = item;
            self.tail = (self.tail + 1) % self.capacity;

            if (self.count == self.capacity) {
                // Overwriting: head moves with tail
                self.head = (self.head + 1) % self.capacity;
            } else {
                self.count += 1;
            }
        }

        /// Reads an item from the buffer (oldest item).
        /// Returns BufferEmpty error if the buffer is empty.
        pub fn read(self: *Self) !T {
            if (self.count == 0) {
                return RingBufferError.BufferEmpty;
            }

            const item = self.items[self.head];
            self.head = (self.head + 1) % self.capacity;
            self.count -= 1;
            return item;
        }

        /// Peeks at the oldest item in the buffer without removing it.
        /// Returns BufferEmpty error if the buffer is empty.
        pub fn peek(self: *const Self) !T {
            if (self.count == 0) {
                return RingBufferError.BufferEmpty;
            }
            return self.items[self.head];
        }

        /// Returns the number of items currently in the buffer.
        pub fn getCount(self: *const Self) usize {
            return self.count;
        }

        /// Returns the total capacity of the buffer.
        pub fn getCapacity(self: *const Self) usize {
            return self.capacity;
        }

        /// Returns true if the buffer is full.
        pub fn isFull(self: *const Self) bool {
            return self.count == self.capacity;
        }

        /// Returns true if the buffer is empty.
        pub fn isEmpty(self: *const Self) bool {
            return self.count == 0;
        }

        /// Clears the buffer, resetting its state but retaining capacity.
        pub fn clear(self: *Self) void {
            self.head = 0;
            self.tail = 0;
            self.count = 0;
        }
    };
}
