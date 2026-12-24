# Visma External API Schema Changelog

All notable changes to the Visma eAccounting API schema will be documented in this file.

## Schema Versions

### Current: v2.1 (2026-12-10) - Current published spec

**Source:** https://eaccountingapi.vismaonline.com/openapi/v2.json (the file the
Scalar page at /scalar/v2 loads), OpenAPI 3.1.1 as downloaded from the developer
portal. Saved unchanged as `schemas/original/visma_external_api.yaml`.

**Changes from v2.0:**
- 164 paths and 186 schemas, down from 250 and 282. The endpoints Visma no
  longer publishes are internal or mobile ones (Amili, Kivra, webhooks,
  statistics, dry runs, batch calls, histories). Every endpoint the Accounting
  service uses is still published.
- `FiscalYearCreateApi` and `/customerinvoicedrafts/{id}/print` are new.
  `OrderApi.OrderDate`, `QuoteApi.QuoteDate`, `QuoteApi.DueDate`,
  `VoucherApi.VoucherDate` and `ProjectApi.StartDate` are now required.
- Every date is `date-time`, including `BalanceAndDateApi.Date`, which really
  does carry a time of day (`2026-12-09T22:59:59Z`).

**Our patched copy** (`schemas/current/visma_external_api-with-fix.yaml`) is now
built by `scripts/build_with_fix.py` instead of edited by hand:
- 71 properties that hold a calendar date are narrowed to `format: date`, each
  with an `x-schema-note`. `BalanceAndDateApi.Date` is no longer one of them;
  narrowing it broke the bank-account listing on production data.
- The four inline `RotReducedInvoicingType` integers become one shared enum.
- Schemas the published spec dropped but the supplement client still uses are
  restored from `schemas/supplement/restored_schemas.yaml`.

---

### v2.0 (2026-02-17) - PascalCase Migration

**Changes from v1.0:**
- **Replaced camelCase spec with Visma's new PascalCase spec** (.NET 8 upgrade)
  - Field names now PascalCase: `Id`, `Code`, `VatRate`, `StartDate`, `Name`
  - Wrapper keys PascalCase: `Data`, `Meta`, `CurrentPage`, `PageSize`
  - Nullable fields use OpenAPI 3.1.1 style `type: [string, "null"]`
  - Consolidated 9 duplicate `RotReducedInvoicingType` enum definitions (same fix, updated count)
- **Old camelCase spec archived** to `schemas/original/visma_external_api.yaml`
- **Generated models** now have `Field(alias='VatRate')` matching live API directly
- **Removed all runtime key transformation code**:
  - `_pascal_to_camel` / `_transform_visma_response` from VismaAPIClient
  - `_to_snake` / `_snake_keys` from 9 adapter files
  - Dual-key `item.get("camelCase") or item.get("PascalCase")` from 5 service files

**Why:** Visma confirmed .NET 8 upgrade (2026-02-03). PascalCase is now the canonical format
in both the live API and the published OpenAPI spec.

**Date Updated:** 2026-02-17
**Source:** Visma eAccounting API v2 (PascalCase / .NET 8)
**Last Fetched:** 2026-02-17

---

### v1.0 (2024-02-08)

**Changes from previous version:**
- Consolidated 6 duplicate `RotReducedInvoicingType` enum definitions into single shared component
  - **Breaking Change Fix**: All inline enum definitions replaced with `$ref` to shared schema component
  - Impact: Fixes type compatibility issues in generated DTOs
  - Files affected: CustomerInvoiceApi, CustomerInvoiceDraftApi, OrderApi, QuoteApi, and others

**Date Updated:** 2024-02-08
**Source:** Visma eAccounting API v2
**Last Fetched:** 2024-02-08

---

## How to Track Updates

1. **Automatic Detection**: GitHub Actions runs weekly to detect schema changes
2. **Manual Check**: Run `./scripts/fetch-latest-schema.sh` to manually check for updates
3. **Review Process**: Schema updates create PRs for review before merging
4. **Archive**: Previous versions are archived in `schemas/archive/`

## Schema Update Process

When Visma updates their schema:

1. ✅ GitHub Action detects the change
2. ✅ Automatic PR is created with the diff
3. ✅ Team reviews for breaking changes
4. ✅ Once approved, version is bumped and merged
5. ✅ Main codebase fetches updated schema via git submodule

## Reporting Issues

If you notice schema inconsistencies or need to update manually:
- Edit `scripts/fetch-latest-schema.sh` to point to the source
- Run the script and commit changes
- Create a PR describing the update

---

## Archive

Previous schema versions and release notes can be found in `schemas/archive/`
