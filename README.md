# Reliable Source Plumbing & Drains — website

Website, admin panel and customer accounts for Reliable Source Plumbing & Drains Ltd., built by Satin Graphic INC.

Staging address: https://reliable.satingraphic.ca

## What is here

| Folder | Contents |
|---|---|
| `src/site.py` | Static site generator. Builds every page, the sitemap, robots.txt and `.htaccess`. |
| `src/content.py` | All page text: services, offices, service-area pages, blog articles. |
| `src/home_main.html` | Body of the home page. |
| `src/assets/` | Site CSS and JavaScript (hero animation, estimator, blog, customer account). |
| `src/api/` | PHP endpoints: contact forms, comments, admin API, website editor, quotes and invoices, customer accounts, SEO report. |
| `src/admin/` | Admin panel (single-page app). |
| `src/test.py`, `src/test_admin.py` | Browser tests (Playwright) for the public site and the admin panel. |
| `dist/` | Last built copy of the site, without photos, hero video frames or data. |
| `media/hero/`, `media/hero-hd/` | The 81 frames of the wolf hero animation, in standard and high resolution. On the host they sit in `/hero` and `/hero-hd`. |
| `media/video/wolf2.mp4` | The original hero video the frames were cut from. |

## Not in this repository

- Photos (`/img`) — they live on the host only for now.
- Everything under `/data`: admin accounts, customer accounts, requests, quotes, invoices, reports, website-editor changes.
- One-time admin setup links.

## Build

```
python3 -I src/site.py --live --domain=https://reliable.satingraphic.ca
```

Add `--admin-setup` only for a brand-new install: it creates a one-time link for the first owner account.
For the real domain, build with `--domain=https://reliablesourceplumbing.ca`.

Paths at the top of `site.py` (`OUT`, the logo and the frame folders) point at the build machine and need adjusting elsewhere.

## Deploy

Upload the build output to the site folder on the host, leaving `/data`, `/img`, `/hero` and `/hero-hd` in place.
Changes made in the admin panel's website editor are stored in `/data` and are put back automatically after an update.
