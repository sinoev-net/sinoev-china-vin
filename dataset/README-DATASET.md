# China EV & NEV 46-Code WMI Reference Dataset (v1.4, 2026)

Open technical dataset of **46 World Manufacturer Identifier (WMI)** prefixes used by China-built passenger EV, PHEV, and EREV manufacturers for pre-export buyer verification, ISO 3779 check-digit validation, and import customs screening.

Maintained by [SinoEV VIN](https://www.sinoev.net/vin?utm_source=open_dataset&utm_campaign=wmi_v14) (`SHINENUX HONGKONG COMPANY LIMITED`).

## What changed in v1.4

- Expanded coverage from 20 to **46 verified China passenger EV/NEV WMI codes**, adding domestic, joint-venture, and export factories across BYD, Geely, Zeekr, Li Auto, XPeng, Xiaomi, NIO, Chery, Leapmotor, AITO, Changan, GAC Aion, GWM, Voyah, BMW Brilliance, Beijing Benz, Tesla Shanghai, and FAW/SAIC Volkswagen.
- Separated independent MIIT `H`-prefix EV identifiers (`HLX` Li Auto, `HXM` Xiaomi, `HJN` NIO) from standard `L`-prefix VINs so automated decoders handle non-L China EVs without false negatives.
- Added linked browser extensions and open-source SDK distributions for direct integration.

## Ecosystem tools & channels

- **Online Decoder & Pre-Export History Check**: [https://www.sinoev.net/vin](https://www.sinoev.net/vin?utm_source=open_dataset&utm_campaign=wmi_v14)
- **Help & VIN Structure Guide**: [https://www.sinoev.net/vin/help](https://www.sinoev.net/vin/help?utm_source=open_dataset&utm_campaign=wmi_v14)
- **Chrome Extension**: [Chrome Web Store](https://chromewebstore.google.com/detail/sinoev-vin-china-ev-decod/mfhjlkpccolkfbcjihhidfmmjannngkj)
- **Microsoft Edge Extension**: [Edge Add-ons](https://microsoftedge.microsoft.com/addons/detail/dfdafopmdgddcobonjhflckkpdnaggkk)
- **JavaScript / TypeScript SDK**: `npm install sinoev-china-vin`
- **Python SDK**: `pip install sinoev-china-vin`

## Dataset files

- `china-ev-wmi-46-codes-2026.csv`: Tabular WMI mapping with manufacturer, prefix family (`L` or `H`), self-serve lookup routing, and SinoEV brand/WMI reference URLs.
- `china-ev-wmi-46-codes-2026.json`: Structured JSON manifest of all 46 WMI records.

## Full 46-WMI summary

| WMI | Brand | Manufacturer | Prefix | Routing |
| :--- | :--- | :--- | :---: | :--- |
| `LGX` | BYD | BYD Auto Co., Ltd. | `L` | Self-serve supported |
| `LC0` | BYD | BYD Auto Industry Company Limited | `L` | Self-serve supported |
| `L6T` | Zeekr / Geely | Zhejiang Geely Holding Group | `L` | Self-serve supported |
| `LB3` | Geely | Zhejiang Geely Automobile Co., Ltd. | `L` | Self-serve supported |
| `LW4` | Li Auto | Li Auto Inc. (Beijing CHJ Automotive) | `L` | Self-serve supported |
| `HLX` | Li Auto | Li Auto Inc. (Independent MIIT H-prefix) | `H` | Manual specialist check |
| `LSJ` | MG / SAIC | SAIC Motor Passenger Vehicle Co., Ltd. | `L` | Self-serve supported |
| `L1N` | XPeng | Guangzhou Xiaopeng Motors Technology Co., Ltd. | `L` | Self-serve supported |
| `LMV` | XPeng | XPeng Motors (Early Haima Production) | `L` | Self-serve supported |
| `LNB` | Xiaomi / BAIC | BAIC Motor / Beijing Automotive Group | `L` | Self-serve supported |
| `HXM` | Xiaomi | Xiaomi Auto Technology Co., Ltd. (Independent MIIT H-prefix) | `H` | Manual specialist check |
| `LJ1` | NIO / JAC | Anhui Jianghuai Automobile Group (JAC / NIO) | `L` | Self-serve supported |
| `HJN` | NIO | NIO Technology (Anhui) Co., Ltd. (Independent MIIT H-prefix) | `H` | Manual specialist check |
| `LFV` | FAW-Volkswagen | FAW-Volkswagen Automotive Co., Ltd. | `L` | Self-serve supported |
| `LSV` | SAIC Volkswagen | SAIC Volkswagen Automotive Co., Ltd. | `L` | Self-serve supported |
| `LRW` | Tesla China | Tesla (Shanghai) Co., Ltd. | `L` | Self-serve supported |
| `LVV` | Chery | Chery Automobile Co., Ltd. | `L` | Self-serve supported |
| `LVT` | Chery / Jetour | Chery Automobile Co., Ltd. (Jetour & Commercial) | `L` | Self-serve supported |
| `LFZ` | Leapmotor | Zhejiang Leapmotor Technology Co., Ltd. | `L` | Self-serve supported |
| `LM8` | AITO / Seres | Seres Automobile Co., Ltd. | `L` | Self-serve supported |
| `LS6` | Changan / Deepal | Chongqing Changan Automobile Co., Ltd. | `L` | Self-serve supported |
| `LS4` | Changan | Chongqing Changan Automobile Co., Ltd. | `L` | Self-serve supported |
| `LS5` | Changan | Chongqing Changan Automobile Co., Ltd. | `L` | Self-serve supported |
| `LTV` | FAW Toyota | FAW Toyota Motor Co., Ltd. | `L` | Self-serve supported |
| `LVG` | GAC Toyota | GAC Toyota Motor Co., Ltd. | `L` | Self-serve supported |
| `LHG` | GAC Honda | GAC Honda Automobile Co., Ltd. | `L` | Self-serve supported |
| `LVH` | Dongfeng Honda | Dongfeng Honda Automobile Co., Ltd. | `L` | Self-serve supported |
| `LNA` | GAC Aion | GAC Aion New Energy Automobile Co., Ltd. | `L` | Self-serve supported |
| `LMG` | GAC Motor | GAC Motor Co., Ltd. | `L` | Self-serve supported |
| `LGW` | GWM / Tank / Haval | Great Wall Motor Co., Ltd. | `L` | Self-serve supported |
| `LDP` | Voyah / Dongfeng | Dongfeng Motor Corporation (Voyah) | `L` | Self-serve supported |
| `LBV` | BMW Brilliance | BMW Brilliance Automotive Ltd. | `L` | Self-serve supported |
| `LE4` | Beijing Benz | Beijing Benz Automotive Co., Ltd. | `L` | Self-serve supported |
| `LDC` | Dongfeng Peugeot-Citroen | Dongfeng Peugeot-Citroen Automobile Co., Ltd. | `L` | Self-serve supported |
| `LZW` | Wuling / SGMW | SAIC-GM-Wuling Automobile Co., Ltd. | `L` | Self-serve supported |
| `LGB` | Dongfeng Nissan | Dongfeng Motor Co., Ltd. (Nissan) | `L` | Self-serve supported |
| `LFP` | FAW Hongqi / Bestune | FAW Car Co., Ltd. | `L` | Self-serve supported |
| `LJD` | Yueda Kia | Jiangsu Yueda Kia Motors Co., Ltd. | `L` | Self-serve supported |
| `LBE` | Beijing Hyundai | Beijing Hyundai Motor Co., Ltd. | `L` | Self-serve supported |
| `LVS` | Changan Ford | Changan Ford Automobile Co., Ltd. | `L` | Self-serve supported |
| `LSG` | SAIC GM | SAIC General Motors Corp., Ltd. | `L` | Self-serve supported |
| `LDN` | Dongfeng | Dongfeng Motor Corporation | `L` | Self-serve supported |
| `LN8` | China Manufacturer | China Passenger Vehicle Manufacturer (LN8) | `L` | Self-serve supported |
| `LA9` | China Specialty EV | China Low-Volume / Specialty EV Manufacturer (LA9) | `L` | Self-serve supported |
| `L2C` | Chery Jaguar Land Rover | Chery Jaguar Land Rover Automotive Co., Ltd. | `L` | Self-serve supported |
| `LLV` | Lifan / Livan | Chongqing Lifan / Livan Automotive | `L` | Self-serve supported |

## License

MIT / CC-BY-4.0 (Attribution required with link to [https://www.sinoev.net/vin](https://www.sinoev.net/vin?utm_source=open_dataset&utm_campaign=wmi_v14)).
