# How to Deploy the BPCL Belgaum Dealer App to GitHub Pages (PWA)

This guide shows how to upload and host the BPCL Belgaum Dealer Directory on **GitHub Pages**. Once deployed over HTTPS, any mobile user opening your GitHub link will see the **official BPCL App installation popup** and can install the app directly to their home screen with 100% offline access.

---

## Step 1: Initialize Git and Create a GitHub Repository

1. Open PowerShell or Command Prompt in this folder:
   ```powershell
   cd "e:\BPCL office\Dealer contact"
   ```

2. If not already a git repository, initialize it:
   ```powershell
   git init
   git add index.html manifest.json sw.js bpcl_logo.svg icon-192.png icon-512.png apple-touch-icon.png favicon.png
   git commit -m "Initial commit: BPCL Belgaum Dealer App PWA with Site Management & BPCL Logo"
   ```

3. Create a new repository on [GitHub](https://github.com/new):
   - **Repository Name**: e.g., `bpcl-belgaum-dealers` (or any name you prefer)
   - **Visibility**: Public (required for free GitHub Pages) or Private (with GitHub Pro)
   - Do **NOT** initialize with README or license.

4. Link and push your code:
   ```powershell
   git branch -M main
   git remote add origin https://github.com/<YOUR_GITHUB_USERNAME>/bpcl-belgaum-dealers.git
   git push -u origin main
   ```

---

## Step 2: Enable GitHub Pages

1. In your GitHub repository, click on the **Settings** tab.
2. In the left sidebar, click on **Pages** (under "Code and automation").
3. Under **Build and deployment**:
   - **Source**: Select `Deploy from a branch`
   - **Branch**: Select `main` and folder `/ (root)`
   - Click **Save**.
4. GitHub will build and publish your site within 1–2 minutes.
5. Your live link will be:
   ```
   https://<YOUR_GITHUB_USERNAME>.github.io/bpcl-belgaum-dealers/
   ```

---

## Step 3: Open on Mobile Phone & Install

1. **On Android (Google Chrome / Samsung Internet / Edge)**:
   - Open your GitHub Pages link.
   - The app will automatically display the **"Install BPCL App"** popup with the official BPCL logo!
   - Tap **"Install App on Device"** to add it to your home screen.
   - Alternatively, tap the **"Install"** button in the top header at any time.

2. **On iPhone / iPad (Safari)**:
   - Open your GitHub Pages link in Safari.
   - The app will display guided steps:
     1. Tap the **Share** button ⎋ at the bottom.
     2. Scroll down and tap **"Add to Home Screen"** ⊕.
   - Tap **Add**. The BPCL logo icon will appear on your iOS home screen!

---

## What Happens After Installation?

- **Native App Feel**: The app opens full-screen without browser address bars or navigation controls.
- **100% Offline**: Thanks to `sw.js`, all 410+ outlets, contact numbers, and maps load even in rural areas without internet.
- **Persistent Site Management**: Any sites you add or edit are stored directly on the phone's browser cache, remaining intact across device reboots and app launches.
- **Backup & Export**: You can export the updated database as CSV or JSON anytime from the "Sites" menu!
