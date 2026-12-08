"""Command-line checking and CSV/JSON report export."""
import argparse
import csv
import json
from pathlib import Path
from checker import compare, MAX_TEXT

def read_text(path):
    with Path(path).open(encoding='utf-8') as f:
        text=f.read(MAX_TEXT+1)
    if len(text)>MAX_TEXT: raise ValueError(f'Text too long: {path}')
    return text

def save_report(rows, out):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    (out/'report.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding='utf-8')
    fields=['source','score','word_cosine','char_cosine','fuzzy','query_5gram_overlap','flag']
    with (out/'report.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore'); writer.writeheader()
        for row in rows:
            # Avoid spreadsheet formula injection from untrusted source names.
            safe=dict(row); safe['source']="'"+row['source'] if row['source'].lstrip().startswith(('=','+','-','@')) else row['source']; writer.writerow(safe)

def main():
    p=argparse.ArgumentParser(); p.add_argument('--query',required=True); p.add_argument('--sources',required=True); p.add_argument('--threshold',type=float,default=65); p.add_argument('--out',default='outputs/check'); a=p.parse_args()
    try:
        files=sorted(Path(a.sources).glob('*.txt'))
        if not 1<=len(files)<=20: raise ValueError('Source directory must contain 1–20 .txt files.')
        rows=compare(read_text(a.query),{f.name:read_text(f) for f in files},a.threshold); save_report(rows,a.out)
        for r in rows: print(f"{r['source']}: {r['score']:.2f}% | {'Review' if r['flag'] else 'Below threshold'}")
    except (ValueError,OSError,UnicodeError) as exc: p.exit(2,f'Error: {exc}\n')
if __name__=='__main__': main()
