# GitHub Actions Firmware Dumper (DumprX)

Automated firmware dump + AOSP/TWRP device tree generator using [DumprX](https://github.com/DumprX/DumprX) on GitHub Actions.

## Features
- Frees ~30+ GB disk space on `ubuntu-latest` before downloading large firmware (HyperOS/MIUI, OneUI, Pixel, etc.)
- Supports direct URLs, `xmfirmwareupdater.com/go/...` links (auto-resolved to direct Xiaomi mirrors), Google Drive, Mega, MediaFire, AndroidFileHost, and OneDrive
- Automatically generates:
  - `aosp-device-tree` (`aospdtgen`)
  - `twrp-device-tree` (`twrpdtgen`)
  - `README.md` & `all_files.txt`
- Uploads generated device trees and metadata as GitHub Actions Artifacts (14 days retention)
- Optionally creates/pushes the full dump repo (`<brand>_<codename>_dump`) to GitHub when `GH_PAT` secret is set
- Automatically deletes temporary token files in an `always()` cleanup step

## Setup

### 1. Create a GitHub Personal Access Token (`GH_PAT`) *(optional if you only want Artifacts)*
1. Go to **GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)**
2. Click **Generate new token (classic)**
3. Enable the `repo` scope (needed so DumprX can create and push to the `<brand>_<codename>_dump` repo)
4. Copy the token

### 2. Add Secret to this Repository
1. Open **Repo → Settings → Secrets and variables → Actions**
2. Click **New repository secret**
3. Name: `GH_PAT`
4. Value: paste your token

### 3. Run the Workflow
1. Open **Actions → Firmware Dump & Device Tree → Run workflow**
2. Enter:
   - **firmware_url**: direct download link to the firmware `.zip` / `.tgz` / `payload.bin` (or supported file hoster)
   - **github_org**: leave empty to push to your personal GitHub account, or set an org name
   - **skip_gms**:
     - `0` *(default)*: keep GMS files and push everything
     - `1`: skip GMS files for non-Google devices (smaller, faster push)
     - `2`: always skip GMS files
   - **push_to_github**: `true` to push full dump to GitHub, `false` to only save device trees as Artifacts
   - **private_dump_repo**: `true` *(default)* to create `<brand>_<codename>_dump` as a private repo (`false` for public)

## Outputs
- **Full dump repo** (when `push_to_github` is `true` and `GH_PAT` is set): `https://github.com/<owner-or-org>/<brand>_<codename>_dump`
- **Artifacts** (always, when available): `aosp-device-tree/`, `twrp-device-tree/`, `README.md`, `all_files.txt`
- **Job Summary**: device properties and build info

## Notes
- Check disk space if a firmware ZIP exceeds ~10–12 GB compressed (GitHub-hosted runners have limited total disk even after cleanup).
- If DumprX detects `all_files.txt` already exists on the target branch, it exits early to avoid duplicate dumps.
