# CACE free and open-source policy

Copyright (c) 2026 Rayyan Anwar.

CACE is free to use and open source under the repository's MIT License.

## No payment or paid tiers

CACE does not offer paid plans, subscriptions, one-time purchases, paid activations,
checkout, payment processing or licence keys. The website and local dashboard must
not display pricing, purchase prompts or paid-tier comparisons.

All currently shipped CACE features are available without payment. Do not add a
payment provider, billing workflow, licence issuer or entitlement gate unless the
project owner explicitly changes this policy in a future decision.

## Open-source boundary

The MIT License governs use, copying, modification, distribution and sublicensing
of this repository. Preserve the copyright and licence notices as required by the
MIT License. Do not imply that users must pay to access functionality already
distributed under the MIT License.

## Support and contributions

Users may inspect the source, report issues and contribute improvements through
the public GitHub repository. No paid support or service-level agreement is offered
by this project at this time.


## Third-party dependencies

The MIT License applies to CACE's own repository code. Python packages, AndroidX/Jetpack Compose, Kotlin tooling, test libraries, build tools and platform SDKs retain their own licences and notices.

The dependency-audit workflow generates CycloneDX inventories for the CPU and optional AI Python dependency sets. These inventories are useful for release review but are not, by themselves, a complete legal review of every native/transitive dependency. Before a stable release, verify the exact dependency graph and required notices for the shipped artifacts, including optional DirectML and Android dependencies. Do not infer a dependency's licence from its name or from CACE's MIT licence.
