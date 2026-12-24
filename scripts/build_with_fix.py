"""Build schemas/current/visma_external_api-with-fix.yaml from the published spec.

The published spec (schemas/original/visma_external_api.yaml, exactly as Visma
serves it from https://eaccountingapi.vismaonline.com/openapi/v2.json) is
changed in three ways:

  1. Calendar dates. Visma declares every date as date-time, but the
     properties listed in _CALENDAR_DATES hold a calendar date, and the
     accounting code compares and combines them as dates. They are narrowed to
     format: date and carry an x-schema-note saying so. Properties that
     really carry a time of day stay date-time: BalanceAndDateApi.Date
     arrives as 2026-12-09T22:59:59Z, and narrowing it made the bank-account
     listing fail on company 002. A property that should be narrowed too is
     added to the table below.

  2. Restored schemas. schemas/supplement/restored_schemas.yaml holds schemas
     that the current published spec dropped but our supplement client still
     needs; each is added when the published spec has no schema of that name.

  3. The four inline ``RotReducedInvoicingType`` integer properties (customer
  invoice, customer invoice draft, order, quote) become one shared enum
  component, ``RotReducedInvoicingType`` (0 = Normal, 1 = Rot, 2 = Rut), so the
  generated models carry one enum type instead of an anonymous integer.

Usage:  python scripts/build_with_fix.py
"""

from __future__ import annotations

from pathlib import Path

import yaml

_ROOT = Path(__file__).resolve().parent.parent
_ORIGINAL = _ROOT / "schemas/original/visma_external_api.yaml"
_CURRENT = _ROOT / "schemas/current/visma_external_api-with-fix.yaml"
_ENUM_NAME = "RotReducedInvoicingType"
_OWNERS = ("CustomerInvoiceApi", "CustomerInvoiceDraftApi", "OrderApi", "QuoteApi")
_RESTORED = _ROOT / "schemas/supplement/restored_schemas.yaml"
_NOTE = "Visma declares date-time; narrowed to a calendar date by scripts/build_with_fix.py"

_CALENDAR_DATES: dict[str, tuple[str, ...]] = {
    "AllocationPeriodApi": ("BookkeepingDate", "SourceDate",),
    "AllocationPlan": ("BookkeepingStartDate",),
    "Attachment": ("TransactionDate", "DueDate", "PaymentDate",),
    "AttachmentInterpretationApi": ("DocumentDate", "PaymentDueDate",),
    "BankTransactionApi": ("TransactionDate",),
    "CollectiveCustomerInvoiceRelationToOrderApi": ("DeliveryDate",),
    "CompanySettingsApi": ("AccountingLockedTo",),
    "CustomerApi": ("LastInvoiceDate", "AutoInvoiceActivationEmailSentDate", "AutoInvoiceRegistrationRequestSentDate",),
    "CustomerInvoiceApi": ("InvoiceDate", "DueDate", "DeliveryDate", "LastPaymentReminderSentDate", "PaymentDate",),
    "CustomerInvoiceDraftApi": ("InvoiceDate", "DueDate", "DeliveryDate",),
    "CustomerLedgerItemApi": ("DueDate", "InvoiceDate",),
    "CustomerLedgerItemWithVoucherApi": ("DueDate", "InvoiceDate",),
    "DirectDebitCustomerSettingsApi": ("SigningDate", "EndDate", "LatestDirectDebit",),
    "ExchangeRateApi": ("Date",),
    "FiscalYearApi": ("StartDate", "EndDate",),
    "InventoryEventApi": ("BookkeepingDate", "UndoBookkeepingDate",),
    "InventoryItemApi": ("PurchaseDate", "FirstDepreciationDate", "LatestDepreciationDate",),
    "InvoicePaymentApi": ("PaymentDate",),
    "OrderApi": ("OrderDate", "DeliveryDate", "ShippedDateTime",),
    "PaymentVoucherApi": ("VoucherDate",),
    "PaymentVoucherRowApi": ("DeliveryDate",),
    "ProjectApi": ("StartDate", "EndDate",),
    "QuoteApi": ("ApprovedDate", "DeliveryDate", "DueDate", "QuoteDate",),
    "SupplierApi": ("LastInvoiceDate",),
    "SupplierInvoiceApi": ("InvoiceDate", "PaymentDate", "DueDate",),
    "SupplierInvoiceDraftApi": ("InvoiceDate", "PaymentDate", "DueDate",),
    "SupplierInvoiceDraftRowApi": ("DeliveryDate",),
    "SupplierInvoiceOffsetCandidateApi": ("InvoiceDate",),
    "SupplierInvoiceOffsetCreateApi": ("VoucherDate",),
    "SupplierInvoiceRowApi": ("DeliveryDate",),
    "VatRateApi": ("VatRateDate",),
    "VatReportApi": ("StartDate", "EndDate", "RegrettedDate",),
    "VoucherApi": ("VoucherDate",),
    "VoucherDraftApi": ("VoucherDate",),
    "VoucherDraftRowApi": ("DeliveryDate",),
    "VoucherRowApi": ("DeliveryDate",),
    "VoucherWithOverunderPaymentApi": ("VoucherDate",),
    "VoucherWithOverunderPaymentRowApi": ("DeliveryDate",),
    "WebshopOrderApi": ("OrderDate",),
}


def _build(spec: dict) -> dict:
    schemas = spec["components"]["schemas"]
    for owner in _OWNERS:
        properties = schemas[owner]["properties"]
        if properties[_ENUM_NAME].get("type") != "integer":
            raise SystemExit(f"{owner}.{_ENUM_NAME} is not an inline integer; review the spec")
        properties[_ENUM_NAME] = {"$ref": f"#/components/schemas/{_ENUM_NAME}"}
    for owner, names in _CALENDAR_DATES.items():
        for name in names:
            prop = schemas[owner]["properties"][name]
            if prop.get("format") != "date-time":
                raise SystemExit(f"{owner}.{name} is not date-time; review the spec")
            prop["format"] = "date"
            prop["x-schema-note"] = _NOTE
    schemas[_ENUM_NAME] = {
        "type": "integer",
        "enum": [0, 1, 2],
        "format": "int32",
        "title": _ENUM_NAME,
        "description": "Possible values: 0 = Normal, 1 = Rot, 2 = Rut",
    }
    restored = yaml.safe_load(_RESTORED.read_text())["components"]["schemas"]
    for name, schema in restored.items():
        schemas.setdefault(name, schema)
    return spec


def main() -> None:
    spec = _build(yaml.safe_load(_ORIGINAL.read_text()))
    _CURRENT.write_text(yaml.safe_dump(spec, sort_keys=False, allow_unicode=True, width=100))
    print(f"wrote {_CURRENT}")


if __name__ == "__main__":
    main()
