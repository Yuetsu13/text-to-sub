'use strict';
const fs = require('fs');
const path = require('path');
const os = require('os');
const cp = require('child_process');

exports.ensure = function(root, status, options = {}) {
  const python = options.python || '/Library/Frameworks/Python.framework/Versions/3.13/bin/python3.13';
  const support = options.support || path.join(os.homedir(), 'Library', 'Application Support', 'Text to Sub', 'zxp');
  if (!fs.existsSync(python)) return Promise.reject(new Error('同梱のPythonインストーラを実行してから、パネルを開き直してください。'));
  fs.mkdirSync(support, {recursive: true});
  const logPath = path.join(support, 'setup.log');
  return new Promise((resolve, reject) => {
    const output = fs.createWriteStream(logPath, {flags: 'a'});
    output.write('\n' + new Date().toISOString() + '\n');
    const env = Object.assign({}, process.env, {PYTHONUNBUFFERED: '1'});
    delete env.PYTHONPATH; delete env.PYTHONHOME;
    const proc = cp.spawn(python, ['-I', path.join(root, 'engine', 'setup_runtime.py'), '--support', support], {shell: false, env});
    let pending = '', result = null;
    const line = text => {
      if (text.startsWith('TEXT_TO_SUB_READY=')) {
        try { result = JSON.parse(text.slice('TEXT_TO_SUB_READY='.length)); } catch (_) {}
      } else if (/[ぁ-んァ-ヶ一-龠]/.test(text)) status(text);
    };
    proc.stdout.on('data', chunk => {
      output.write(chunk); pending += chunk.toString();
      const lines = pending.split(/\r?\n/); pending = lines.pop(); lines.forEach(line);
    });
    proc.stderr.on('data', chunk => output.write(chunk));
    proc.on('error', () => { output.end(); reject(new Error('公式Pythonを起動できませんでした。記録: ' + logPath)); });
    proc.on('close', code => {
      if (pending) line(pending); output.end();
      if (code === 0 && result && fs.existsSync(result.python)) resolve(result);
      else reject(new Error('初回の準備に失敗しました。もう一度「字幕を生成」を押してください。記録: ' + logPath));
    });
  });
};
