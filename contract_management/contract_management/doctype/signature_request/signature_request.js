// Copyright (c) 2026, Susanna and contributors
// For license information, please see license.txt

frappe.ui.form.on("Signature Request", {
    refresh(frm) {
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
    }
});