-- Conditional SET operation
-- Sets a key only if condition is met
-- KEYS[1]: key to set
-- ARGV[1]: value to set
-- ARGV[2]: TTL in seconds
-- ARGV[3]: condition ("nx" for set if not exists, "xx" for set if exists, "any" for always set)
-- Returns: 1 if set, 0 if not set

local key = KEYS[1]
local value = ARGV[1]
local ttl = tonumber(ARGV[2])
local condition = ARGV[3]

local exists = redis.call('EXISTS', key)

if condition == 'nx' and exists == 1 then
    return 0
elseif condition == 'xx' and exists == 0 then
    return 0
end

redis.call('SET', key, value)
if ttl and ttl > 0 then
    redis.call('EXPIRE', key, ttl)
end

return 1
