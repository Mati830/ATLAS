"""Uso:
  python run_backtest.py --segment dev
  python run_backtest.py --segment validation
  python run_backtest.py --segment holdout --final-confirm   # se registra cada acceso
Sin CSV en data/, usa datos SINTÉTICOS (solo para probar el código)."""
import argparse, hashlib, json, sys
from datetime import datetime
from pathlib import Path
import pandas as pd
from atlas.config import Config, STRATEGY_VERSION
from atlas.data import load_dir, synthetic_set
from atlas.evaluate import run_all, window_table, verdict
from atlas.strategies import AtlasSwing, default_set


def segment_bounds(n, cfg, seg):
    a = int(n * cfg.dev_frac)
    b = int(n * (cfg.dev_frac + cfg.val_frac))
    lo, hi = {"dev": (0, a), "validation": (a, b), "holdout": (b, n)}[seg]
    return max(lo, cfg.warmup_days), hi


def fmt(m):
    return (f"{m['name']:<20} final ${m['final']:>8.2f}  gan ${m['profit']:>7.2f}  "
            f"TWR {m['twr']*100:>7.1f}%  MDD {m['mdd']*100:>6.1f}%  Sharpe {m['sharpe']:>5.2f}  "
            f"ops {m['trades']:>3}  costos ${m['costs']:>6.2f}  invertido {m['time_invested']*100:>4.0f}%")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--segment", choices=["dev", "validation", "holdout"], default="dev")
    p.add_argument("--data-dir", default="data")
    p.add_argument("--final-confirm", action="store_true")
    args = p.parse_args()
    cfg = Config()

    if args.segment == "holdout":
        if not args.final_confirm:
            sys.exit("El hold-out se mira UNA vez, con la versión congelada. Usá --final-confirm.")
        h = hashlib.sha256(json.dumps(AtlasSwing().params(), sort_keys=True).encode()).hexdigest()[:10]
        with open("holdout_access.log", "a") as f:
            f.write(f"{datetime.now().isoformat()} version={STRATEGY_VERSION} params={h}\n")

    datasets = load_dir(args.data_dir) if list(Path(args.data_dir).glob("*.csv")) else None
    if datasets is None:
        print("*** SIN DATOS REALES: usando datos SINTÉTICOS. Los números NO significan nada. ***\n")
        datasets = synthetic_set()

    print(f"ATLAS v{STRATEGY_VERSION} | segmento: {args.segment} | aportes: ${cfg.initial_capital:.0f} "
          f"+ ${cfg.monthly_contribution:.0f}/mes | costos: {cfg.costs}\n")
    for name, df in datasets.items():
        lo, hi = segment_bounds(len(df), cfg, args.segment)
        if hi - lo < cfg.window_days:
            print(f"{name}: segmento muy corto, se omite\n"); continue
        m = run_all(df, cfg, lo, hi)
        print(f"== {name}  ({df.index[lo].date()} a {df.index[hi-1].date()})")
        for s in default_set():
            print(fmt(m[s.name]))
        w = window_table(df, cfg, lo, hi)
        v = verdict(m, w, cfg)
        print(f"Ventanas {cfg.window_days}d: ATLAS gana {int(w['atlas_wins'].sum())}/{len(w)}  "
              f"regímenes ganados: {v['regimenes_ganados']}")
        print(f"Veredicto (criterio fijado de antemano): {'PASA' if v['PASA'] else 'NO PASA'}\n")


if __name__ == "__main__":
    main()
