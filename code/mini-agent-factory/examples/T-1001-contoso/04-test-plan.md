# Test Plan

| ID | Story | Type | Title | Expected |
|---|---|---|---|---|
| TC-1.1 | US-1 | functional | Happy path: register a warranty claim against a customer's product registration | Record saved and visible on the timeline |
| TC-1.2 | US-1 | negative | Mandatory data missing is blocked | Plug-in blocks the save with a clear message |
| TC-2.1 | US-2 | functional | Happy path: validate that the product is still under warranty before the claim is accepted | Record saved and visible on the timeline |
| TC-2.2 | US-2 | negative | Mandatory data missing is blocked | Plug-in blocks the save with a clear message |
| TC-3.1 | US-3 | functional | Happy path: escalate claims above 500 USD to a service manager for approval | Record saved and visible on the timeline |
| TC-3.2 | US-3 | negative | Mandatory data missing is blocked | Plug-in blocks the save with a clear message |
| TC-4.1 | US-4 | functional | Happy path: see the claim status on the customer timeline | Record saved and visible on the timeline |
| TC-4.2 | US-4 | negative | Mandatory data missing is blocked | Plug-in blocks the save with a clear message |
| TC-SEC.1 | ALL | security | Representative cannot read other business units | No records returned |