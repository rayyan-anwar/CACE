# CACE plans and licensing

Copyright (c) 2026 Rayyan Anwar.

## Proposed model

| Plan | Proposed price | Billing |
|---|---:|---|
| Community | ₹0 | Free forever |
| Personal | ₹499 | One-time |
| Professional | ₹999 | One-time |
| Business / Education | Custom | Quotation |

These are planning prices, not active offers.

## Current beta

CACE remains freely usable. No feature is currently locked, no payment is collected,
and no licence key is accepted. The catalogue is informational only.

## Required before selling licences

1. Publish final terms defining supported versions and update coverage.
2. Integrate a payment provider with verified payment webhooks.
3. Build a licence issuer with unique order and licence records.
4. Sign licences with a private key held only by the issuer; verify with a public key.
5. Support activation, deactivation, device transfer, refunds, revocation and offline grace.
6. Enforce hosted-service entitlements server-side. A local check cannot securely protect
   code shipped to a customer.
7. Publish privacy, refund, tax and support terms before checkout.

## Open-source boundary

The repository currently declares MIT. A paid plan must not be represented as revoking
rights already granted by that licence. Premium entitlements should cover separately
identified services, support, hosted capabilities or future separately licensed
components, with legal review.

## One-time licence wording

A one-time licence must specify which major version and updates it covers. Do not
promise lifetime updates unless the business has committed to fund them.
