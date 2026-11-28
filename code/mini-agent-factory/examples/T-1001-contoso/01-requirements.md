# Requirements · T-1001 · Warranty claim management

Warranty claim management: 4 user stories across 2 entities.

## User stories
### US-1
As a **service representative**, I want **register a warranty claim against a customer's product registration**, so that customers get a faster, consistent outcome.

Acceptance criteria:
- Given valid data, when I register a warranty claim against a customer's product registration, then the result is saved and visible on the record
- Given missing mandatory data, the system blocks the action and explains why

### US-2
As a **service representative**, I want **validate that the product is still under warranty before the claim is accepted**, so that customers get a faster, consistent outcome.

Acceptance criteria:
- Given valid data, when I validate that the product is still under warranty before the claim is accepted, then the result is saved and visible on the record
- Given missing mandatory data, the system blocks the action and explains why

### US-3
As a **service representative**, I want **escalate claims above 500 USD to a service manager for approval**, so that customers get a faster, consistent outcome.

Acceptance criteria:
- Given valid data, when I escalate claims above 500 USD to a service manager for approval, then the result is saved and visible on the record
- Given missing mandatory data, the system blocks the action and explains why

### US-4
As a **service representative**, I want **see the claim status on the customer timeline**, so that customers get a faster, consistent outcome.

Acceptance criteria:
- Given valid data, when I see the claim status on the customer timeline, then the result is saved and visible on the record
- Given missing mandatory data, the system blocks the action and explains why

## Entities
- **Warranty Claim**: Name, Status, Owner, Created on
- **Product Registration**: Name, Status, Owner, Created on

## Open questions
- Which roles may approve exceptions?
- Is historical data migration in scope?