# AI Meeting Intelligence Platform

# Design Document

> Status: Draft skeleton created in Phase 0. To be finalized in Phase 1 (Product & Design)
> alongside wireframes and a Figma file, per `Phases.md`.

---

## 1. Purpose

This document will define the visual and UX language of the product so that frontend
work in Phase 10+ has a single source of truth, instead of ad-hoc styling decisions.

---

## 2. To Be Defined in Phase 1

* Color palette (light mode + dark mode)
* Typography scale (font family, sizes, weights)
* Spacing / sizing scale
* Core UI components (buttons, inputs, cards, modals, tables, toasts)
* Iconography
* Responsive breakpoints
* Empty / loading / error states
* Key screen wireframes:
  * Login / Register
  * Dashboard
  * Meeting Upload
  * Meeting History
  * Meeting Details (Transcript / Summary / Action Items / Decisions)
  * Semantic Search
  * Analytics

---

## 3. Known Constraints (from Rules.md / Architecture.md)

* Frontend stack is fixed: Next.js + React + TypeScript + Tailwind CSS.
* Must support Light Mode and Dark Mode with a visible theme toggle.
* Theme logic must be centralized and reusable (`ThemeContext`).
* Every async operation needs a loading state and toast feedback (success/error/warning).
* Components should be small and single-purpose (see `Rules.md` → Component Rules).

---

## 4. Placeholder Design Tokens

These are placeholder values so Phase 10 (Frontend Foundation) has something to start
from. They should be replaced once Phase 1 design work is finalized.

```text
Primary:      #4F46E5   (indigo-600)
Primary Dark: #6366F1   (indigo-500, dark mode)
Background:   #FFFFFF / #0F172A (light / dark)
Surface:      #F8FAFC / #1E293B
Text:         #0F172A / #F1F5F9
Muted Text:   #64748B / #94A3B8
Success:      #16A34A
Warning:      #D97706
Error:         #DC2626

Font:         Inter, system-ui, sans-serif
Radius:       8px (default), 12px (cards)
```

---

## 5. Next Steps

Phase 1 should replace this file with:

1. Finalized PRD sign-off notes
2. Linked Figma file
3. Full component inventory
4. Final design tokens (colors, type, spacing) reflected in `tailwind.config`
