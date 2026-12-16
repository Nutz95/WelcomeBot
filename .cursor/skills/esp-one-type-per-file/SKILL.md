---
name: esp-one-type-per-file
description: >-
  Force exactly one C++ type (class, struct, enum, enum class) per public
  header on ESP / PlatformIO / Arduino-ESP32 trees. Prefer many small headers
  over hunting a type inside a packed .h. Use when adding or splitting ESP
  firmware headers, DTOs, protocol enums, or board models.
---

# ESP: one type per header

## Why

Finding a type is faster when the file name **is** the type. Packed headers
(`enum` + several `struct`s + helpers for another type) hide ownership and
fight review. Extra small files are cheap; mixed types are not.

Keep this skill **product-agnostic**. Do not name project types, screens, or
repo folders here — use the project's own guardrail roots list for that.

## Hard rules

1. **Exactly one** top-level type per public `.h` / `.hpp`:
   `class` / `struct` / `enum` / `enum class`
2. **No nested classes** — move the inner type to its own header
3. Collaborator / DTO / enum / result object → **each** gets its own file
4. Free functions that serve **that** type may live next to it
5. Do **not** declare helpers for type B on type A’s header

## Wire the guardrail

Projects use `esp_cpp_guardrails` / `scripts/check_guardrails.ps1`:

```powershell
-OneTypePerHeaderRoots @(
  (Join-Path $srcRoot "boards"),
  (Join-Path $srcRoot "your_bridge"),
  (Join-Path $srcRoot "your_hub")   # every tree you own
)
```

The scanner counts column-0 `enum` / `enum class` / `struct` / `class` and
fails when a header defines more than one. Opt every ESP root you care about
into that list — a rule without the root does not enforce itself.

## Split smells

| Smell | Fix |
|-------|-----|
| Link enum + edge struct + flow struct in one `.h` | three headers |
| Aggregate document + many field structs | document header + one file per fields struct |
| Aggregate widgets header declaring factories for another type | struct-only aggregate; factories on the owned type’s header |
| Page enum next to a large view class | enum header alone |

## Allowed

- Constants and tiny inline helpers beside the single type
- Aggregate structs that **embed** other types by include (still one type in the file)
- `.cpp` files that implement several free functions for one owned header

## Checklist

- [ ] New type → new header named after the type
- [ ] Old packed header split before adding fields
- [ ] Target root listed in `-OneTypePerHeaderRoots`
- [ ] Project guardrail script green

See also: `solid-cpp-esp32`, always-on rule `esp-one-type-per-file`.
