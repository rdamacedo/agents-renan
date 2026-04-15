# Architecture Guidelines

## Hexagonal Architecture

### Layer Definitions

| Layer | Description |
|-------|-------------|
| `domain_models` | Domain entities, value objects, aggregates — contains business logic and rules |
| `application` | Use case orchestration — coordinates domain objects and repositories |
| `api_ports` | API port interfaces (inbound adapters) |
| `api_dto` | Data Transfer Objects for API layer |
| `spi_ports` | SPI port interfaces (outbound adapters) |
| `current_module_api` | Module-specific API adapters (includes generated models like OpenAPI, gRPC/Proto) |
| `current_module_spi` | Module-specific SPI adapters |
| `api` | Cross-module API adapters |
| `spi` | Cross-module SPI adapters |

### Access Rules

| Layer | Can Access |
|-------|------------|
| `current_module_api` | `api_ports`, `api_dto`, `domain_models` |
| `current_module_spi` | `spi_ports`, `domain_models`, `api_ports`, `api_dto` |
| `api` (cross-module) | `api_ports`, `api_dto`, `domain_models` |
| `spi` (cross-module) | `spi_ports`, `domain_models`, `api_ports`, `api_dto` |
| `spi_ports` | `domain_models`, `api_dto` |
| `api_ports` | `domain_models`, `api_dto` |

> **CRITICAL**: `application` layer is **forbidden** from being accessed by other layers.

### Key Principles

1. **Dependencies point inward** — outer layers depend on inner layers, never the reverse
2. **Ports define contracts** — application layer defines interfaces, adapters implement them
3. **Domain is isolated** — domain models have no external dependencies
4. **Adapters are replaceable** — can swap implementations without changing business logic


## Domain-Driven Design Patterns

### Pattern Selection Guide

| Pattern | Use When | Example |
|---------|----------|---------|
| **Entity** | Object has unique identity that persists over time | Case, Customer, Order |
| **Value Object** | Object defined by attributes, no identity needed | Money, Address, CaseId, Priority |
| **Aggregate** | Need to enforce consistency across related entities | CustomerAccount (with Transactions) |
| **Domain Service** | Logic spans multiple entities or doesn't fit in one | CaseAssignmentService, PricingService |
| **Domain Event** | Something significant happened in the domain | CaseCreated, PaymentProcessed |
| **Repository** | Need to persist and retrieve aggregates | CaseRepository, CustomerRepository |

### DDD Best Practices

- Use value objects when there's validation, behavior, or semantic meaning (IDs, money, email)
- Put validation and business logic in domain models, not in services
- Use immutable data classes — business operations return new instances rather than mutating state
- Express business operations as intention-revealing methods, avoid public setters
- Use ubiquitous language from business domain, not technical terms
- Keep domain models free of infrastructure dependencies
- Access database through repository interfaces, not directly from application services


## Entities

Objects with unique identity that persist over time. Identity remains constant even if attributes change.

- Has unique identifier that defines equality (two entities with same ID are equal)
- Override equals/hashCode based on ID only


## Value Objects

Immutable objects defined entirely by their attributes, with no unique identity.

- No unique identifier — equality based on all attributes
- Can contain behavior (operations, comparisons, transformations)
- Use inline value classes for simple wrappers (single property with validation)
- Use data classes for complex value objects (multiple properties)


## Aggregates

Cluster of entities and value objects with a root entity that enforces consistency boundaries.

- Has an aggregate root that controls all access and modifications
- Root enforces invariants across all contained objects
- Defines transaction boundary — save/load aggregate as a unit
- Only root is accessible from outside — child entities are private
- Keep aggregates small to avoid performance issues
- Reference other aggregates by ID only, never by direct object reference
- Expose read-only views of child collections


## Domain Services

Stateless operations that don't naturally belong to a single entity or value object.

- Stateless — no instance variables
- Takes domain objects as parameters, returns domain objects or primitives
- Contains only domain logic, no infrastructure concerns


## Domain Events

Immutable records representing something significant that happened in the domain.

- Past tense naming (CaseCreated, PaymentProcessed, OrderShipped)
- Contains relevant data about what happened (aggregate ID, changed values, timestamp)
- Can trigger side effects in other parts of the system


## Repositories

Abstraction for aggregate persistence that hides infrastructure details.

- Interface defined in domain layer, implementation in infrastructure layer
- Works with complete aggregates, not individual entities
- Returns domain objects, not database entities
- Implementation uses mappers to convert between domain models and persistence entities


## Common Patterns

### Status Enum with Transitions

Use enums for domain status with explicit transition rules. Include a method that validates allowed state transitions to prevent invalid state changes.
