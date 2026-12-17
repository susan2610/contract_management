# Contract Management

A Frappe application for managing the complete contract lifecycle, from contract creation and internal review to approval, electronic signing, execution, and amendments.

The application also provides a Vue 3 counterparty portal built with Frappe UI, allowing external counterparties to access their associated contracts without Desk access.

## Project Demo

Watch the demonstration of the Contract Lifecycle Management application:

[**View CLM Project Demo on Google Drive**](https://drive.google.com/drive/folders/1s5wD5Ai_gyHXCnEG7eJGt0ocyg4Ny2kt?usp=drive_link)

## Features

### Contract Management
- Create and manage contracts.
- Maintain counterparty information.
- Assign contract owners.
- Upload and manage contract documents.
- Track contract lifecycle statuses.
- Support contract cancellation and termination.

### Collaboration and Approvals
- Add collaborators to contracts.
- Support contract review and feedback.
- Manage contract approval workflows.
- Support parallel approval decisions.
- Track review and approval progress.

### Version History
- Maintain version history within each Contract using a child table.
- Store version number, document, title, type, change summary, creator, and review status.
- Identify the current contract version.
- Preserve previous document snapshots.
- Automatically add an amendment version when an amendment is successfully executed.

### Contract Amendments
- Create amendments linked to existing contracts.
- Track amendment review and approval.
- Submit approved amendments for electronic signing.
- Update the original contract's version history after successful execution.
- Preserve the original executed contract and previous versions.

### Electronic Signature Management
- Integrate with the companion `docusign_integration` application.
- Create and distribute Documenso signing envelopes.
- Support sequential signing by the Contract Owner and Counterparty.
- Configure signature and date fields for both signers.
- Track signature request statuses.
- Retrieve signed PDF documents.
- Synchronize signing status manually from Documenso.

### Counterparty Portal
- Separate authenticated portal for counterparties.
- No Desk access required for portal users.
- View contracts associated with their organization.
- View contract details and current documents.
- Access contract version information.
- View electronic signature status and signing dates.
- Download contract documents.
- Review contracts and submit feedback.
- Search and filter contracts by status.

## Contract Lifecycle

1. Create a counterparty.
2. Create a contract and assign its owner and counterparty.
3. Upload the initial contract document.
4. Add collaborators for contract review.
5. Maintain document snapshots in the Contract's version history.
6. Submit the contract for internal review and approval.
7. Create a Signature Request and configure signing fields.
8. Create and distribute a Documenso envelope.
9. Track signatures and synchronize the completed signed document.
10. Move the contract to Executed and Active.

## Amendment Lifecycle

1. Create an amendment linked to an existing Executed or Active contract.
2. Describe the proposed changes and upload the amended document.
3. Submit the amendment for review.
4. Obtain approval from the Contract Approver.
5. Submit the amendment for electronic signing.
6. Create and distribute its Documenso envelope.
7. Retrieve the signed PDF after both parties complete signing.
8. Mark the amendment as Executed.
9. Add the signed amendment as a new version snapshot in the original Contract's version history.

## Counterparty Access and Security

- Counterparty users authenticate through the website portal.
- Portal access is associated with an enabled Website User and its Counterparty record.
- Backend methods verify counterparty access before returning contract information or documents.
- Counterparty users do not require Desk access.
- API credentials and webhook secrets must be kept out of source control.

## Frontend

The counterparty portal is built using Vue 3 and Frappe UI.

Frontend source is located in `frontend/`.

Install dependencies:

```bash
cd apps/contract_management/frontend
npm install