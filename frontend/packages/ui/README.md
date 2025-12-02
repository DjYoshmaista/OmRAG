# @omrag/ui

Shared UI component library for OmRAG applications. Built with React, Radix UI, and Tailwind CSS.

## Features

- ✅ **Accessible** - Built on Radix UI primitives (WCAG compliant)
- ✅ **Themeable** - Tailwind CSS for easy customization
- ✅ **Type-safe** - Full TypeScript support
- ✅ **Tree-shakeable** - Import only what you need
- ✅ **Composable** - Build complex UIs from simple primitives

## Installation

```bash
pnpm add @omrag/ui
```

## Components

### Button

```tsx
import { Button } from '@omrag/ui';

function App() {
  return (
    <>
      <Button variant="default">Default</Button>
      <Button variant="destructive">Delete</Button>
      <Button variant="outline">Cancel</Button>
      <Button variant="ghost">Ghost</Button>
      <Button size="sm">Small</Button>
      <Button size="lg">Large</Button>
      <Button loading>Loading...</Button>
    </>
  );
}
```

**Variants**: `default`, `destructive`, `outline`, `secondary`, `ghost`, `link`
**Sizes**: `default`, `sm`, `lg`, `icon`

### Input

```tsx
import { Input } from '@omrag/ui';

function LoginForm() {
  return (
    <>
      <Input
        label="Email"
        type="email"
        placeholder="you@example.com"
        required
      />
      <Input
        label="Password"
        type="password"
        error="Password must be at least 8 characters"
      />
      <Input
        label="Username"
        helperText="Choose a unique username"
      />
    </>
  );
}
```

### Card

```tsx
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter, Button } from '@omrag/ui';

function ServiceCard() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Vector Store Service</CardTitle>
        <CardDescription>Milvus-backed vector storage</CardDescription>
      </CardHeader>
      <CardContent>
        <p>Status: Healthy</p>
        <p>Port: 8001</p>
      </CardContent>
      <CardFooter>
        <Button variant="outline">View Logs</Button>
      </CardFooter>
    </Card>
  );
}
```

### Badge

```tsx
import { Badge } from '@omrag/ui';

function StatusIndicator() {
  return (
    <>
      <Badge variant="success" dot>Active</Badge>
      <Badge variant="warning" dot>Degraded</Badge>
      <Badge variant="error" dot>Failed</Badge>
      <Badge variant="info">Processing</Badge>
    </>
  );
}
```

**Variants**: `default`, `success`, `warning`, `error`, `info`, `outline`

### Spinner

```tsx
import { Spinner } from '@omrag/ui';

function LoadingState() {
  return (
    <>
      <Spinner />
      <Spinner size="sm" />
      <Spinner size="lg" />
      <Spinner variant="white" label="Loading data..." />
    </>
  );
}
```

### Dialog (Modal)

```tsx
import {
  Dialog,
  DialogTrigger,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
  DialogFooter,
  Button,
} from '@omrag/ui';

function DeleteConfirmation() {
  return (
    <Dialog>
      <DialogTrigger asChild>
        <Button variant="destructive">Delete Account</Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Are you absolutely sure?</DialogTitle>
          <DialogDescription>
            This action cannot be undone. This will permanently delete your account.
          </DialogDescription>
        </DialogHeader>
        <DialogFooter>
          <Button variant="outline">Cancel</Button>
          <Button variant="destructive">Delete</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
```

### Dropdown Menu

```tsx
import {
  DropdownMenu,
  DropdownMenuTrigger,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuLabel,
  Button,
} from '@omrag/ui';

function UserMenu() {
  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button variant="ghost">Open Menu</Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent>
        <DropdownMenuLabel>My Account</DropdownMenuLabel>
        <DropdownMenuSeparator />
        <DropdownMenuItem>Profile</DropdownMenuItem>
        <DropdownMenuItem>Settings</DropdownMenuItem>
        <DropdownMenuSeparator />
        <DropdownMenuItem>Log out</DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  );
}
```

### Tabs

```tsx
import { Tabs, TabsList, TabsTrigger, TabsContent } from '@omrag/ui';

function ServiceTabs() {
  return (
    <Tabs defaultValue="metrics">
      <TabsList>
        <TabsTrigger value="metrics">Metrics</TabsTrigger>
        <TabsTrigger value="logs">Logs</TabsTrigger>
        <TabsTrigger value="config">Config</TabsTrigger>
      </TabsList>
      <TabsContent value="metrics">Metrics dashboard...</TabsContent>
      <TabsContent value="logs">Log viewer...</TabsContent>
      <TabsContent value="config">Configuration...</TabsContent>
    </Tabs>
  );
}
```

### Toast Notifications

```tsx
import {
  Toast,
  ToastProvider,
  ToastViewport,
  ToastTitle,
  ToastDescription,
  ToastClose,
  ToastAction,
} from '@omrag/ui';

function App() {
  return (
    <ToastProvider>
      {/* Your app content */}

      <Toast variant="success">
        <div className="grid gap-1">
          <ToastTitle>Success!</ToastTitle>
          <ToastDescription>Your changes have been saved.</ToastDescription>
        </div>
        <ToastClose />
      </Toast>

      <ToastViewport />
    </ToastProvider>
  );
}
```

## Utilities

### cn (className merger)

```tsx
import { cn } from '@omrag/ui';

// Merges Tailwind classes with proper precedence
const className = cn(
  'px-4 py-2',
  isActive && 'bg-blue-500',
  'bg-gray-200' // This will be overridden if isActive is true
);
```

### Format Utilities

```tsx
import { formatFileSize, formatRelativeTime, truncate, getInitials } from '@omrag/ui';

formatFileSize(1024); // "1 KB"
formatRelativeTime(new Date(Date.now() - 3600000)); // "1 hours ago"
truncate("Long text here", 10); // "Long text..."
getInitials("John Doe"); // "JD"
```

### Debounce

```tsx
import { debounce } from '@omrag/ui';

const handleSearch = debounce((query: string) => {
  console.log('Searching for:', query);
}, 300);
```

### Status Color Helper

```tsx
import { getStatusColor, Badge } from '@omrag/ui';

const status = "completed";
const color = getStatusColor(status); // "success"

<Badge variant={color}>{status}</Badge>
```

## Tailwind Configuration

This package requires Tailwind CSS. Add the package to your `tailwind.config.js`:

```js
/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './src/**/*.{ts,tsx}',
    './node_modules/@omrag/ui/src/**/*.{ts,tsx}',
  ],
  theme: {
    extend: {},
  },
  plugins: [],
};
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

## Design Principles

1. **Accessibility First** - All components meet WCAG 2.1 AA standards
2. **Composability** - Build complex UIs from simple, reusable primitives
3. **Consistency** - Unified design language across all OmRAG applications
4. **Developer Experience** - Type-safe, well-documented, easy to use

## License

MIT
