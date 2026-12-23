# Contract Lifecycle Management System

A Contract Lifecycle Management (CLM) application built using the Frappe Framework to manage contracts throughout their lifecycle, from creation and internal review to approval, electronic signing, execution, amendments, and counterparty collaboration.

The system provides a centralized platform for managing contractual documents, maintaining version history, coordinating internal stakeholders, tracking approvals, and integrating electronic signatures through Documenso.

## Demo

Watch the complete project demonstration:

[View CLM Project Demo](https://drive.google.com/drive/folders/1s5wD5Ai_gyHXCnEG7eJGt0ocyg4Ny2kt?usp=drive_link)

The demonstration covers:

Contract Creation → Collaborator Assignment → Internal Review → Approval → Documenso Signing → Contract Execution → Counterparty Portal → Contract Amendment

## Project Highlights

- Centralized contract lifecycle management.
- Contract creation and document management.
- Contract version history maintained within the Contract document.
- Collaborator assignment and review coordination.
- Role-based contract approval workflows.
- Documenso electronic signature integration.
- Contract amendment management.
- Dedicated Counterparty Portal.
- Contract status and signing progress tracking.

## Project Overview

Organizations often manage contracts through disconnected documents, emails, and manual approval processes. This can lead to inconsistent document versions, delayed approvals, limited visibility into signing progress, and difficulty tracking contract changes.

This application addresses these challenges by providing:

- Centralized contract creation and management.
- Internal review and approval through Frappe Workflows.
- Contract version history maintained within the Contract document.
- Collaborator assignment and review coordination.
- Electronic signature integration through Documenso.
- Contract amendment management linked to original contracts.
- A dedicated Counterparty Portal for external contract access and collaboration.
- Tracking of contract status and signature progress.

## Features

### Contract Management

- Create and manage contracts using a structured Contract DocType.
- Support different contract types.
- Assign contract owners and counterparties.
- Maintain contract dates, documents, and lifecycle statuses.
- Submit contracts into internal review and approval workflows.
- Track contracts through signing, execution, and active stages.

### Contract Version History

- Maintain contract version history within the Contract document.
- Store version number, document, title, type, change summary, creator, and review status.
- Identify the current version of a contract.
- Preserve previous document snapshots.
- Update the current version document with the signed PDF after successful signing.
- Record executed amendments as new entries in the original contract's version history.

Version history is implemented as a child table inside the Contract DocType rather than as an independent version-management workflow.

### Collaborator Management

- Assign multiple collaborators to contracts.
- Support different collaborator responsibilities:
  - Legal Reviewer
  - Finance Reviewer
  - Business Reviewer
  - Compliance Reviewer
  - Other
- Track collaborator information and review details.
- Support collaboration during the internal contract review process.

### Contract Approval Workflow

Contract approvals are managed using Frappe Workflow.

The workflow supports:

- Internal review.
- Submission for approval.
- Approval and rejection actions.
- Role-based workflow transitions.
- Contract status tracking.
- Approval by authorized Contract Approvers.

The workflow supports parallel approval decisions rather than requiring every approver to act sequentially.

### Contract Amendment Management

- Create amendments linked to existing contracts.
- Maintain amendment numbers, titles, reasons, effective dates, and supporting documents.
- Allow amendments for contracts that are Executed or Active.
- Manage amendments through a separate approval workflow.
- Obtain approval before sending amendments for signature.
- Track amendment signing independently from the original contract.
- Mark amendments as Executed after successful signing.
- Add executed amendment documents to the original contract's version history.

The original executed contract is preserved, while subsequent changes are managed through linked amendments.

### Documenso Electronic Signature Integration

- Integrate with the separate Documenso Integration application.
- Create signature requests from Frappe Desk.
- Configure signer information and signature field positions.
- Create and distribute Documenso envelopes.
- Support signing by multiple parties.
- Track signature request status and signer information.
- Retrieve completed signed PDF documents.
- Update the related contract or amendment after successful completion.

### Counterparty Portal

A dedicated Vue-based portal allows external counterparties to access their contractual information without requiring access to Frappe Desk.

Portal capabilities include:

- Counterparty authentication.
- Access to contracts associated with the logged-in counterparty.
- Contract listing and status information.
- Search and contract status filters.
- Contract details and document access.
- Version history visibility.
- Signature request status and signer information.
- Review and feedback functionality.
- Access-controlled document viewing and downloading.

The portal uses Frappe APIs to retrieve contract information and enforce counterparty access restrictions.

### Counterparty Portal Screenshots

1. **Counterparty Login**

   ![Counterparty Login](Screenshots/Counterparty%20Portal%20Login.png)

2. **Counterparty Dashboard**

   ![Counterparty Dashboard](Screenshots/Counterparty%20Portal%20Dashboard.png)

3. **Contract Listing**

   ![Contract Listing](Screenshots/Counterparty%20Portal%20Contracts.png)

4. **Contract Details**

   ![Contract Details](Screenshots/Counterparty%20Portal%20Contract%20Details.png)

5. **Review History**

   ![Review History](Screenshots/Counterparty%20Portal%20Review%20History.png)

### Role-Based Access Control

The application uses Frappe roles and permissions to control access to contract records and workflow actions.

| Role | Responsibility |
|---|---|
| Contract Manager | Create and manage contracts and amendments |
| Contract Reviewer | Review contractual documents |
| Contract Approver | Approve or reject contracts and amendments |
| Counterparty | Access assigned contracts through the external portal |
| System Manager | System administration and configuration |

## Technology Stack

| Layer | Technology |
|---|---|
| Framework | Frappe Framework |
| Backend | Python |
| Database | MariaDB |
| Cache and Queue | Redis |
| Frontend | Vue 3 |
| UI Components | Frappe UI |
| Build Tool | Vite |
| Electronic Signatures | Documenso API v2 |
| Integration | Custom Frappe application |

## System Architecture

The project is organized into two Frappe applications:

### contract_management

Responsible for the core Contract Lifecycle Management functionality:

- Contract and amendment DocTypes.
- Contract version history.
- Collaborator management.
- Contract and amendment workflows.
- Counterparty management.
- Counterparty Portal APIs.
- Vue-based portal frontend.
- Contract lifecycle logic.

### docusign_integration

Responsible for communication with Documenso:

- Documenso Settings.
- API communication.
- Envelope creation and distribution.
- Signature request handling.
- Signed PDF retrieval.
- Webhook event processing.
- Signing completion synchronization.

The two applications work together to provide the complete contract signing lifecycle.

## Installation

### Requirements

- Frappe Framework and Frappe Bench.
- Python.
- Node.js and npm.
- MariaDB.
- Redis.
- A Documenso account with API access.

### Get the Applications

From your Frappe Bench directory:

```bash
bench get-app https://github.com/susan2610/docusign_integration.git --branch develop
bench get-app https://github.com/susan2610/contract_management.git --branch develop
```

Create a site if you do not already have one:

```bash
bench new-site your-site-name
```

Install the applications:

```bash
bench --site your-site-name install-app docusign_integration
bench --site your-site-name install-app contract_management
```

Run the development server:

```bash
bench start
```

Replace `your-site-name` with your actual Frappe site name.

## Configuration

### Documenso Configuration

Configure Documenso Settings in Frappe Desk with:

- API Base URL.
- API Token.
- Webhook Secret.
- Signing configuration.
- Signature field positions.
- Date format and timezone.

API Base URL:

```text
https://app.documenso.com/api/v2
```

### Webhook Configuration

Configure the following endpoint in Documenso:

```text
https://your-domain/api/method/docusign_integration.services.webhooks.receive_documenso_webhook
```

Replace `your-domain` with the publicly accessible URL of your Frappe site.

The webhook secret must match the secret configured in Documenso Settings.

Keep API credentials and webhook secrets confidential.

## Contract Lifecycle Workflow

A typical contract lifecycle follows these stages:

1. Contract creation by the Contract Manager.
2. Counterparty and collaborator assignment.
3. Internal review.
4. Submission for approval.
5. Approval or rejection through the Frappe Workflow.
6. Creation of a Documenso Signature Request.
7. Envelope distribution to the signers.
8. Electronic signing by the required parties.
9. Retrieval of the signed PDF.
10. Contract execution and activation.
11. Subsequent changes managed through linked amendments.

## Amendment Workflow

Amendments follow a separate lifecycle:

1. Create an amendment linked to an existing Executed or Active contract.
2. Enter the amendment details and supporting document.
3. Submit the amendment for review.
4. Obtain approval from the Contract Approver.
5. Send the amendment for signature.
6. Create and distribute its Documenso envelope.
7. Obtain the required signatures.
8. Retrieve the completed signed document.
9. Mark the amendment as Executed.
10. Add the signed amendment as a new version-history entry in the original contract.

## Testing and Verification

The following functionality has been exercised during development:

- Contract creation and lifecycle workflows.
- Collaborator assignment.
- Contract approval and rejection.
- Contract version-history updates.
- Amendment creation and approval.
- Documenso API connection.
- Signature request creation and distribution.
- Two-party electronic signing.
- Signed PDF retrieval.
- Contract execution through manual synchronization.
- Amendment execution through manual synchronization.
- Amendment version-history updates.
- Counterparty authentication and contract access.
- Portal document access and signature status display.

Webhook endpoint reachability and test-event delivery have also been checked. Full automatic completion processing for an actual completed envelope remains subject to end-to-end verification.

## Repositories

- [Contract Management](https://github.com/susan2610/contract_management)
- [Documenso Integration](https://github.com/susan2610/docusign_integration)

## Demo

[View Project Demonstration](https://drive.google.com/drive/folders/1s5wD5Ai_gyHXCnEG7eJGt0ocyg4Ny2kt?usp=drive_link)
