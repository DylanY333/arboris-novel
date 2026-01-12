# Factory Patch Delivery SSOT v1

## Purpose
Freeze the single accepted patch delivery format for Factory apply.

## Rules
- Only *.format.patch files are accepted.
- *.cached.patch and *.diff.patch MUST be rejected.
- Rejection reason_code MUST be patch_not_format_patch.
