# Opportunities Worldwide

A static website: everything is in `index.html` (images included). No build step or database.

## Put it on GitHub
1. Create a new repository at github.com.
2. Choose "uploading an existing file", add all the files, and commit.

## Deploy on Hostinger
1. In hPanel, open your website and find Git (under Advanced).
2. Add the repository URL and the branch (`main`).
3. Leave the directory empty to deploy to `public_html`, which must be empty first.
4. Deploy. After later changes, redeploy (or set up auto-deployment).

## Before launch
- Verify every listing against its official page.
- Review the privacy, terms and refund pages.
- For the link preview picture, add `<meta property="og:image" content="https://YOUR-DOMAIN/og-image.jpg">` to `index.html`.
- Forms open the visitor's email app; they do not send by themselves.
- Listings do not update automatically. Edit the `L` list in `index.html`.
- Confirm the licence for each photo.
