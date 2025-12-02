# @omrag/utils

Shared utility functions for OmRAG applications. Includes validation, storage, React hooks, and formatting utilities.

## Installation

```bash
pnpm add @omrag/utils
```

## Features

- ✅ **Validation** - Zod-based validation schemas and utilities
- ✅ **Storage** - Type-safe localStorage and sessionStorage wrappers
- ✅ **React Hooks** - Useful custom hooks (debounce, storage, media query, etc.)
- ✅ **Formatting** - Date, number, string formatting utilities
- ✅ **Type-safe** - Full TypeScript support

## Validation

### Schemas

```tsx
import {
  emailSchema,
  passwordSchema,
  usernameSchema,
  loginFormSchema,
  registerFormSchema,
} from '@omrag/utils';

// Validate individual fields
const emailResult = emailSchema.safeParse('user@example.com');

// Validate login form
const loginResult = loginFormSchema.safeParse({
  username: 'john',
  password: 'secret',
});

// Validate registration form
const registerResult = registerFormSchema.safeParse({
  username: 'john',
  email: 'john@example.com',
  password: 'MyPassword123',
  confirmPassword: 'MyPassword123',
});
```

### Validation Utilities

```tsx
import { validate, validateField, isEmail, isUrl, isUuid } from '@omrag/utils';

// Validate with schema
const result = validate(emailSchema, 'user@example.com');
if (result.success) {
  console.log('Valid:', result.data);
} else {
  console.log('Errors:', result.errors);
}

// Validate single field
const fieldResult = validateField(emailSchema, 'invalid');
if (fieldResult.valid) {
  console.log('Value:', fieldResult.value);
} else {
  console.log('Error:', fieldResult.error);
}

// Quick checks
isEmail('user@example.com'); // true
isUrl('https://example.com'); // true
isUuid('550e8400-e29b-41d4-a716-446655440000'); // true
```

## Storage

### LocalStorage

```tsx
import { LocalStorage, STORAGE_KEYS } from '@omrag/utils';

// Set item
LocalStorage.set(STORAGE_KEYS.AUTH_TOKEN, 'token123');

// Get item
const token = LocalStorage.get<string>(STORAGE_KEYS.AUTH_TOKEN);

// Remove item
LocalStorage.remove(STORAGE_KEYS.AUTH_TOKEN);

// Check if exists
LocalStorage.has(STORAGE_KEYS.AUTH_TOKEN);

// Clear all
LocalStorage.clear();
```

### SessionStorage

```tsx
import { SessionStorage } from '@omrag/utils';

// Same API as LocalStorage
SessionStorage.set('temp_data', { foo: 'bar' });
const data = SessionStorage.get<{ foo: string }>('temp_data');
```

## React Hooks

### useDebounce

```tsx
import { useDebounce } from '@omrag/utils';

function SearchInput() {
  const [search, setSearch] = useState('');
  const debouncedSearch = useDebounce(search, 300);

  useEffect(() => {
    // This will only run 300ms after the user stops typing
    console.log('Searching for:', debouncedSearch);
  }, [debouncedSearch]);

  return <input value={search} onChange={(e) => setSearch(e.target.value)} />;
}
```

### useLocalStorage

```tsx
import { useLocalStorage, STORAGE_KEYS } from '@omrag/utils';

function ThemeToggle() {
  const [theme, setTheme, removeTheme] = useLocalStorage(STORAGE_KEYS.THEME, 'light');

  return (
    <button onClick={() => setTheme(theme === 'light' ? 'dark' : 'light')}>
      Current theme: {theme}
    </button>
  );
}
```

### usePrevious

```tsx
import { usePrevious } from '@omrag/utils';

function Counter() {
  const [count, setCount] = useState(0);
  const previousCount = usePrevious(count);

  return (
    <div>
      <p>Current: {count}</p>
      <p>Previous: {previousCount}</p>
      <button onClick={() => setCount(count + 1)}>Increment</button>
    </div>
  );
}
```

### useMediaQuery

```tsx
import { useMediaQuery } from '@omrag/utils';

function ResponsiveComponent() {
  const isMobile = useMediaQuery('(max-width: 768px)');

  return <div>{isMobile ? 'Mobile view' : 'Desktop view'}</div>;
}
```

### useCopyToClipboard

```tsx
import { useCopyToClipboard } from '@omrag/utils';

function CopyButton() {
  const [copied, copy] = useCopyToClipboard();

  return (
    <button onClick={() => copy('Text to copy')}>
      {copied ? 'Copied!' : 'Copy to clipboard'}
    </button>
  );
}
```

### useInterval

```tsx
import { useInterval } from '@omrag/utils';

function Timer() {
  const [count, setCount] = useState(0);

  useInterval(() => {
    setCount(count + 1);
  }, 1000); // Runs every second

  return <div>Seconds: {count}</div>;
}
```

## Formatting

### Numbers and Currency

```tsx
import { formatNumber, formatCurrency, formatPercentage, formatBytes } from '@omrag/utils';

formatNumber(1234567); // "1,234,567"
formatCurrency(1234.56); // "$1,234.56"
formatPercentage(75.5); // "75.5%"
formatBytes(1536); // "1.5 KB"
```

### Dates and Time

```tsx
import {
  formatDate,
  formatTime,
  formatDateTime,
  formatRelativeTime,
  formatDuration,
} from '@omrag/utils';

formatDate(new Date()); // "11/26/2025"
formatTime(new Date()); // "3:45:00 PM"
formatDateTime(new Date()); // "11/26/2025, 3:45:00 PM"
formatRelativeTime(new Date(Date.now() - 3600000)); // "1 hours ago"
formatDuration(125); // "2m 5s"
```

### Strings

```tsx
import {
  truncate,
  capitalize,
  titleCase,
  toKebabCase,
  toCamelCase,
  getInitials,
  pluralize,
} from '@omrag/utils';

truncate('Long text here', 10); // "Long text..."
capitalize('hello'); // "Hello"
titleCase('hello world'); // "Hello World"
toKebabCase('helloWorld'); // "hello-world"
toCamelCase('hello-world'); // "helloWorld"
getInitials('John Doe'); // "JD"
pluralize(1, 'item'); // "1 item"
pluralize(5, 'item'); // "5 items"
```

### Utilities

```tsx
import { generateId, sleep } from '@omrag/utils';

generateId('user'); // "user-a3b5c7d9"
generateId('task', 12); // "task-f4g6h8j0k2m4"

// Async delay
await sleep(1000); // Wait 1 second
```

## Storage Keys

Predefined storage keys for consistency across the application:

```tsx
import { STORAGE_KEYS } from '@omrag/utils';

STORAGE_KEYS.AUTH_TOKEN; // "omrag_auth_token"
STORAGE_KEYS.REFRESH_TOKEN; // "omrag_refresh_token"
STORAGE_KEYS.USER; // "omrag_user"
STORAGE_KEYS.THEME; // "omrag_theme"
STORAGE_KEYS.RECENT_PLANS; // "omrag_recent_plans"
STORAGE_KEYS.PREFERENCES; // "omrag_preferences"
```

## Development

```bash
# Type check
pnpm type-check

# Build
pnpm build

# Watch mode
pnpm dev
```

## License

MIT
