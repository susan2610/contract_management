
# Contract Management

A Frappe application for managing the contract lifecycle, including contract creation, counterparties, contract versions, review workflows, and electronic signature requests.

The application also includes a Vue 3-based counterparty portal.

## Features

- Contract creation and management.
- Counterparty management.
- Contract version management.
- Contract document uploads.
- Contract review and approval workflows.
- Contract amendments and collaboration.
- Signature Request management.
- Signing layout integration.
- Documenso envelope creation and distribution.
- Manual signature status synchronization.
- Counterparty portal for viewing associated contracts.

## Main DocTypes

| DocType | Description |
|---|---|
| Contract | Stores contract details, ownership, counterparty, and lifecycle information. |
| Contract Version | Maintains different versions of a contract and their uploaded documents. |
| Counterparty | Stores external organization and contact information. |
| Signature Request | Tracks electronic signature requests associated with contracts and versions. |

## Contract Management Workflow

1. Create a Counterparty.
2. Create a Contract.
3. Assign the Contract Owner and Counterparty.
4. Create a Contract Version.
5. Upload the contract PDF.
6. Create a Signature Request.
7. Select the Contract and Contract Version.
8. Open the signing editor and place the required signature and date fields.
9. Save the signing layout.
10. Create a Documenso envelope.
11. Distribute the envelope for signing.
12. Track the signature status.

## Electronic Signature Integration

The application integrates with the companion `docusign_integration` app.

The current workflow supports:

- Two sequential signers.
- Contract Owner as the first signer.
- Counterparty as the second signer.
- Signature and date fields for both signers.
- Envelope creation from a Signature Request.
- Separate distribution of signing invitations.
- Manual status synchronization with Documenso.

Automatic webhook-based synchronization is pending external webhook configuration and end-to-end testing.

## Counterparty Portal

The application includes a Vue 3 frontend built using Frappe UI.

The portal provides authenticated counterparties with access to contracts associated with their organization.

Portal features include:

- Viewing associated contracts.
- Loading and error states.
- Empty-state handling.
- Refresh functionality.
- Light and dark appearance options.

Backend permission checks must control access to contract information.

## Frontend

The frontend is located in:

```text
contract_management/
└── frontend/
```

It uses Vue 3 and Frappe UI.

For frontend development:

```bash
cd apps/contract_management/frontend
npm install
npm run dev
```

Build the frontend using:

```bash
npm run build
```

Refer to `frontend/package.json` for the available scripts.

## Installation

From an existing Frappe bench:

```bash
bench get-app <repository-url>
bench --site <site-name> install-app contract_management
```

After pulling code changes:

```bash
bench --site <site-name> migrate
bench build
```

## Related Application

The `docusign_integration` app provides the Documenso API integration and signing functionality.

Install both applications on the same Frappe site to use the complete electronic-signature workflow.

## Development Notes

- Use clear and descriptive function names.
- Follow Frappe permission checks.
- Keep API methods focused.
- Enforce counterparty portal access on the backend.
- Keep Documenso-specific API logic inside the `docusign_integration` app.
- Never commit API keys, passwords, or webhook secrets.

## License

MIT
