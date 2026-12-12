# CACE Plans & Licensing — DESIGN.md

Copyright (c) 2026 Rayyan Anwar.

## Product and UX intent

- **Product:** CACE compute analysis and evaluation platform.
- **Audience:** everyday PC users, students, developers, technicians, colleges and IT teams.
- **Primary job:** understand the free offering, compare optional licences, and download the current beta without confusion.
- **Current stage:** beta pricing preview only. Prices are proposals; checkout and paid activation are intentionally unavailable.
- **Design direction:** precise technical confidence with approachable editorial clarity. Inspired by the Stripe reference study's indigo action hierarchy, restrained gradient atmosphere, tabular pricing numerals and dark featured tier. This is an original CACE implementation, not a copy of Stripe branding.

## Visual tokens

| Token | Value | Use |
|---|---|---|
| `--p-ink` | `#0d253d` | Main text |
| `--p-muted` | `#5d6d82` | Secondary text |
| `--p-canvas` | `#ffffff` | Main surface |
| `--p-soft` | `#f5f8fc` | Quiet surface |
| `--p-indigo` | `#4f46e5` | Primary action and focus |
| `--p-navy` | `#17234b` | Featured plan |
| `--p-line` | `#e2e8f0` | Dividers and card borders |
| Radius | 12–18px | Cards and content panels |
| Pill radius | 999px | Primary actions and status chips |
| Spacing | 4 / 8 / 12 / 16 / 24 / 32 / 48 / 64px | 8-point layout rhythm |

## Typography

- Display and headings: Space Grotesk, fallback DM Sans/system sans.
- Body and controls: DM Sans, fallback system sans.
- Pricing figures: tabular numerals, tight tracking.
- Hero: responsive 42–80px, 600 weight, compact line height.
- Body: 14–17px, line height 1.5–1.7.
- Labels: 10–12px uppercase with letter spacing.

## Information architecture

1. Global navigation: CACE home, source code, download.
2. Hero: value proposition and core promises.
3. Four plans: Community, Personal, Professional, Business/Education.
4. Feature comparison table.
5. Licensing principles.
6. FAQ.
7. Free beta download CTA.
8. Footer and source attribution.

## Component behaviour

- **Plan card:** name, audience, price, billing scope, CTA state, included feature list.
- **Featured card:** Personal is visually emphasized; no misleading “most popular” label.
- **Unavailable paid CTA:** disabled presentation with explicit reason; never looks purchasable.
- **Comparison table:** semantic table, horizontal scroll on narrow screens, keyboard focus on scroll container.
- **FAQ:** native details/summary disclosure, keyboard operable without JavaScript.
- **Status chip:** always says beta and all current features remain free.

## Responsive rules

- Desktop: four plan cards in one row.
- Tablet: two columns.
- Mobile: one column; plan information remains in reading order.
- Comparison table: preserve readable column widths and allow horizontal scrolling.
- Navigation: hide nonessential links on narrow widths while retaining the download path.

## Accessibility and performance

- Semantic landmarks and heading order.
- Visible skip link and keyboard focus.
- Text contrast targeted at WCAG AA; never rely on color alone.
- Touch targets at least 44px for primary actions.
- Reduced-motion preference disables card lift transitions.
- No JavaScript framework, no animation library, no third-party widget, no new runtime dependency.
- Use native HTML details/summary and CSS-only decoration.

## Commercial truth and trust

- Proposed amounts are not active offers.
- No checkout, licence key entry or activation until payment webhooks and signed licence verification exist.
- One-time terms must specify supported major version and update coverage.
- Current repository MIT rights must be respected. Premium services or separately licensed components require clear scope and legal review.
- No existing beta capability is locked.
