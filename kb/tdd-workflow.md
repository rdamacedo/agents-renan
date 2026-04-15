# Backend TDD Workflow

## Testing Strategy Overview

### Test Types

| Type | When to Run | Purpose |
|------|-------------|---------|
| **Domain Acceptance Tests** | Regular TDD workflow | Business scenarios in domain layer, using fakes |
| **Integration Tests** | CI/CD or final verification | Infrastructure setup (API and SPI layers) |

**Fakes** live in test directories, shared across tests, used in domain acceptance tests only.

**Coverage Target**: ≥ 90% line coverage across all three layers (API, Domain, SPI).


## Atomic Commits

Each commit = one complete logical change:
- Focus on one thing (bug fix, feature phase, or refactoring)
- Include related tests with the implementation
- Clear, descriptive commit messages
- Leave the codebase in a working state


## TDD for New Features (Outside-In)

### Phase 1: API Layer — Create Contract
1. Create API controller with request/response handling
2. Create domain port interface (in domain layer)
3. Controller calls domain port (no implementation yet)
4. Create API tests to verify request/response mapping
5. Ensure solution compiles

### Phase 2: Domain Layer — Design & Tests (RED)
1. Create all domain classes and interfaces (signatures only)
2. Create SPI port interfaces (in domain layer)
3. Create reusable fakes for SPI ports (in test directories)
4. Create domain acceptance tests representing business scenarios
5. Tests should fail (RED state) — no domain logic yet

### Phase 3: Domain Layer — Implementation (GREEN)
1. Implement minimal domain logic to make tests pass
2. Focus on making tests pass, not perfection
3. Run domain acceptance tests (fast feedback loop)

### Phase 4: Domain Layer — Refactor
1. Refactor domain code for quality and maintainability
2. Consider KISS, SOLID, design patterns
3. Keep all domain acceptance tests passing

### Phase 5: SPI Layer — Implementation & Tests
1. Implement adapters (repositories, external service clients)
2. Create SPI integration tests with real infrastructure (TestContainers)
3. Run architecture tests to confirm layer dependencies

### Phase 6: Verify
1. Run all tests (API, domain acceptance, SPI integration)
2. Verify ≥ 90% line coverage across all three layers


## TDD for Feature Enhancements

### Small-Scope
1. **RED**: Update existing tests to include new behavior (tests fail)
2. **GREEN**: Implement minimal changes to make tests pass
3. **REFACTOR**: Clean up if needed
4. **VERIFY**: Run full test suite

### Large-Scope
1. Identify one affected area at a time
2. Update tests → implement → run full suite → discover broken tests → fix
3. Repeat until all tests pass
4. Follow layer-by-layer if needed


## TDD for Bug Fixes

1. **REPLICATE (RED)**: Create test that reproduces the bug (fails)
2. **FIX (GREEN)**: Implement minimal code change to make test pass
3. **VERIFY**: Confirm fix, run full suite, check coverage


## Fakes Over Mocks

**Prefer concrete fake implementations** for I/O boundaries:
- **Reusability**: One fake serves all tests
- **Maintainability**: Real code, not mock setup
- **Realistic behavior**: Enforces same constraints as production

**Fake guidelines:**
- Implement the I/O boundary interface
- Use thread-safe collections (ConcurrentHashMap)
- Enforce realistic constraints (unique keys, validation)
- Provide query methods for test verification
- Include reset() method to clear state between tests


## Domain Acceptance Tests (DATs)

### Core Principles
1. **Entrypoint is the API adapter** (controller), not the service directly
2. **Decoupled from internal structure** — only coupled to API contract and I/O boundary
3. **Each test = one business scenario** named in business terms
4. **No infrastructure** — no Spring Boot, no Testcontainers, no Docker
5. **Assert on API output** (proto/DTO response), not domain model internals

### Pattern
1. Instantiate fake SPI implementations (in-memory storage)
2. Instantiate real services with the fakes
3. Instantiate real mappers
4. Instantiate the API adapter with real services and mappers
5. Build a request object
6. Call the controller's public method
7. Assert on the response and verify fake interactions
