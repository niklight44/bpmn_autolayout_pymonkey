const esbuild = require('esbuild');
const path = require('path');

const root = __dirname;
const outfile = path.join(root, 'vendor', 'bpmn-auto-layout.bundle.cjs');

esbuild.build({
  entryPoints: [require.resolve('bpmn-auto-layout')],
  bundle: true,
  platform: 'neutral',
  format: 'cjs',
  target: ['es2020'],
  outfile,
  logLevel: 'info',
}).catch((err) => {
  console.error(err);
  process.exit(1);
});
