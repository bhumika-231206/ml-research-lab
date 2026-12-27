"""Headless Chromium smoke check for the generated multi-run dashboard."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

HARNESS = r"""
<script>
try {
  if (document.getElementById('n-trials').textContent !== '130') throw Error('trial count');
  if (document.getElementById('n-runs').textContent !== '2') throw Error('run count');
  [...document.querySelectorAll('#nav button')].find(b => b.textContent === 'Wine benchmark').click();
  const metric = document.getElementById('metric');
  metric.value = 'macro_f1'; metric.dispatchEvent(new Event('change'));
  const cmp = document.getElementById('compare');
  cmp.value = '1'; cmp.dispatchEvent(new Event('change'));
  if (!document.getElementById('summary').textContent.includes('logistic clean')) throw Error('summary');
  if (!document.getElementById('summary').textContent.includes('Other mean')) throw Error('compare');
  if (!document.getElementById('bars').querySelector('svg')) throw Error('chart');
  const condition = document.getElementById('condition');
  condition.value = 'logistic_clean'; condition.dispatchEvent(new Event('change'));
  if (document.querySelectorAll('#seedplot circle').length !== 10) throw Error('seed plot');
  const search = document.getElementById('search');
  search.value='iris'; search.dispatchEvent(new Event('input'));
  if (document.querySelectorAll('#nav button').length !== 1) throw Error('filter');
  document.body.setAttribute('data-smoke','passed');
} catch(e) { document.body.setAttribute('data-smoke','failed: '+e.message); }
</script>
"""


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dashboard", type=Path)
    p.add_argument("--chrome", default="google-chrome")
    args = p.parse_args()
    html = args.dashboard.read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)/"smoke.html"
        path.write_text(html.replace("</body>", HARNESS+"</body>"), encoding="utf-8")
        # Temporary browser profile only; not the user's browser or account.
        result = subprocess.run([args.chrome, "--headless", "--disable-gpu", "--no-sandbox",
                                 "--disable-dev-shm-usage", "--disable-background-networking",
                                 "--no-first-run", "--user-data-dir="+str(Path(temp)/"profile"),
                                 "--dump-dom", path.as_uri()], capture_output=True, text=True,
                                timeout=60, env=dict(os.environ))
        if result.returncode or 'data-smoke="passed"' not in result.stdout:
            raise RuntimeError("Browser smoke failed: "+result.stderr[-1500:]+" "+result.stdout[-500:])
    print("Browser smoke passed: filters, chart, run comparison, 10 seed points.")


if __name__ == "__main__":
    main()
