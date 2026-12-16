frappe.ui.form.on("Signature Request", {
    contract(frm) {
        if (!frm.doc.contract) {
            frm.set_value("version", "");
            return;
        }

        frappe.db.get_value(
            "Contract",
            frm.doc.contract,
            "contract_version"
        ).then(r => {
            const current_version = r.message?.contract_version;
            if (current_version) {
                frm.set_value("version", current_version);
            } else {
                frm.set_value("version", "");
                frappe.msgprint(
                    "This Contract does not have a current version set."
                );
            }
        });
    },
    refresh(frm) {
        if (frm.doc.status === "Draft" && !frm.doc.document_id) {
            frm.add_custom_button("Create Documenso Envelope", () => {
                frappe.confirm(
                    "Create a Documenso envelope using the saved signing layout?",
                    () => {
                        frappe.call({
                            method: frm.doc.contract_amendment
                                ?
                            "docusign_integration.services.envelopes.create_envelope_from_amendment_signature_request"
                                :
                            "docusign_integration.services.envelopes.create_envelope_from_signature_request",
                            args: {
                                signature_request_name: frm.doc.name
                            },
                            freeze: true,
                            freeze_message: "Creating Documenso envelope...",
                            callback(r) {
                                if (!r.exc && r.message) {
                                    frappe.msgprint({
                                        title: "Envelope Created",
                                        message: `Envelope ID: ${r.message.envelope_id}<br><br>Signer 1: ${r.message.recipients[0].email}<br>Signer 2: ${r.message.recipients[1].email}<br><br>No invitations have been sent yet.`,
                                        indicator: "green"
                                    });
                                    frm.reload_doc();
                                }
                            }
                        });
                    }
                );
            });
        }

        if (frm.doc.status === "Draft" && frm.doc.document_id) {
            frm.add_custom_button("Distribute for Signing", () => {
                frappe.confirm(
                    "Distributing this envelope will send signing invitations. Continue?",
                    () => {
                        frappe.call({
                            method: "docusign_integration.services.distribution.distribute_envelope_for_signature_request",
                            args: {
                                signature_request_name: frm.doc.name
                            },
                            freeze: true,
                            freeze_message: "Distributing envelope...",
                            callback(r) {
                                if (!r.exc) {
                                    frappe.show_alert("Envelope distributed successfully.");
                                    frm.reload_doc();
                                }
                            }
                        });
                    }
                );
            });
        }

        if (["Sent", "In Progress"].includes(frm.doc.status) && frm.doc.document_id) {
            frm.add_custom_button("Sync Status", () => {
                frappe.call({
                    method: "docusign_integration.services.distribution.sync_signature_request_status",
                    args: {
                        signature_request_name: frm.doc.name
                    },
                    freeze: true,
                    freeze_message: "Checking Documenso status...",
                    callback(r) {
                        if (!r.exc && r.message) {
                            frappe.msgprint(
                                `Documenso status: ${r.message.envelope_status}<br>Frappe status: ${r.message.signature_request_status}`
                            );
                            frm.reload_doc();
                        }
                    }
                });
            });
        }
    }
});
