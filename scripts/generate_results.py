"""Regenerate benchmark figures and summary from the seven saved CSV files."""
from pathlib import Path
import argparse
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results', type=Path, default=Path('results'))
    parser.add_argument('--output', type=Path, default=Path('plots'))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    data = {p.stem: pd.read_csv(p) for p in args.results.glob('*.csv')}
    bulk, ratings, lookup, ranges, top, mixed, memory = [data[k] for k in ('bulk_load','rating_throughput','point_lookup','range_queries','top_rated','mixed_workload','memory_usage')]
    full = int(bulk['size'].max())
    print('Measured rows:', sum(len(d) for d in (bulk, ratings, lookup, ranges, top, mixed, memory)))

    def plot(df, x, y, name, title, xlabel, ylabel, group=None, logx=False, logy=False, target=None, sort=True):
        fig, ax = plt.subplots(figsize=(8, 4.5))
        for sol, color in [('Solution1','tab:blue'), ('Solution2','tab:orange')]:
            sub = df[df.solution == sol]
            groups = [(None, sub)] if group is None else list(sub.groupby(group))
            for i, (key, frame) in enumerate(groups):
                stats = frame.groupby(x)[y].agg(['mean','std']).reset_index()
                if sort:
                    stats = stats.sort_values(x)
                ax.errorbar(stats[x], stats['mean'], yerr=stats['std'].fillna(0), label=sol if key is None else f'{sol} / {key}', color=color, linestyle=['-','--',':'][i % 3], marker='o', markersize=3, capsize=2, linewidth=1.2)
        if target is not None:
            ax.axhline(target, color='gray', linestyle=':', label='Target')
        if logx: ax.set_xscale('log')
        if logy: ax.set_yscale('log')
        ax.set(title=title, xlabel=xlabel, ylabel=ylabel)
        ax.grid(True, alpha=.2)
        ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(args.output / name, dpi=180)
        plt.close(fig)

    plot(bulk,'size','time_ms','01_bulk_load.png','Movie loading via insertMovie','Movies','Time (ms)',logx=True,logy=True)
    plot(ratings,'ratings_added','ratings_per_second','02_rating_throughput.png','Rating update throughput','Ratings added','Ratings per second',logx=True,logy=True,target=1e6)
    plot(lookup,'size','avg_latency_us','03_point_lookup.png','Point lookup latency','Movies','Latency (µs)',group='workload',logx=True,logy=True)
    plot(ranges,'size','avg_latency_ms','04_range_scaling.png','Range query latency by catalogue size','Movies','Latency (ms)',group='range_years',logx=True,logy=True)
    # Average result size is deterministic across trials for a given workload.
    plot(ranges[ranges.avg_result_size > 0],'avg_result_size','avg_latency_ms','05_range_result_size.png','Range query latency by returned movies','Mean returned movies','Latency (ms)',logx=True,logy=True)
    plot(top,'range_years','avg_latency_ms','06_top_rated_latency.png','Top-rated query latency','Range width (years)','Latency (ms)',logy=True)
    plot(top,'range_years','heap_operations','07_heap_operations.png','Heap insertions and removals per 500 queries','Range width (years)','Heap operations',logy=True)
    plot(mixed,'size','ops_per_second','08_mixed_workload.png','Mixed workload throughput','Initial movies','Operations per second',group='lookup_percent',logx=True,logy=True)
    plot(memory,'size','bytes_per_movie','09_memory_usage.png','Estimated index memory','Movies','Bytes per movie',target=150)

    metrics = [
        ('Random ID lookup','µs',1,'<=',lookup[(lookup['size']==full)&(lookup.workload=='random')],'avg_latency_us',1,3),
        ('10-year range','ms',10,'<=',ranges[(ranges['size']==full)&(ranges.range_years==10)],'avg_latency_ms',1,3),
        ('10-year top 10','ms',50,'<=',top[(top['size']==full)&(top.range_years==10)&(top.k==10)&(top.min_ratings==50)],'avg_latency_ms',1,3),
        ('Rating updates','million/s',1,'>=',ratings[ratings.requested_size.astype(str)=='all'],'ratings_per_second',1e6,2),
        ('Movie load','ms',1000,'<=',bulk[bulk['size']==full],'time_ms',1,2),
        ('Index memory','bytes/movie',150,'<=',memory[memory['size']==full],'bytes_per_movie',1,2),
    ]
    rows=[]
    for metric,unit,target,op,df,col,scale,decimals in metrics:
        row={'metric':metric,'unit':unit,'target':f'{op}{target}'}
        for sol in ('Solution1','Solution2'):
            vals=df.loc[df.solution==sol,col]/scale
            if len(vals)!=5: raise ValueError(f'{metric}: expected five trials for {sol}, got {len(vals)}')
            mean=vals.mean()
            row[sol]=f'{mean:.{decimals}f}'
            row[sol+'_pass']=bool(mean<=target if op=='<=' else mean>=target)
        rows.append(row)
    summary=pd.DataFrame(rows)
    summary.to_csv(args.output/'performance_summary.csv',index=False)
    print(summary.to_string(index=False))
    # Grouped statistics for all measured columns, useful for report tables.
    for name, frame in data.items():
        keys=[c for c in ('solution','size','requested_size','workload','range_years','k','min_ratings','lookup_percent','insert_percent') if c in frame]
        values=[c for c in frame.select_dtypes('number').columns if c not in keys and c!='trial']
        stats=frame.groupby(keys,dropna=False)[values].agg(['mean','std'])
        stats.columns=['_'.join(c) for c in stats.columns]
        stats.reset_index().to_csv(args.output/f'{name}_statistics.csv',index=False)
    print(f'Wrote nine plots and eight tables to {args.output}')


if __name__ == '__main__':
    main()
