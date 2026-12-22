# sinoev-china-vin (TypeScript / JavaScript)

Zero-dependency offline decoder and validator for China-built electric vehicles and NEVs.

Maintained by [SinoEV VIN](https://www.sinoev.net/vin?utm_source=npm_readme&utm_campaign=sinoev_china_vin) (`SHINENUX HONGKONG COMPANY LIMITED`).

## What it does offline

- Decodes **46 official China WMI codes**, covering 43 `L`-prefix manufacturers (BYD, Geely, Zeekr, Li Auto, XPeng, Chery, Leapmotor, AITO, SAIC MG, FAW/SAIC VW, Tesla China, GAC Aion, Great Wall, Voyah, BMW Brilliance, Beijing Benz) and 3 independent MIIT `H`-prefix EV WMIs (`HLX` Li Auto, `HXM` Xiaomi, `HJN` NIO).
- Validates ISO 3779 check digits (position 9) and decodes model year codes (position 10).
- Normalizes Cyrillic lookalike letters (`А В С Е Н К М О Р Т Х`) pasted from Russian or Ukrainian listings and strips whitespace or separators.
- Repairs common 1-character typos (for example `O` vs `0`, `I` vs `1`, adjacent character swaps) against ISO 3779 checksums.
- Rejects placeholder or sample VIN patterns (`LTEST...`, `LSAMPLE08...`, `MOCK:...`).
- Extracts China VIN candidates from raw listing or auction text (`extractChinaVinsFromText`).
- Builds canonical [SinoEV VIN lookup URLs](https://www.sinoev.net/vin?utm_source=npm_readme&utm_campaign=sinoev_china_vin) for online China domestic insurance, maintenance, and pre-export history verification.

## Install

```bash
npm install sinoev-china-vin
```

## Library usage

```ts
import {
  analyzeChinaVin,
  extractChinaVinsFromText,
  buildSinoevVinUrl,
} from 'sinoev-china-vin';

const result = analyzeChinaVin('LGXCE6CB0R0123456');
console.log(result.status);         // 'valid_l'
console.log(result.wmiEntry?.brand); // 'BYD'
console.log(result.modelYear);      // 2024
console.log(result.canRunLiveCheck); // true

// Build canonical link for full domestic history check
const lookupUrl = buildSinoevVinUrl({ vin: result.normalized });
```

### Independent H-prefix EVs (`HXM`, `HLX`, `HJN`)

Xiaomi (`HXM`), Li Auto (`HLX`), and NIO (`HJN`) also hold independent MIIT `H`-prefix WMIs in addition to legacy `L`-prefix codes:

```ts
const xiaomi = analyzeChinaVin('HXM...');
// xiaomi.status === 'h_prefix'
// xiaomi.wmiEntry?.onlineSelfServe === false
```

## CLI usage

```bash
npx sinoev-china-vin LGXCE6CB0R0123456
```

## Related channels & datasets

- Web Decoder & Pre-Export History Check: [https://www.sinoev.net/vin](https://www.sinoev.net/vin?utm_source=npm_readme&utm_campaign=sinoev_china_vin)
- Help & Decoder FAQ: [https://www.sinoev.net/vin/help](https://www.sinoev.net/vin/help?utm_source=npm_readme&utm_campaign=sinoev_china_vin)
- Chrome Extension: [Chrome Web Store](https://chromewebstore.google.com/detail/sinoev-vin-china-ev-decod/mfhjlkpccolkfbcjihhidfmmjannngkj)
- Microsoft Edge Extension: [Edge Add-ons](https://microsoftedge.microsoft.com/addons/detail/dfdafopmdgddcobonjhflckkpdnaggkk)
- Zenodo Dataset (DOI Record 25509384): [Zenodo](https://zenodo.org/records/25509384)
- Hugging Face Dataset: [SinoEV/china-ev-vin-wmi-reference](https://huggingface.co/datasets/SinoEV/china-ev-vin-wmi-reference)
