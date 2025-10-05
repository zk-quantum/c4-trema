# C^4-TReMA Visualization Dashboard - Vercel Deployment Guide

## Quick Deploy to Vercel

### Prerequisites
- Vercel CLI installed ✅ (already installed)
- Vercel account (free tier available at https://vercel.com)

### Deployment Steps

1. **Login to Vercel** (one-time setup):
   ```bash
   vercel login
   ```
   This will open your browser to authenticate with Vercel.

2. **Deploy to Production**:
   ```bash
   cd C:/Users/cryst/c4-trema
   vercel --prod --yes
   ```

3. **Your site will be live at**: `https://c4-trema-visualizations.vercel.app` (or similar)

### Alternative: Deploy via Vercel Dashboard

1. Visit https://vercel.com/new
2. Connect your GitHub account
3. Import the `c4-trema` repository
4. Vercel will auto-detect the configuration from `vercel.json`
5. Click "Deploy"

### Project Configuration

All configuration is already set up:
- ✅ `vercel.json` - Vercel deployment settings
- ✅ `package.json` - Project metadata
- ✅ `.gitignore` - Exclude unnecessary files
- ✅ `demo_output/` - Static site directory with 10 visualizations

### What Gets Deployed

```
demo_output/
├── index.html                          # Main dashboard
├── small_example/
│   ├── semantic/                       # 4 C^4 visualizations
│   └── topology/                       # 1 TReMA visualization
└── large_example/
    ├── semantic/                       # 4 C^4 visualizations
    └── topology/                       # 1 TReMA visualization
```

### Features

- **Static Site**: No server needed, instant loading
- **Responsive Design**: Works on all devices
- **Professional Layout**: Color-coded analysis sections
- **Interactive Report**: Complete with performance metrics
- **10 High-Quality Visualizations**: PNG plots at publication quality

### Deployment Time

- Initial setup: ~30 seconds
- Build time: <1 second (static files only)
- Total time to live: ~1 minute

### Free Tier Limits

Vercel free tier includes:
- ✅ Unlimited deployments
- ✅ 100GB bandwidth/month (plenty for this visualization site)
- ✅ Automatic HTTPS
- ✅ Global CDN
- ✅ Custom domain support

### Troubleshooting

**If deployment fails:**
1. Check you're logged in: `vercel whoami`
2. Check project directory: `cd C:/Users/cryst/c4-trema`
3. Verify files exist: `ls demo_output/`

**If visualizations don't load:**
- Check browser console for 404 errors
- Verify PNG files are in correct directories
- Check vercel.json `outputDirectory` setting

### Next Steps After Deployment

1. Get your deployment URL from terminal output
2. Share the URL to showcase C^4-TReMA analysis
3. Set up custom domain (optional)
4. Enable Vercel Analytics (optional)

### Continuous Deployment

Once connected to GitHub:
- Every push to `master` branch auto-deploys
- Preview deployments for pull requests
- Rollback capability to previous versions

---

**Ready to deploy?** Run `vercel login` then `vercel --prod --yes` from the project directory!
