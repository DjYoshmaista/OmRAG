//! /usr/bin/zig
/// shared/zig_libs/tests/test_ring_buffer.zig
const std = @import("std");
const testing = std.testing;
const zig_libs = @import("zig_libs");
const RingBuffer = zig_libs.datastructures.RingBuffer;

test "RingBuffer initialization and deinitialization" {
    const allocator = testing.allocator;
    const RB = RingBuffer(u32);

    // Test valid capacity
    var buffer = try RB.init(allocator, 10);
    defer buffer.deinit();

    try testing.expectEqual(@as(usize, 10), buffer.getCapacity());
    try testing.expectEqual(@as(usize, 0), buffer.getCount());
    try testing.expect(buffer.isEmpty());
    try testing.expect(!buffer.isFull());

    // Test invalid capacity
    try testing.expectError(error.InvalidCapacity, RB.init(allocator, 0));
}

test "RingBuffer basic write and read" {
    const allocator = testing.allocator;
    const RB = RingBuffer(i32);
    var buffer = try RB.init(allocator, 5);
    defer buffer.deinit();

    buffer.write(10);
    buffer.write(20);

    try testing.expectEqual(@as(usize, 2), buffer.getCount());

    const item1 = try buffer.read();
    try testing.expectEqual(@as(i32, 10), item1);
    try testing.expectEqual(@as(usize, 1), buffer.getCount());

    const item2 = try buffer.read();
    try testing.expectEqual(@as(i32, 20), item2);
    try testing.expectEqual(@as(usize, 0), buffer.getCount());
    try testing.expect(buffer.isEmpty());
}

test "RingBuffer read from empty" {
    const allocator = testing.allocator;
    const RB = RingBuffer(f64);
    var buffer = try RB.init(allocator, 3);
    defer buffer.deinit();

    try testing.expectError(error.BufferEmpty, buffer.read());
}

test "RingBuffer fill to capacity" {
    const allocator = testing.allocator;
    const RB = RingBuffer(u8);
    var buffer = try RB.init(allocator, 3);
    defer buffer.deinit();

    buffer.write(1);
    buffer.write(2);
    buffer.write(3);

    try testing.expect(buffer.isFull());
    try testing.expectEqual(@as(usize, 3), buffer.getCount());

    // Read items back to ensure correctness
    try testing.expectEqual(@as(u8, 1), try buffer.read());
    try testing.expectEqual(@as(u8, 2), try buffer.read());
    try testing.expectEqual(@as(u8, 3), try buffer.read());
}

test "RingBuffer overwrite oldest item when full" {
    const allocator = testing.allocator;
    const RB = RingBuffer(u32);
    var buffer = try RB.init(allocator, 3);
    defer buffer.deinit();

    buffer.write(100);
    buffer.write(200);
    buffer.write(300);

    try testing.expect(buffer.isFull());

    // This write should overwrite the oldest item (100)
    buffer.write(400);

    try testing.expect(buffer.isFull());
    try testing.expectEqual(@as(usize, 3), buffer.getCount());

    // The first item to be read should now be 200
    try testing.expectEqual(@as(u32, 200), try buffer.read());
    try testing.expectEqual(@as(u32, 300), try buffer.read());
    try testing.expectEqual(@as(u32, 400), try buffer.read());
    try testing.expect(buffer.isEmpty());
}

test "RingBuffer peek operation" {
    const allocator = testing.allocator;
    const RB = RingBuffer(i16);
    var buffer = try RB.init(allocator, 5);
    defer buffer.deinit();

    // Peek on empty buffer
    try testing.expectError(error.BufferEmpty, buffer.peek());

    buffer.write(-1);
    buffer.write(-2);

    // Peek should return the oldest item without removing it
    const peek1 = try buffer.peek();
    try testing.expectEqual(@as(i16, -1), peek1);
    try testing.expectEqual(@as(usize, 2), buffer.getCount());

    // Read the item to confirm it was still there
    const item1 = try buffer.read();
    try testing.expectEqual(@as(i16, -1), item1);

    // Peek again
    const peek2 = try buffer.peek();
    try testing.expectEqual(@as(i16, -2), peek2);
    try testing.expectEqual(@as(usize, 1), buffer.getCount());
}

test "RingBuffer clear operation" {
    const allocator = testing.allocator;
    const RB = RingBuffer(bool);
    var buffer = try RB.init(allocator, 4);
    defer buffer.deinit();

    buffer.write(true);
    buffer.write(false);
    buffer.write(true);

    try testing.expectEqual(@as(usize, 3), buffer.getCount());

    buffer.clear();

    try testing.expectEqual(@as(usize, 0), buffer.getCount());
    try testing.expect(buffer.isEmpty());
    try testing.expect(!buffer.isFull());

    // Ensure buffer is usable after clearing
    buffer.write(false);
    try testing.expectEqual(@as(usize, 1), buffer.getCount());
    try testing.expectEqual(false, try buffer.read());
}

test "RingBuffer complex wrap-around scenario" {
    const allocator = testing.allocator;
    const RB = RingBuffer(usize);
    var buffer = try RB.init(allocator, 4);
    defer buffer.deinit();

    // Fill buffer: [1, 2, 3, 4]
    var i: usize = 1;
    while (i <= 4) : (i += 1) {
        buffer.write(i);
    }
    try testing.expect(buffer.isFull());

    // Read two items: [_, _, 3, 4], head at index 2
    try testing.expectEqual(@as(usize, 1), try buffer.read());
    try testing.expectEqual(@as(usize, 2), try buffer.read());
    try testing.expectEqual(@as(usize, 2), buffer.getCount());

    // Write two more items, wrapping around: [6, 5, 3, 4], tail at index 2
    buffer.write(5);
    buffer.write(6);
    try testing.expect(buffer.isFull());

    // Read all items to check order
    try testing.expectEqual(@as(usize, 3), try buffer.read());
    try testing.expectEqual(@as(usize, 4), try buffer.read());
    try testing.expectEqual(@as(usize, 5), try buffer.read());
    try testing.expectEqual(@as(usize, 6), try buffer.read());
    try testing.expect(buffer.isEmpty());
}
