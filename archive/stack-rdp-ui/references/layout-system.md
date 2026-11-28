# RDP-UI Design System: Layout System

## 5. Layout System

### Container

```html
<div class="rdp-container">...</div>          <!-- max 1440px -->
<div class="rdp-container-sm">...</div>       <!-- max 640px -->
<div class="rdp-container-md">...</div>       <!-- max 768px -->
<div class="rdp-container-lg">...</div>       <!-- max 1024px -->
<div class="rdp-container-xl">...</div>       <!-- max 1280px -->
```

### Grid

```html
<!-- Grid responsif otomatis (1 col → 2 col → 3 col) -->
<div class="rdp-grid rdp-grid-responsive">
  <div>Item 1</div>
  <div>Item 2</div>
  <div>Item 3</div>
</div>

<!-- Grid fixed -->
<div class="rdp-grid rdp-grid-2">...</div>
<div class="rdp-grid rdp-grid-3">...</div>
<div class="rdp-grid rdp-grid-4">...</div>

<!-- Grid dengan breakpoint -->
<div class="rdp-grid rdp-grid-1 rdp-md:grid-2 rdp-lg:grid-4">...</div>
```

### Flex Utilities

```html
<div class="rdp-flex rdp-items-center rdp-justify-between">
  <span>Kiri</span>
  <span>Kanan</span>
</div>

<div class="rdp-cluster">              <!-- flex wrap + gap-sm, untuk tag/badge -->
  <span class="rdp-badge">Tag 1</span>
  <span class="rdp-badge">Tag 2</span>
</div>

<div class="rdp-stack">               <!-- flex col dengan margin otomatis -->
  <p>Item 1</p>
  <p>Item 2</p>
</div>
<div class="rdp-stack-sm">...</div>   <!-- gap lebih kecil -->
<div class="rdp-stack-lg">...</div>   <!-- gap lebih besar -->
```

### Spacing Utilities

```html
<div class="rdp-mt-md">margin-top: 1rem</div>
<div class="rdp-mb-lg">margin-bottom: 1.5rem</div>
<div class="rdp-p-md">padding: 1rem</div>
<div class="rdp-gap-sm">gap: .5rem</div>
<!-- Pattern: rdp-{m/p/mt/mb/ml/mr/pt/pb/pl/pr/gap}-{xs/sm/md/lg/xl/2xl} -->
```

---

