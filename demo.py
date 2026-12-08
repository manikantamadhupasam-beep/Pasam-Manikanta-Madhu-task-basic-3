"""Reproducible demonstration on original fictional text; not a benchmark."""
from pathlib import Path
import json
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from checker import compare
from cli import save_report,read_text
from app import render

def run():
    q=read_text('data/query.txt'); refs={p.name:read_text(p) for p in sorted(Path('data/sources').glob('*.txt'))}
    rows=compare(q,refs); out=Path('outputs/demo'); save_report(rows,out)
    df=pd.DataFrame(rows); labels=[x[3:-4].replace('_',' ') for x in df.source]
    fig,ax=plt.subplots(figsize=(8,4)); ax.barh(labels,df.score); ax.invert_yaxis(); ax.axvline(65,linestyle='--',label='Review threshold'); ax.set(xlim=(0,105),xlabel='Document similarity (%)',title='Demo reference similarity'); ax.legend(); fig.tight_layout(); fig.savefig(out/'01_similarity_scores.png',dpi=130); plt.close(fig)
    fig,ax=plt.subplots(figsize=(9,4)); df.assign(source=labels).set_index('source')[['word_cosine','char_cosine','fuzzy','query_5gram_overlap']].plot.bar(ax=ax); ax.set(ylabel='Score (%)',title='Comparison of similarity methods'); ax.tick_params(axis='x',rotation=15); fig.tight_layout(); fig.savefig(out/'02_metric_comparison.png',dpi=130); plt.close(fig)
    thresholds=[40,50,60,65,70,80,90,100]; counts=[sum(r['flag'] for r in compare(q,refs,t)) for t in thresholds]; fig,ax=plt.subplots(figsize=(7,4)); ax.plot(thresholds,counts,marker='o'); ax.set(xlabel='Review threshold (%)',ylabel='Flagged sources',title='Threshold sensitivity on four demo sources',ylim=(0,4.2)); ax.set_yticks(range(5)); fig.tight_layout(); fig.savefig(out/'03_threshold_sensitivity.png',dpi=130); plt.close(fig)
    (out/'web_demo.html').write_text(render(q,'\n---\n'.join(refs.values()),'65',rows),encoding='utf-8')
    print(df[['source','score','flag']].to_string(index=False)); return df
if __name__=='__main__': run()
