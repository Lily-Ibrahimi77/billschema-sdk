# BillSchema SDK — Factur-X, ZUGFeRD 2.3, XRechnung 3.0 & Peppol UBL for Python & Stripe

[![EN 16931 Compliant](https://img.shields.io/badge/EN_16931-Compliant-10b981)](https://billschema.onrender.com)
[![Zero Payload Retention](https://img.shields.io/badge/Privacy-Zero_Retention-38bdf8)](https://billschema.onrender.com)

Lightweight, zero-dependency Python & JavaScript client examples for **[BillSchema](https://billschema.onrender.com)** — the stateless European e-invoicing API built for global SaaS and Stripe teams.

- **Try the Free Browser Validator & Playground (No Signup):** [https://billschema.onrender.com/#playground](https://billschema.onrender.com/#playground)
- **Free XRechnung 3.0 Validator:** [https://billschema.onrender.com/tools/xrechnung-validator](https://billschema.onrender.com/tools/xrechnung-validator)
- **Free Factur-X / ZUGFeRD PDF/A-3 Inspector:** [https://billschema.onrender.com/tools/factur-x-validator](https://billschema.onrender.com/tools/factur-x-validator)
- **Stripe to EU E-Invoice Converter:** [https://billschema.onrender.com/tools/stripe-to-einvoice](https://billschema.onrender.com/tools/stripe-to-einvoice)

---

## Why SaaS Teams Use BillSchema

1. **Solves the Stripe `€0.01` `BR-CO-15` Rejection:** US billing engines calculate VAT per line item, whereas European `EN 16931` mandates VAT per tax-rate bucket (`BG-23`). BillSchema automatically reconciles penny rounding into `BT-114` (`PayableRoundingAmount`) with an explicit audit record.
2. **Human-Readable Error Fixes:** Replaces cryptic 40-line XML Schematron XPath dumps with exact JSON pointers (`seller.vat_id`, `lines[0].tax_rate`) and copy-paste fix suggestions.
3. **Bidirectional (Outbound + Inbound):**
   - **Generate:** Clean JSON or raw Stripe `invoice` webhook $\rightarrow$ **Factur-X 1.07 / ZUGFeRD 2.3 Hybrid PDF/A-3b**, **German XRechnung 3.0 (KoSIT)**, or **Peppol BIS Billing 3.0 (UBL 2.1)**.
   - **Parse:** Any incoming supplier Factur-X PDF or UBL/CII XML $\rightarrow$ **Normalized JSON + EN 16931 Compliance Verdict**.
4. **100% Stateless Zero-Retention:** Invoice payloads are transformed strictly in memory and never stored on disk.

---

## 1. Python Quickstart (Zero External Dependencies)

Copy [`billschema_client.py`](./billschema_client.py) or call the REST API directly:

```python
from pathlib import Path
from billschema_client import BillSchemaClient

client = BillSchemaClient(api_key="BSLIVE-YOUR-API-KEY")  # Omit key for free sandbox testing

# 1) Generate a Hybrid Factur-X / ZUGFeRD 2.3 PDF/A-3b E-Invoice
pdf_bytes = client.generate_pdf(
    {
        "invoice_number": "INV-2027-001",
        "issue_date": "2027-01-05",
        "due_date": "2027-02-04",
        "currency": "EUR",
        "profile": "XRECHNUNG_3",
        "buyer_reference": "991-12345-67",
        "seller": {
            "name": "Nordic Cloud Systems AB",
            "country_code": "SE",
            "vat_id": "SE556677889901",
            "electronic_address": "billing@nordiccloud.io",
            "street": "Sveavägen 44",
            "city": "Stockholm",
            "postal_code": "11134",
            "contact_name": "Billing Team",
            "contact_phone": "+46 8 501 234 56",
            "contact_email": "billing@nordiccloud.io",
        },
        "buyer": {
            "name": "Munich Design Studio GmbH",
            "country_code": "DE",
            "vat_id": "DE123456789",
            "electronic_address": "ap@munichdesign.de",
            "street": "Maximilianstraße 12",
            "city": "München",
            "postal_code": "80539",
        },
        "lines": [
            {
                "id": "1",
                "name": "Pro SaaS Subscription (Annual)",
                "quantity": "1",
                "unit_code": "C62",
                "unit_price": "1200.00",
                "tax_category": "AE",
                "tax_rate": "0.00",
            }
        ],
        "payment": {
            "type_code": "58",
            "iban": "DE89370400440532013000",
            "payment_terms": "Net 30 days - Reverse charge",
        },
    }
)
Path("INV-2027-001-facturx.pdf").write_bytes(pdf_bytes)

# 2) Parse & audit any incoming supplier Factur-X PDF or XRechnung/Peppol XML
parsed = client.parse_file("INV-2027-001-facturx.pdf")
print("Valid EN 16931?", parsed["report"]["valid"])
print("Total:", parsed["report"]["totals"]["tax_inclusive_amount"])
```

---

## 2. Node.js / TypeScript Stripe Webhook Example

```ts
// Automatically convert finalized Stripe invoices into Factur-X PDF/A-3b
export async function stripeToFacturX(stripeEvent: unknown, apiKey: string): Promise<Buffer> {
  const res = await fetch("https://billschema.onrender.com/v1/stripe/transform", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-API-Key": apiKey,
    },
    body: JSON.stringify({
      stripe_invoice: stripeEvent,
      profile: "EN16931",
      output_format: "FACTURX_PDF",
    }),
  });

  if (!res.ok) {
    throw new Error(`BillSchema validation failed: ${await res.text()}`);
  }
  const { artifact } = await res.json();
  return Buffer.from(artifact.pdf_base64, "base64");
}
```

---

## Get a Production API Key
Start testing free in the [Live Playground](https://billschema.onrender.com/#playground) or grab a production API key (`$39/mo` for 1,000 invoices) at **[billschema.onrender.com](https://billschema.onrender.com/#pricing)**.
