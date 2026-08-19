# Tanuja Patil — Portfolio

A personal **AI, data and product-thinking portfolio** designed as a creative working notebook rather than a conventional corporate site. The visual direction uses warm paper, ruled lines, editorial cards, handwritten annotations and restrained sticky-note colour.

## Tech stack

- Next.js 15 + React 19 + TypeScript
- CSS (responsive, no animation-library dependency)
- GitHub public REST API for repository cards

## Run locally

```bash
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000). For a production check, run `npm run build` then `npm start`.

## Content and structure

- `app/portfolio-data.ts` holds profile links, case-study content, skills, virtual experiences and certifications.
- `app/page.tsx` contains reusable, data-driven page sections and the case-study panel.
- `app/globals.css` contains the responsive notebook visual system.
- `public/assets/resume/Tanuja-Patil-Resume.pdf` is linked only through the **Download Resume** control. The site UI does not display a telephone number.

To update the portfolio, edit `app/portfolio-data.ts`. Add project screenshots to `public/assets/projects/` (create it if needed), then replace the CSS-built project visual with an optimized Next `Image` component and descriptive alt text. A professional photo can similarly replace the clearly labelled placeholder in the About section.

## GitHub integration

On load, the website requests Tanuja's public repository list from GitHub and filters non-fork repositories relevant to AI, data and analytics. If GitHub is unavailable or the request is rate-limited, it shows a graceful profile-link fallback instead.

## Deploy

### Vercel

Push the repository to GitHub, import it at [vercel.com/new](https://vercel.com/new), and use the default Next.js build settings.

### GitHub Pages

For a static Pages deployment, configure a static export in `next.config.ts`, set the repository base path where applicable, build the app, and publish the generated `out/` directory with GitHub Actions. Vercel is the simpler deployment target for this Next.js app because it supports the existing configuration without extra export changes.

## Push to GitHub

```bash
git status
git add app README.md public/resume.pdf
git commit -m "Build Tanuja portfolio"
git branch -M main
git remote add origin https://github.com/Tanuja-Patil4/<repository>.git
git push -u origin main
```
