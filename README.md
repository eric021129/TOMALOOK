# TOMALOOK

A mobile-first web prototype for discovering celebrity makeup
looks and exploring the products behind them.

TOMALOOK started as a side project with a friend interested
in makeup and cosmetics. We wanted to make it easier to find
makeup products associated with a particular celebrity or event.

**Duration:** October 2026 – Present  
**Project Type:** Team Side Project  
**My Role:** Frontend Developer

## Project Overview

The homepage is designed around two ways of discovering
makeup looks:

- Searching by celebrity, brand, or product name.
- Browsing a visual archive of celebrity makeup looks.

The current implementation focuses on the frontend experience,
including responsive layouts, navigation, and reusable components.

## My Contributions

I was responsible for frontend development, working with a
teammate who handled design and marketing.

- Selected React and Vite for the frontend development environment.
- Translated visual design references into React components.
- Implemented a mobile-first responsive layout.
- Developed expandable navigation menus.
- Built a search interface with a custom background effect.
- Created reusable cards for the makeup look archive.

## Tech Stack

| Category | Technology |
| --- | --- |
| Frontend | React, JavaScript |
| Styling | CSS, CSS Grid, Flexbox |
| Build Tool | Vite |
| Deployment | Netlify |
| Version Control | Git, GitHub |

## Features

### Search Interface

A search input designed for discovering makeup looks by
celebrity, brand, or product name.

The current prototype implements the visual interface.
Search results and backend integration are planned.

### Category Navigation

Expandable navigation menus built with native HTML
`details` and `summary` elements.

### Look Archive

Reusable React components display makeup looks in a
responsive card-based layout with celebrity and event information.

### Responsive Layout

The interface uses CSS Grid and Flexbox to adapt its layout
across different screen sizes.

## Component Structure

```mermaid
flowchart TD
    A[App] --> B[Header]
    A --> C[Main]
    A --> D[Footer]
    B --> E[Wordmark]
    B --> F[Category Navigation]
    C --> G[Searchbox]
    C --> H[Archive]
    H --> I[ArchiveCard]
```

## Technical Challenges

### Preventing Horizontal Scrolling from a Background Effect

**Problem**

The search section required a rainbow background effect
extending beyond the search input.

Scaling the background caused unwanted horizontal scrolling
on the page.

**Solution**

I used a CSS pseudo-element with a radial gradient mask
to create the background effect and applied `overflow-x: clip`
to the main container.

```css
.container {
  display: flex;
  flex-direction: column;
  align-items: center;
  overflow-x: clip;
}
```

**Result**

The background retained its visual effect without introducing
unwanted horizontal scrolling.

[View related commit](https://github.com/eric021129/TOMALOOK/commit/43b2ebf88d824cb91cdf4eeaaa2d529d81fe2fd2)

## Getting Started

### Prerequisites

- Node.js compatible with Vite 8
- npm

### Installation

```bash
git clone https://github.com/eric021129/TOMALOOK.git
cd TOMALOOK/frontend
npm ci
npm run dev
```

Open the local URL printed by Vite in your terminal.

### Production Build

```bash
npm run build
npm run preview
```

## Project Structure

- `frontend/` — React and Vite application
- `frontend/src/header/` — Navigation and wordmark components
- `frontend/src/main/` — Search interface and look archive
- `frontend/src/footer/` — Footer components
- `frontend/src/assets/` — Images and visual assets
- `backend/` — Django project scaffold

## Roadmap

- [x] React and Vite frontend
- [x] Responsive homepage
- [x] Expandable navigation menus
- [x] Search interface
- [x] Reusable archive cards
- [ ] Functional search and filtering
- [ ] Backend API integration
- [ ] Database-driven makeup archive
- [ ] Individual makeup look detail pages
