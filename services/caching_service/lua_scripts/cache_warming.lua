-- Batch cache warming operation
-- KEYS: alternating keys and values (key1, val1, key2, val2, ...)
-- ARGV[1]: TTL in seconds
-- Returns: number of keys set

local ttl = tonumber(ARGV[1])
local count = 0

for i = 1, #KEYS, 2 do
    local key = KEYS[i]
    local value = KEYS[i + 1]

    if key and value then
        redis.call('SET', key, value)
        if ttl and ttl > 0 then
            redis.call('EXPIRE', key, ttl)
        end
        count = count + 1
    end
end

return count
