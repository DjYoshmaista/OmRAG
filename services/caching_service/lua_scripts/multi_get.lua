-- Multi-GET operation with access count tracking
-- KEYS: list of keys to get
-- Returns: table of {key: value} pairs (only for keys that exist)

local results = {}

for i, key in ipairs(KEYS) do
    local value = redis.call('GET', key)
    if value then
        results[i] = value
        -- Track access for hot key detection
        local access_key = 'access:' .. key
        redis.call('INCR', access_key)
        redis.call('EXPIRE', access_key, 60)  -- 60 second window
    else
        results[i] = false
    end
end

return results
