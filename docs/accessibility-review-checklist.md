# CACE accessibility and responsive review

Copyright (c) 2026 Rayyan Anwar.

This is a human verification checklist. Automated CI or source inspection alone does not establish WCAG conformance.

## Keyboard and focus
- [ ] Every interactive control is reachable by keyboard.
- [ ] Tab order follows the visual and semantic reading order.
- [ ] Focus is visible and not hidden behind sticky headers or dialogs.
- [ ] Dialogs manage focus correctly and restore focus to the opener.
- [ ] No keyboard traps; Escape works where expected.
- [ ] Benchmark start, cancel and completion are keyboard operable.

## Screen readers and semantics
- [ ] Headings use a logical hierarchy.
- [ ] Buttons and links have meaningful accessible names.
- [ ] Form fields have programmatic labels and useful error descriptions.
- [ ] Dynamic benchmark progress and completion states are announced appropriately.
- [ ] Status is not communicated by color alone.
- [ ] Tables, charts and hardware summaries have text alternatives.
- [ ] Decorative graphics are hidden from assistive technology.

## Visual accessibility
- [ ] Text and controls meet WCAG 2.2 AA contrast targets.
- [ ] UI remains usable at 200% zoom and 320 CSS-pixel viewport width.
- [ ] Text spacing overrides do not clip or overlap content.
- [ ] Reduced-motion preference is respected.
- [ ] Focus indicators and touch targets are clearly visible.

## Responsive and platform checks
- [ ] Desktop: Windows 11, macOS and Linux at common laptop/desktop sizes.
- [ ] Tablet: portrait and landscape layouts, including iPad.
- [ ] Mobile: narrow Android and iPhone viewports; no horizontal overflow.
- [ ] PWA install prompt, offline state and navigation are understandable.
- [ ] Long hardware names, unknown values and errors wrap without hiding controls.

## Assistive technology matrix
Record exact versions and outcomes in the device validation template.
- [ ] Windows: Narrator and/or NVDA with keyboard-only operation.
- [ ] macOS/iOS: VoiceOver.
- [ ] Android: TalkBack.
- [ ] Browser/PWA: Chromium-based browser and Safari where supported.

## Sign-off
- Reviewer:
- Date:
- Commit:
- Platforms tested:
- Open issues:
- Result: not reviewed / issues found / passed.

Do not claim WCAG conformance until completed by a competent reviewer on the exact release candidate.