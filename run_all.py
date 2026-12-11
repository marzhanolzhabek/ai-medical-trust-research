"""Reproduce the paper and open its generated PDF figures."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

from src import process_data, benchmark

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--no-show', action='store_true', help='Generate figures without opening PDF windows')
    args = parser.parse_args()
    os.chdir(ROOT)
    process_data.main()
    benchmark.main()
    for name in ('fig1_trust_by_age.pdf', 'fig2_trust_distribution.pdf', 'fig1_latency_vs_load.pdf', 'fig2_distribution_boxplot.pdf'):
        path = ROOT / 'reports' / 'figures' / name
        if not path.is_file():
            raise FileNotFoundError(path)
        print(f'Figure: {path}', flush=True)
        if not args.no_show:
            try:
                if sys.platform == 'win32':
                    os.startfile(str(path))
                elif sys.platform == 'darwin':
                    subprocess.Popen(['open', str(path)])
                elif os.environ.get('DISPLAY') or os.environ.get('WAYLAND_DISPLAY'):
                    subprocess.Popen(['xdg-open', str(path)])
            except OSError as exc:
                print(f'Could not open PDF viewer: {exc}', file=sys.stderr)


if __name__ == '__main__':
    main()
