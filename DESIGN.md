---
name: SFXFlow Visual Identity
colors:
  surface: '#121414'
  surface-dim: '#121414'
  surface-bright: '#383939'
  surface-container-lowest: '#0d0e0f'
  surface-container-low: '#1b1c1c'
  surface-container: '#1f2020'
  surface-container-high: '#292a2a'
  surface-container-highest: '#343535'
  on-surface: '#e3e2e2'
  on-surface-variant: '#d0c5af'
  inverse-surface: '#e3e2e2'
  inverse-on-surface: '#2f3031'
  outline: '#99907c'
  outline-variant: '#4d4635'
  surface-tint: '#e9c349'
  primary: '#f2ca50'
  on-primary: '#3c2f00'
  primary-container: '#d4af37'
  on-primary-container: '#554300'
  inverse-primary: '#735c00'
  secondary: '#c8c6c5'
  on-secondary: '#313030'
  secondary-container: '#474746'
  on-secondary-container: '#b7b5b4'
  tertiary: '#bfcdff'
  on-tertiary: '#082b72'
  tertiary-container: '#97b0ff'
  on-tertiary-container: '#254188'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#ffe088'
  primary-fixed-dim: '#e9c349'
  on-primary-fixed: '#241a00'
  on-primary-fixed-variant: '#574500'
  secondary-fixed: '#e5e2e1'
  secondary-fixed-dim: '#c8c6c5'
  on-secondary-fixed: '#1c1b1b'
  on-secondary-fixed-variant: '#474746'
  tertiary-fixed: '#dbe1ff'
  tertiary-fixed-dim: '#b4c5ff'
  on-tertiary-fixed: '#00174b'
  on-tertiary-fixed-variant: '#27438a'
  background: '#121414'
  on-background: '#e3e2e2'
  surface-variant: '#343535'
typography:
  display-lg:
    fontFamily: spaceGrotesk
    fontSize: 48px
    fontWeight: '700'
    lineHeight: '1.1'
    letterSpacing: -0.02em
  headline-lg:
    fontFamily: spaceGrotesk
    fontSize: 32px
    fontWeight: '600'
    lineHeight: '1.2'
  headline-sm:
    fontFamily: spaceGrotesk
    fontSize: 24px
    fontWeight: '600'
    lineHeight: '1.3'
  body-lg:
    fontFamily: geist
    fontSize: 18px
    fontWeight: '400'
    lineHeight: '1.6'
  body-md:
    fontFamily: geist
    fontSize: 16px
    fontWeight: '400'
    lineHeight: '1.5'
  label-md:
    fontFamily: jetbrainsMono
    fontSize: 14px
    fontWeight: '500'
    lineHeight: '1.2'
    letterSpacing: 0.05em
  label-sm:
    fontFamily: jetbrainsMono
    fontSize: 12px
    fontWeight: '500'
    lineHeight: '1.2'
  headline-lg-mobile:
    fontFamily: spaceGrotesk
    fontSize: 28px
    fontWeight: '600'
    lineHeight: '1.2'
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  unit: 4px
  xs: 4px
  sm: 8px
  md: 16px
  lg: 24px
  xl: 40px
  gutter: 20px
  margin-mobile: 16px
  margin-desktop: 32px
---

## Brand & Style

The design system is engineered to evoke the atmosphere of a high-end digital audio workstation (DAW). It prioritizes focus and visual clarity by utilizing a deep, matte aesthetic that reduces eye strain during long editing sessions. The brand personality is authoritative yet unobtrusive, acting as a sophisticated canvas for complex waveform data and collaborative feedback.

The style is a blend of **Modern Corporate** and **Minimalism**. It leverages high-contrast accents against a monochromatic foundation to guide the user’s eye toward critical actions and timeline markers. By avoiding unnecessary decoration, the design system ensures that the audio content remains the primary focus of the interface.

## Colors

