"""Zero-dependency Python client for the BillSchema EN 16931 E-Invoicing API."""

from __future__ import annotations

import base64
import json
from pathlib import Path
from typing import Any, Dict, Optional
import urllib.request

DEFAULT_BASE_URL = "https://billschema.onrender.com"


class BillSchemaClient:
    """Stateless client for generating and parsing Factur-X PDF/A-3, XRechnung 3.0, and Peppol UBL."""

    def __init__(self, api_key: Optional[str] = None, base_url: str = DEFAULT_BASE_URL, timeout: float = 30.0) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _headers(self) -> Dict[str, str]:
        h = {"Content-Type": "application/json", "User-Agent": "billschema-python-sdk/0.1.0"}
        if self.api_key:
            h["X-API-Key"] = self.api_key
        return h

    def _post_json(self, path: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        req = urllib.request.Request(
            f"{self.base_url}{path}",
            data=json.dumps(payload).encode("utf-8"),
            headers=self._headers(),
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def validate(self, invoice: Dict[str, Any]) -> Dict[str, Any]:
        """Validate an invoice dict against EN 16931 / XRechnung / Peppol rules."""
        return self._post_json("/v1/validate", invoice)

    def generate(self, invoice: Dict[str, Any], output_format: str = "FACTURX_PDF", strict: bool = True) -> Dict[str, Any]:
        """Generate Factur-X PDF/A-3 ('FACTURX_PDF'), UBL 2.1 ('UBL_XML'), or CII ('CII_XML')."""
        return self._post_json(
            "/v1/generate",
            {"invoice": invoice, "output_format": output_format, "strict": strict},
        )

    def generate_pdf(self, invoice: Dict[str, Any], strict: bool = True) -> bytes:
        """Generate and return raw Hybrid Factur-X / ZUGFeRD 2.3 PDF/A-3b bytes."""
        res = self.generate(invoice, output_format="FACTURX_PDF", strict=strict)
        return base64.b64decode(res["pdf_base64"])

    def transform_stripe(
        self,
        stripe_invoice: Dict[str, Any],
        profile: str = "EN16931",
        output_format: str = "FACTURX_PDF",
    ) -> Dict[str, Any]:
        """Convert a Stripe invoice or webhook event into a compliant European e-invoice."""
        return self._post_json(
            "/v1/stripe/transform",
            {"stripe_invoice": stripe_invoice, "profile": profile, "output_format": output_format},
        )

    def parse_file(self, file_path: str | Path) -> Dict[str, Any]:
        """Extract normalized JSON and EN 16931 validation report from a Factur-X PDF or UBL/CII XML file."""
        raw = Path(file_path).read_bytes()
        b64 = base64.b64encode(raw).decode("ascii")
        return self._post_json("/v1/parse", {"content_base64": b64})
