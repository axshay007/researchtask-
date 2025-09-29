import argparse
from typing import Optional, Iterable, Tuple
from datasets import load_dataset
import pandas as pd

def wc(s: str) -> int:
    return len([t for t in str(s).split() if t])

def extract(ex: dict, en_col: Optional[str], hi_col: Optional[str]) -> Tuple[Optional[str], Optional[str]]:
    if en_col and hi_col:
        return ex.get(en_col), ex.get(hi_col)
    tr = ex.get('translation')
    if isinstance(tr, dict):
        return tr.get('en'), tr.get('hi')
    return ex.get('en'), ex.get('hi')

def main(argv: Optional[Iterable[str]] = None) -> None:
    p = argparse.ArgumentParser()
    p.add_argument('--dataset', required=True)
    p.add_argument('--split', default='train')
    p.add_argument('--output', required=True)
    p.add_argument('--en-col')
    p.add_argument('--hi-col')
    p.add_argument('--min-words', type=int, default=5)
    p.add_argument('--max-words', type=int, default=50)
    p.add_argument('--max-diff', type=int, default=10)
    p.add_argument('--limit', type=int)
    args = p.parse_args()

    ds = load_dataset(args.dataset, split=args.split)
    rows = []
    kept = 0
    for ex in ds:
        en, hi = extract(ex, args.en_col, args.hi_col)
        if not en or not hi:
            continue
        wce = wc(en); wch = wc(hi)
        if not (args.min_words <= wce <= args.max_words and args.min_words <= wch <= args.max_words):
            continue
        diff = wce - wch
        if not (-args.max_diff <= diff <= args.max_diff):
            continue
        rows.append((en, hi, wce, wch, diff))
        kept += 1
        if args.limit and kept >= args.limit:
            break

    df = pd.DataFrame(rows, columns=['English Sentences','Hindi Sentences','Word Count (English)','Word Count (Hindi)','Difference between Word Count (English) and Word Count (Hindi)'])
    df.to_excel(args.output, index=False)
    print('Wrote', args.output)

if __name__ == '__main__':
    main()
