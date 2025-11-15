-- Increment access count for hot key detection
-- KEYS[1]: cache key
-- ARGV[1]: window in seconds
-- Returns: new access count

local key = KEYS[1]
local window = tonumber(ARGV[1])

local access_key = 'access:' .. key
local count = redis.call('INCR', access_key)
redis.call('EXPIRE', access_key, window)

return count
