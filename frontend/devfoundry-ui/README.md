# DevFoundry UI

This is the frontend web interface for DevFoundry, built with Vue 3, TypeScript, and Vite.

## Tech Stack

- **Vue 3** - Progressive JavaScript framework
- **TypeScript** - Type-safe JavaScript
- **Vite** - Fast build tool and dev server
- **Pinia** - State management
- **Vue Router** - Client-side routing
- **TailwindCSS** - Utility-first CSS framework
- **Axios** - HTTP client

## Project Structure

```
src/
  api/          - HTTP client and API services
  assets/       - CSS and static assets
  components/   - Vue components
    layout/     - Layout components (AppShell, ToolSidebar)
    tools/      - Tool panels
  router/       - Vue Router configuration
  stores/       - Pinia stores
  types/        - TypeScript type definitions
  views/        - View components
```

## Development

### Install Dependencies

```bash
npm install
```

### Run Dev Server

```bash
npm run dev
```

The UI will be available at `http://localhost:5173`.

### Build for Production

```bash
npm run build
```

### Type Check

```bash
npm run type-check
```

## Environment Variables

Create a `.env` file:

```
VITE_API_BASE_URL=http://localhost:5000
```

## Adding a New Tool Panel

1. Create a new component in `src/components/tools/`
2. Add it to the `toolComponents` mapping in `ToolPanelContainer.vue`
3. Use the shared styles from `tool-panel-styles.css`

## Browser regression checks

These optional tests load the production bundle in Chromium against a loopback server
and a synthetic API catalog. No running .NET API or account is required.
With Python and the Playwright Python package installed, run from this directory:

```bash
python -m playwright install chromium
npm run build
python -m unittest discover -s tests -v
```

Set `PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH` to use an installed Chromium executable instead.

## Local recent activity

The sidebar keeps at most 50 successful runs in this browser profile. History
contains only tool IDs and timestamps. No tool input, secondary input, result
or parameter values are saved as history. Older history records are migrated
on startup, retaining only valid metadata; malformed entries are discarded.
Use **Clear history** to remove recent activity. If the browser prevents saving or clearing activity, the UI reports that limitation; clear the site's data in
the browser to remove old records when the app cannot. Favorite selections
and theme preferences remain separate from tool history.
