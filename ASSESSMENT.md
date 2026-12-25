# Assessment guide

Use this guide during an authorised interview and document review. Define the scope and roles first. Do not request passwords, secrets or unrestricted data access. Keep real client evidence and completed reports outside this public repository.

## 1. Business context

Understand the organisation: its services, goals, problems, size and departments.

**Questions:** Which services do you provide? Who benefits? Which problem costs the most time or money? What is in scope?

**Evidence to request:** Service descriptions, an organisation chart, available performance measures and the agreed scope.

**Record:** evidence reference, verification status, gap, accountable owner and next step.

## 2. Business processes

Follow real work from the first request to the final result. Find delays, repeated steps and exceptions.

**Questions:** How does a request start and finish? Who makes decisions? Where do people wait, repeat work or enter data manually?

**Evidence to request:** A map of a real process, authorised and de-identified examples, processing times and waiting times.

**Record:** evidence reference, verification status, gap, accountable owner and next step.

## 3. Data

Identify data sources, formats, volumes, quality, sensitivity, ownership and update frequency.

**Questions:** Where is the data? How many records or files exist, and how fast do they grow? Which source is authoritative? Who may use it?

**Evidence to request:** Data inventory, access rules, authorised samples, quality and freshness measures.

**Record:** evidence reference, verification status, gap, accountable owner and next step.

## 4. Knowledge

Identify the information employees need and check whether it is current and approved.

**Questions:** Are procedures documented? Who approves them? How is the valid version identified? What knowledge exists only in people’s heads?

**Evidence to request:** Document register, source owners, versions, approval dates and known conflicts.

**Record:** evidence reference, verification status, gap, accountable owner and next step.

## 5. Technology

Understand existing software, databases, interfaces and dependencies.

**Questions:** Which systems are used? Can they export data or provide an interface? What are their performance, availability and connectivity limits?

**Evidence to request:** System and integration inventory, dependency maps, interface specifications and authorised tests.

**Record:** evidence reference, verification status, gap, accountable owner and next step.

## 6. Policies and business rules

Understand the rules, decisions, exceptions and approval limits that govern work.

**Questions:** What counts as an emergency? Who can approve costs? Which conditions and exceptions apply? Who owns each rule?

**Evidence to request:** Approved policies, version history, decision tables, exceptions and accountable roles.

**Record:** evidence reference, verification status, gap, accountable owner and next step.

## 7. Identity, security and trust

Identify who may read, change, execute and approve, and where trust boundaries exist.

**Questions:** Who may read or change the data? Who can approve an action? How is unauthorised access refused? What crosses an organisational boundary?

**Evidence to request:** Access matrix, documented configuration and authorised tests that demonstrate access denial.

**Record:** evidence reference, verification status, gap, accountable owner and next step.

## 8. People and organisation

Understand responsibilities, skills, decision owners and readiness for change.

**Questions:** Who owns each process? Who takes responsibility for exceptions? What skills and training are needed?

**Evidence to request:** Interviews with relevant roles, responsibility mapping and a measurable training and adoption plan.

**Record:** evidence reference, verification status, gap, accountable owner and next step.

## 9. Risk, privacy and governance

Understand possible harm, sensitive operations, oversight, evidence and recovery.

**Questions:** What can happen if a system fails? Which data must not be shared? What needs human approval? How will you recover and review decisions?

**Evidence to request:** Risk register, retention rules, approval workflows and evidence of recovery or audit when available.

**Record:** evidence reference, verification status, gap, accountable owner and next step.

## 10. Business value

Measure the current cost and effort, the expected benefit and the cost of implementation and operation.

**Questions:** How many requests are handled? How much time and money do they take? What is a successful result? What will it cost to maintain?

**Evidence to request:** Dated baseline measurements, cost and benefit assumptions and agreed acceptance criteria.

**Record:** evidence reference, verification status, gap, accountable owner and next step.

## Data inventory

Complete one entry per source. Use appropriate units and distinguish current volume from growth. Record "unknown" instead of guessing.

| Field | What to record | Result |
|---|---|---|
| Data source | Name or reference of the source. | — |
| Data type | Structured records, documents, email, images or another format. | — |
| Data volume | Current number of records, files or bytes, and growth rate. | — |
| Storage location | A non-sensitive reference to where data is stored. | — |
| Data owner | The person or role accountable for the data. | — |
| Data steward | The person or role responsible for managing it. | — |
| Data sensitivity | The classification and relevant restrictions. | — |
| Data quality | Completeness, accuracy, duplication and consistency. | — |
| Data freshness | Age of the data and how often it is updated. | — |
| Access rights | Who may read, modify or use the source. | — |
| Integration methods | Available interfaces or authorised export options. | — |
| Retention policy | Retention and deletion requirements. | — |

## Policy and access matrix

| Action | Role | Read | Modify | Execute | Approve | Condition or exception | Evidence |
|---|---|---|---|---|---|---|---|
| Example only: approve a service cost | Authorised approver | In scope | No | No | Yes | Exact quote version and approved limit | — |

Record permitted and forbidden actions explicitly. Distinguish declared permissions from enforced permissions. Do not assume a manager can access everything.

## Use case assessment

For each use case record: ID, problem, scope, beneficiary, owner, volume, baseline, data sources, rules, access requirements, alternatives, costs, risks, evidence, uncertainty, readiness, acceptance criteria and approval owner.

### Illustrative example: property maintenance

| Task | Possible solution |
|---|---|
| Calculate service costs | Deterministic automation |
| Understand and classify fault reports | AI assistance |
| Answer from approved documents | Knowledge retrieval (RAG) |
| Book a technician | Business rules |
| Approve an exceptional cost | Human approval |
| Execute actions with undefined permissions | Blocked |

These are examples, not findings about a real company.

## Evidence register

| Evidence ID | Source and version | Date | Scope | Status | Reviewer | Limits |
|---|---|---|---|---|---|---|
| E-001 | Non-sensitive reference | — | — | Unknown | — | — |

- **Verified:** Relevant evidence supports the statement within a defined scope.
- **Declared:** An authorised person stated it; it has not yet been verified.
- **Partially verified:** The available evidence is incomplete.
- **Contradicted:** Available evidence conflicts with the statement.
- **Unknown:** There is not enough information to reach a conclusion.
- **Not applicable:** The item is outside the defined scope, with a reason recorded.

Do not fill gaps with guesses. Request clarification or record unknown or contradictory information. Decide readiness separately for each proposed use case.

## Recommendation and acceptance

What is the problem? What supports it? What alternatives exist? Why this solution? What prerequisites and permissions are required? Who is responsible? What could go wrong? How will success be measured? When should the pilot stop or roll back?