The color palette is anchored by a deep matte black (#111111), providing a stable, low-light environment essential for professional creative tools. The primary accent, a refined Gold/Mustard (#D4AF37), is reserved strictly for high-priority interactive elements, active states, and primary brand markers.

Secondary surfaces use a slightly lifted gray (#1A1A1A) to create structural separation without breaking the dark-mode immersion. Borders and dividers utilize a subtle neutral gray (#2D2D2D) to maintain a sleek, technical appearance while ensuring accessibility through high-contrast text ratios for all functional labels.

## Typography

This design system utilizes a technical, multi-font strategy to balance character with utility. **Space Grotesk** is used for headlines, providing a geometric, futuristic feel that aligns with the "Flow" narrative. **Geist** serves as the primary body face, chosen for its exceptional legibility and developer-centric precision. 

For metadata, timestamps, and technical audio parameters, **JetBrains Mono** is employed. The monospaced nature of this font ensures that numerical data (such as timecodes) remains stable and easy to scan during playback. All typography is optimized for high contrast against the dark background, with a preference for slightly increased line heights to improve readability during rapid skimming.

## Layout & Spacing

The layout philosophy is based on a rigid 4px baseline grid to ensure mathematical precision in element alignment. The design system utilizes a 12-column fluid grid for the primary workspace, allowing the audio timeline and revision panels to expand and contract based on screen real estate.

On desktop, the layout prioritizes a "Master-Detail" view, where the waveform occupies the central horizontal axis. For mobile and tablet, the layout reflows into a single column, stacking collaboration threads beneath the audio player. Padding is generous within interactive modules to prevent accidental clicks, while tighter spacing is used within data-heavy sidebars to maximize information density.

## Elevation & Depth

Visual hierarchy is established through **Tonal Layers** rather than aggressive shadows. Surfaces that are conceptually "closer" to the user are rendered in lighter shades of gray. 

1.  **Level 0 (Background):** Deep matte (#111111).
2.  **Level 1 (Cards/Panels):** Slightly lifted (#1A1A1A) with a thin 1px border (#2D2D2D).
3.  **Level 2 (Modals/Popovers):** Elevated (#242424) with a subtle, extra-diffused ambient shadow (0px 8px 24px rgba(0,0,0,0.5)).

This stacking approach mimics the physical layers of studio equipment. High-contrast outlines are used for focus states, where a 1px Gold border is applied to indicate active selection.

## Shapes

The design system adopts a **Rounded** shape language to soften the industrial nature of the dark aesthetic. Standard UI elements like buttons and input fields utilize a 0.5rem (8px) radius. Larger containers, such as audio player cards and feedback panels, use the `rounded-lg` setting (1rem/16px) to create a clear structural distinction and a modern, "app-like" feel.

This consistent use of rounded corners provides a professional, polished finish that feels intentional and premium, contrasting with the sharp, technical data visualization of the waveforms.

## Components

### Buttons
Primary buttons are solid Gold (#D4AF37) with black text for maximum contrast. Secondary buttons are outlined with Gold or Neutral Gray, utilizing a subtle hover state that lifts the background brightness.

### Input Fields
Inputs are dark-themed with a subtle 1px border (#2D2D2D). Upon focus, the border transitions to Gold, and a subtle outer glow is applied to signify activity. Labels always use the Monospaced font for a technical look.

### Audio Waveform Player
The core component of this design system. The waveform container is a Level 1 surface. The background waveform is rendered in a muted gray, while the "played" portion and the playhead are highlighted in Gold.

### Revision Chips
Feedback markers (chips) are used to tag specific timecodes. These are pill-shaped and use high-contrast text. Status-based chips (e.g., "Resolved," "Pending") use muted semantic colors (Green/Amber) but maintain the dark-mode aesthetic by keeping saturation low.

### Feedback Cards
Comment threads are housed in cards with `rounded-lg` corners. Nested replies are slightly indented and separated by vertical 1px lines to maintain a clear conversation hierarchy.