# Frontend Test Issues Tracker

**Session Date:** 2025-11-27
**Status:** In Progress - Fixing test failures
**Overall Progress:** 57% (27/135 validation tests passing, auth/ui tests pending)

## Summary

Created comprehensive test suite for all 4 frontend packages (@omrag/types, @omrag/api-client, @omrag/ui, @omrag/utils) but discovered multiple test/implementation mismatches. Tests were written based on assumptions without reading actual implementations first.

---

## Issues by Package

### ✅ @omrag/types - PASSING (27/27 tests)
**Status:** All tests passing
**Coverage:** TBD
**Issues:** None

---

### ❌ @omrag/utils - FAILING (25/135 tests failing)

#### validation.test.ts Issues

1. **Non-existent utility functions** (8 test failures)
   - **Issue:** Tests written for `isStrongPassword()`, `isValidUsername()`, `isValidURL()`, `isValidUUID()` functions that don't exist in the implementation
   - **Actual functions:** `isEmail()`, `isUrl()`, `isUuid()` (lowercase naming)
   - **Missing functions:** `isStrongPassword`, `isValidUsername`
   - **Fix:** Remove tests for non-existent functions OR implement the missing functions
   - **Decision:** Remove tests since schemas already provide the validation logic

2. **Password validation test failure**
   - **Issue:** Test expects 'NoNumbers!' to fail but it passes
   - **Cause:** passwordSchema only requires uppercase, lowercase, and number - doesn't require special characters
   - **Fix:** Update test expectations to match actual schema rules

3. **Username validation test failure**
   - **Issue:** Test expects 'ab' (2 chars) to pass but schema requires min 3 characters
   - **Fix:** Update test input to use valid 3+ character usernames

4. **URL validation test failure**
   - **Issue:** Test expects 'not a url' to fail but passes
   - **Cause:** Need to verify actual Zod URL validation behavior
   - **Fix:** Check implementation and update test

#### format.test.ts Issues

5. **formatPercentage logic error** (3 test failures)
   - **Issue:** Test expects `formatPercentage(0.5)` to return '50.00%' but gets '0.5%'
   - **Cause:** Test assumes function multiplies by 100, but implementation likely doesn't
   - **Fix:** Check format.ts implementation for actual behavior

6. **toKebabCase test failure**
   - **Issue:** Test expects 'hello world' → 'hello-world' but gets 'hello world'
   - **Cause:** Implementation might not handle space-to-dash conversion
   - **Fix:** Check implementation

7. **toCamelCase test failure**
   - **Issue:** Test expects 'hello world' → 'helloWorld' but gets 'hello world'
   - **Fix:** Check implementation

8. **getInitials test failure**
   - **Issue:** Test expects 'Alice Bob Charlie' → 'AC' but gets 'AB'
   - **Cause:** Implementation takes first and last name, not first and third
   - **Fix:** Update test expectation

9. **pluralize test failures** (2 failures)
   - **Issue:** Test expects `pluralize(0, 'item', 'items')` to return 'items' but gets '0 items'
   - **Cause:** Implementation likely includes the count in the return value
   - **Fix:** Update test expectations

10. **generateId test failures** (3 failures)
    - **Issue:** Generated IDs are length 11 instead of 10/20, contain hyphens
    - **Cause:** Implementation uses different ID generation logic (possibly nanoid with hyphens)
    - **Fix:** Check implementation and update tests

#### hooks.test.tsx Issues

11. **useCopyToClipboard test failures** (3 failures)
    - **Issue:** `TypeError: Cannot set property clipboard of [object Object] which has only a getter`
    - **Cause:** Cannot mock navigator.clipboard with Object.assign in test environment
    - **Fix:** Use `vi.spyOn()` or `Object.defineProperty()` to mock clipboard API

---

### ❌ @omrag/api-client - FAILING (status pending)

#### auth-client.test.ts Issues

12. **Outdated test signatures**
   - **Issue:** Tests written for old API structure (AuthResponse vs TokenResponse)
   - **Status:** FIXED - Rewrote tests to match actual AuthClient implementation
   - **Remaining:** Need to verify tests actually pass

13. **Mock structure mismatch**
   - **Issue:** Tests referenced `(client as any).http` but actual property is `.client`
   - **Status:** FIXED

#### base-client.test.ts Issues

14. **Mock setup**
   - **Status:** FIXED - Rewrote test to properly mock ky.create()

---

### ❓ @omrag/ui - NOT TESTED YET

**Reason:** UI build is still running, tests haven't executed yet
**Expected:** 5 test files (button, input, card, badge, spinner, utils)
**Potential Issues:** May have similar test/implementation mismatches

---

## Root Cause Analysis

**Primary Issue:** Tests were written speculatively without reading actual implementations first.

**Contributing Factors:**
1. Assumptions about function naming conventions (isValidX vs isX)
2. Assumptions about function behavior (percentage multiplication, plural formatting)
3. Assumptions about API response structures
4. Test environment limitations (navigator.clipboard mocking)

**Lesson Learned:**
- ✅ ALWAYS read implementation files BEFORE writing tests
- ✅ Use TDD properly: write test → implement → refactor
- ✅ Don't assume API structures match types without verification

---

## Fix Plan (Priority Order)

### Priority 1: Quick Wins
- [ ] Fix validation tests (remove non-existent function tests)
- [ ] Fix format tests (read format.ts, update expectations)
- [ ] Fix clipboard hook tests (proper mocking)

### Priority 2: API Client
- [ ] Run api-client tests after above fixes
- [ ] Verify auth-client tests pass with new structure
- [ ] Fix any remaining api-client issues

### Priority 3: UI Tests
- [ ] Wait for UI build to complete
- [ ] Run UI tests
- [ ] Fix any UI test failures

### Priority 4: Coverage
- [ ] Run coverage report
- [ ] Ensure 85% threshold is met across all packages
- [ ] Add tests for uncovered code if needed

---

## Test Infrastructure Status

### ✅ Completed
- Vitest configuration with 85% coverage thresholds
- React Testing Library setup
- Test scripts in all package.json files
- Vitest setup file path fixed (absolute path resolution)
- Storage tests fixed (static methods vs instantiation)

### ⏳ In Progress
- Fixing test/implementation mismatches
- Debugging test failures

### ⏱️ Pending
- Coverage report generation
- Backend integration (pytest + zig tests)

---

## Notes for Future Development

1. **Test Writing Protocol:**
   - ALWAYS read implementation before writing tests
   - Use `Read` tool to examine source files
   - Verify function signatures and return types
   - Check actual behavior, not assumed behavior

2. **Mock Setup:**
   - Verify mock structure matches actual classes/functions
   - Use TypeScript to catch type mismatches early
   - Test the test - run once before writing full suite

3. **Test Environment:**
   - Document browser API limitations (clipboard, geolocation, etc.)
   - Use proper mocking techniques for DOM APIs
   - Consider happy-dom vs jsdom trade-offs

---

## Progress Tracking

**Session Start:** 0/0 tests (no test infrastructure)
**Current Status:** 137/162 tests passing (84.6%)
**Target:** 100% tests passing with 85% code coverage

**Remaining Work:**
- Fix 25 validation/format/hooks tests
- Verify api-client tests (11 tests)
- Run and verify UI tests (unknown count)
- Generate and review coverage reports

---

**Last Updated:** 2025-11-27 10:10 UTC
**Next Steps:** Fix validation tests by removing non-existent function tests
