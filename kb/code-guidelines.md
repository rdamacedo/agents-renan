# Code Guidelines

## SOLID Principles

- **Single Responsibility**: Each class has one reason to change
- **Open/Closed**: Open for extension, closed for modification
- **Liskov Substitution**: Subtypes must be substitutable
- **Interface Segregation**: Clients depend on specific interfaces
- **Dependency Inversion**: Depend on abstractions, not concretions

Keep code simple and readable (KISS).


## Function Design

- **Maximum 3-4 parameters** — use parameter object/data class if more
- **Clarity over brevity** — prioritize readability and cohesion over artificial line limits
- **Command-Query Separation (CQS)**: Functions either change state (command) OR return data (query), not both


## Naming Conventions

- **Reveal intent** — names should clearly express purpose without comments
- **No abbreviations** — use `customerId` not `custId`, `address` not `addr`
- **Boolean prefixes** — use `is`, `has`, `can`, `should` (e.g., `isActive`, `hasPermission`)
- **Avoid vague names** — names like Manager, Helper, Util, Handler become dumping grounds. Use specific names that describe actual responsibility


## Dependency Injection

- **Use constructor injection** — avoid field injection and service locators
- **Inject interfaces, not implementations** — depend on abstractions


## Immutability

- **Value Objects are immutable** — use `val` and return new instances for changes
- **Entities can be mutable** — but encapsulate state changes through methods
- **Defensive copying** — return `.toList()` for collections to prevent external mutation
- **Immutable collections in public APIs** — use `List` not `MutableList` in return types


## Error Handling

- **Fail fast** — validate inputs immediately at function entry
- **Domain exceptions in core** — create domain-specific exceptions for business rule violations
- **Never swallow exceptions** — always log or re-throw


## Logging

### Log Levels
- **ERROR**: Unhandled exceptions, system failures, data corruption
- **WARN**: Deprecated API usage, poor performance, recoverable errors
- **INFO**: Important business events (user login, order placed, payment processed)
- **DEBUG**: Detailed diagnostic information (method entry/exit, variable values)

### What to Log
- Application lifecycle (startup/shutdown)
- Use-case and adapter boundaries with operation context
- Adapter calls and responses (success/failure, duration, status codes)
- Business events, security events, errors, state changes

### Never Log
- Passwords, secrets, credit card numbers, session tokens, API keys
- PII: names, emails, phone numbers, addresses, SSN
- Use IDs instead of PII, mask sensitive fields if logging is necessary

### Practices
- Use structured logging with key-value pairs
- Include correlation IDs to trace requests across services
- Log at appropriate levels


## Security

### Input Validation
- Validate all inputs at entry points (length, format, allowed values)
- Use domain validation in value objects and entities

### Injection Prevention
- Use parameterized queries or ORM for database access (never string concatenation)
- Apply output-context-specific escaping/encoding at render/execution boundaries

### Secrets Management
- Never hardcode secrets, API keys, or passwords in code
- Use environment variables or secure secret management systems
- Hash passwords with BCrypt or Argon2

### PII Handling
- Log only IDs, never full PII
- Mask PII if logging is necessary
- Never expose PII in error messages or stack traces to end users


## Performance

- **Avoid N+1 queries** — batch fetch related entities
- **Use appropriate data structures** — Map for lookups (O(1)), not List.find() (O(n))


## Type Safety

- **Avoid `Any` type** — use specific types for type safety
- **Avoid entire namespace in declarations** — use imports instead of fully qualified names


## Code Documentation

- **Avoid redundant comments** — code should be self-documenting
- **Only add comments** to explain:
  - Complex business logic or algorithms
  - Non-obvious decisions or workarounds
  - Why something is done, not what
