//! /usr/bin/zig
/// shared/zig_libs/src/math/vector_ops.zig
const std = @import("std");
const Allocator = std.mem.Allocator;
const math = std.math;

pub const VectorError = error{
    DimensionMismatch,
    InvalidDimension,
    OutOfBounds,
    DivisionByZero,
    AllocationFailed,
    InvalidInput,
};

pub const Vector = struct {
    allocator: Allocator,
    items: []f32,

    const Self = @This();

    pub fn init(allocator: Allocator, dim: usize) !Self {
        if (dim == 0) return VectorError.InvalidDimension;
        const items = try allocator.alloc(f32, dim);
        return Self{
            .allocator = allocator,
            .items = items,
        };
    }

    pub fn deinit(self: *Self) void {
        self.allocator.free(self.items);
    }

    pub fn fromSlice(allocator: Allocator, slice: []const f32) !Self {
        if (slice.len == 0) return VectorError.InvalidDimension;
        const items = try allocator.dupe(f32, slice);
        return Self{
            .allocator = allocator,
            .items = items,
        };
    }

    pub fn dimension(self: Self) usize {
        return self.items.len;
    }

    pub fn get(self: Self, i: usize) !f32 {
        if (i >= self.items.len) return VectorError.OutOfBounds;
        return self.items[i];
    }

    pub fn set(self: *Self, i: usize, val: f32) !void {
        if (i >= self.items.len) return VectorError.OutOfBounds;
        self.items[i] = val;
    }
};

pub fn add(allocator: Allocator, v1: Vector, v2: Vector) !Vector {
    if (v1.dimension() != v2.dimension()) return VectorError.DimensionMismatch;
    var result = try Vector.init(allocator, v1.dimension());
    for (v1.items, 0..) |item, i| {
        result.items[i] = item + v2.items[i];
    }
    return result;
}

pub fn subtract(allocator: Allocator, v1: Vector, v2: Vector) !Vector {
    if (v1.dimension() != v2.dimension()) return VectorError.DimensionMismatch;
    var result = try Vector.init(allocator, v1.dimension());
    for (v1.items, 0..) |item, i| {
        result.items[i] = item - v2.items[i];
    }
    return result;
}

pub fn scale(allocator: Allocator, v: Vector, scalar: f32) !Vector {
    var result = try Vector.init(allocator, v.dimension());
    for (v.items, 0..) |item, i| {
        result.items[i] = item * scalar;
    }
    return result;
}

pub fn dotProduct(v1: Vector, v2: Vector) !f32 {
    if (v1.dimension() != v2.dimension()) return VectorError.DimensionMismatch;
    var sum: f32 = 0;
    for (v1.items, 0..) |item, i| {
        sum += item * v2.items[i];
    }
    return sum;
}

pub fn l2Norm(v: Vector) f32 {
    var sum: f32 = 0;
    for (v.items) |item| {
        sum += item * item;
    }
    return math.sqrt(sum);
}

pub fn normalize(v: *Vector) void {
    const norm = l2Norm(v.*);
    if (norm == 0) return;
    for (v.items) |*item| {
        item.* /= norm;
    }
}

pub fn cosineSimilarity(v1: Vector, v2: Vector) !f32 {
    const dot_prod = try dotProduct(v1, v2);
    const norm1 = l2Norm(v1);
    const norm2 = l2Norm(v2);
    if (norm1 == 0 or norm2 == 0) return VectorError.DivisionByZero;
    return dot_prod / (norm1 * norm2);
}

pub fn euclideanDistance(v1: Vector, v2: Vector) !f32 {
    if (v1.dimension() != v2.dimension()) return VectorError.DimensionMismatch;
    var sum: f32 = 0;
    for (v1.items, 0..) |item, i| {
        const diff = item - v2.items[i];
        sum += diff * diff;
    }
    return math.sqrt(sum);
}

pub fn batchCosineSimilarity(allocator: Allocator, query: Vector, candidates: []const Vector) ![]f32 {
    const results = try allocator.alloc(f32, candidates.len);
    for (candidates, 0..) |candidate, i| {
        results[i] = try cosineSimilarity(query, candidate);
    }
    return results;
}

pub const SimilarityResult = struct {
    index: usize,
    score: f32,
};

pub fn topKSimilar(allocator: Allocator, query: Vector, candidates: []const Vector, k: usize) ![]SimilarityResult {
    if (k == 0 or k > candidates.len) return VectorError.InvalidInput;
    var results = try allocator.alloc(SimilarityResult, candidates.len);
    for (candidates, 0..) |candidate, i| {
        results[i] = .{
            .index = i,
            .score = try cosineSimilarity(query, candidate),
        };
    }
    std.sort.pdq(SimilarityResult, results, {}, struct {
        fn lessThan(_: void, a: SimilarityResult, b: SimilarityResult) bool {
            return a.score > b.score;
        }
    }.lessThan);

    // Allocate exact size for result
    const top_k = try allocator.alloc(SimilarityResult, k);
    for (0..k) |i| {
        top_k[i] = results[i];
    }
    allocator.free(results);
    return top_k;
}

pub fn mean(allocator: Allocator, vectors: []const Vector) !Vector {
    if (vectors.len == 0) return VectorError.InvalidInput;
    const dim = vectors[0].dimension();
    const result = try Vector.init(allocator, dim);
    for (vectors) |v| {
        if (v.dimension() != dim) return VectorError.DimensionMismatch;
        for (result.items, 0..) |*item, i| {
            item.* += v.items[i];
        }
    }
    for (result.items) |*item| {
        item.* /= @as(f32, @floatFromInt(vectors.len));
    }
    return result;
}
