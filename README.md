# SinoEV China VIN SDKs & Open Datasets (v1.0 / Dataset v1.4)

Open-source TypeScript/JavaScript (`npm`) and Python (`PyPI`) libraries plus the **v1.4 46-WMI China EV Reference Dataset**, built directly from `extensions/sinoev-vin/src/wmi-data.ts`.

- **Canonical Product URL**: [https://www.sinoev.net/vin](https://www.sinoev.net/vin?utm_source=github&utm_campaign=sinoev_china_vin)
- **Maintainer**: `SHINENUX HONGKONG COMPANY LIMITED` (`SinoEV`)

## Local Build & Artifacts

```bash
npm run ext:sdk:build
```

Outputs in gitignored `extensions/sinoev-vin-sdk/releases/`:
- `sinoev-china-vin-1.0.0.tgz` (`npm/`)
- `sinoev_china_vin-1.0.0-py3-none-any.whl` (`pypi/`)
- `sinoev_china_vin-1.0.0.tar.gz` (`pypi/`)

Dataset files in `extensions/sinoev-vin-sdk/dataset/`:
- `china-ev-wmi-46-codes-2026.csv` (46 WMIs)
- `china-ev-wmi-46-codes-2026.json` (46 WMIs)
- `README-DATASET.md`

## Distribution Tracker

| Channel | Identifier / Target | Status |
| :--- | :--- | :--- |
| npm | `sinoev-china-vin` | Local package built; awaiting registry login/publish |
| PyPI | `sinoev-china-vin` | Local wheel/sdist built; awaiting registry login/publish |
| GitHub SDK Repo | `sinoev-net/sinoev-china-vin` | Pending setup |
| GitHub WMI Repo | `sinoev-net/china-ev-vin-wmi-reference` | Existing v1.3 -> v1.4 upgrade pending |
| Zenodo | Record `25509384` | Existing v1.3 -> v1.4 upgrade pending |
| Hugging Face | `SinoEV/china-ev-vin-wmi-reference` | Existing dataset -> v1.4 upgrade pending |
| Kaggle | Dataset `14402145` | Existing dataset -> v1.4 upgrade pending |
| AlternativeTo | `SinoEV VIN` (`ev-sino`) | Pending free review queue verification |
| SaaSHub | `saashub.com/services/submit` | Pending submission |
| SourceForge / Slashdot | `sourceforge.net/software/vendors/new/` | Pending submission |
| Product Hunt | `producthunt.com/posts/new` | Pending submission |
| G2 | `g2.com/products/new` | Pending submission |
