import { analyzeChinaVin, CHINA_WMI_CATALOG } from './index';

const args = process.argv.slice(2);
if (args.length === 0 || args.includes('--help') || args.includes('-h')) {
  console.log('Usage: sinoev-vin <VIN> | --wmi-count');
  process.exit(0);
}

if (args.includes('--wmi-count')) {
  console.log(JSON.stringify({ wmiCount: CHINA_WMI_CATALOG.length }));
  process.exit(0);
}

const analysis = analyzeChinaVin(args[0]);
console.log(JSON.stringify(analysis, null, 2));
