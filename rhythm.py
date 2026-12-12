"""Reproducible audio rhythm analysis using STFT spectral flux."""
import argparse, csv, json
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy import signal
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def analyze(path):
    x, sr = sf.read(path, always_2d=True)
    x = x.mean(axis=1)
    if len(x) < sr*3: raise ValueError('Audio must be at least three seconds')
    if not np.isfinite(x).all(): raise ValueError('Non-finite audio')
    if sr != 22050:
        from math import gcd
        g=gcd(sr,22050); x=signal.resample_poly(x,22050//g,sr//g); sr=22050
    f,t,z=signal.stft(x,sr,nperseg=1024,noverlap=804)
    mag=np.abs(z); log=np.log1p(100*mag)
    flux=np.maximum(np.diff(log,axis=1,prepend=log[:,:1]),0).mean(axis=0)
    dt=t[1]-t[0]; centered=flux-flux.mean()
    ac=signal.correlate(centered,centered,mode='full')[len(flux)-1:]
    lo=int(np.ceil(60/(200*dt))); hi=min(len(ac)-1,int(np.floor(60/(55*dt))))
    peaks,_=signal.find_peaks(ac); candidates=peaks[(peaks>=lo)&(peaks<=hi)]
    bpm=None; strength=0.; beats=np.array([])
    onsets,_=signal.find_peaks(flux,distance=max(1,int(.12/dt)),prominence=max(1e-8, .15*flux.max()))
    if len(candidates) and ac[0]>1e-12:
        lag=int(candidates[np.argmax(ac[candidates])]); strength=float(ac[lag]/ac[0])
        if strength>=.12:
            bpm=60/(lag*dt)
            phase=int(np.argmax([flux[p::lag].sum() for p in range(lag)]))
            beats=t[np.arange(phase,len(t),lag)]
    power=mag**2; denom=power.sum(axis=0); valid=denom>1e-14
    centroid=np.divide((f[:,None]*power).sum(axis=0),denom,out=np.zeros_like(denom),where=valid)
    result={'file':str(path),'duration_seconds':round(len(x)/sr,3),'tempo_bpm':None if bpm is None else round(bpm,2),'periodicity':round(strength,4),'onset_count':len(onsets),'onsets_per_second':round(len(onsets)/(len(x)/sr),3),'spectral_centroid_hz':round(float(centroid[valid].mean()) if valid.any() else 0,2),'rms':round(float(np.sqrt(np.mean(x*x))),5),'beat_times_seconds':beats.round(3).tolist(),'onset_times_seconds':t[onsets].round(3).tolist()}
    return result,(x,sr,t,flux,beats,t[onsets])


def plot(trace,path):
    x,sr,t,flux,beats,onsets=trace
    fig,ax=plt.subplots(2,1,figsize=(10,5),sharex=True)
    ax[0].plot(np.arange(len(x))/sr,x,lw=.5); ax[0].set_ylabel('Amplitude')
    ax[1].plot(t,flux,label='Spectral flux'); ax[1].vlines(beats,0,flux.max(),alpha=.35,label='Estimated beats'); ax[1].scatter(onsets,np.interp(onsets,t,flux),s=10,label='Onsets'); ax[1].legend(); ax[1].set_xlabel('Seconds'); fig.tight_layout(); fig.savefig(path,dpi=130); plt.close(fig)


def run(root,out):
    root=Path(root); out=Path(out); out.mkdir(parents=True,exist_ok=True)
    files=[root] if root.is_file() else sorted(p for p in root.rglob('*') if p.suffix.lower() in {'.wav','.flac','.au','.ogg'})
    if not files: raise ValueError('No supported audio files found')
    rows=[]; errors=[]
    for i,p in enumerate(files):
        try:
            r,trace=analyze(p); r['file']=p.name if root.is_file() else p.relative_to(root).as_posix(); r['genre']=p.parent.name; r['plot']=f'track_{i:04d}.png'; plot(trace,out/r['plot']); rows.append(r)
        except Exception as e: errors.append({'file':str(p),'error':str(e)})
    (out/'tracks.json').write_text(json.dumps(rows,indent=2)); (out/'errors.json').write_text(json.dumps(errors,indent=2))
    fields=['file','genre','duration_seconds','tempo_bpm','periodicity','onset_count','onsets_per_second','spectral_centroid_hz','rms','plot']
    with (out/'tracks.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=fields,extrasaction='ignore'); w.writeheader(); w.writerows(rows)
    import html
    esc=lambda v:html.escape(str(v))
    table=''.join('<tr>'+''.join(f'<td>{esc(r[k])}</td>' for k in ['file','genre','tempo_bpm','onset_count','spectral_centroid_hz'])+f'<td><a href="{r["plot"]}">Plot</a></td></tr>' for r in rows)
    groups={}
    for r in rows: groups.setdefault(r['genre'],[]).append(r)
    summary=[]
    for genre,rs in sorted(groups.items()):
        tempos=[r['tempo_bpm'] for r in rs if r['tempo_bpm'] is not None]; summary.append({'genre':genre,'tracks':len(rs),'mean_tempo_bpm':round(float(np.mean(tempos)),2) if tempos else None,'tempo_estimates':len(tempos),'mean_onsets_per_second':round(float(np.mean([r['onsets_per_second'] for r in rs])),3)})
    (out/'genre_summary.json').write_text(json.dumps(summary,indent=2))
    (out/'index.html').write_text('<!doctype html><meta charset="utf-8"><title>Rhythm analysis</title><style>body{font:16px system-ui;max-width:1000px;margin:40px auto;padding:16px}td,th{padding:10px;border-bottom:1px solid #ddd}table{width:100%;text-align:left}</style><h1>Music rhythm analysis</h1><p>Tempo is an estimate, not ground truth. None means insufficient periodicity.</p><h2>Group summary</h2><pre>'+esc(json.dumps(summary,indent=2))+'</pre><h2>Tracks</h2><table><tr><th>File</th><th>Group</th><th>BPM</th><th>Onsets</th><th>Centroid Hz</th><th>Figure</th></tr>'+table+'</table><p>Failed files: '+str(len(errors))+' (see errors.json)</p>')
    if not rows: raise RuntimeError('All files failed; see errors.json')
    return rows

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('input'); p.add_argument('--out',default='results/run'); a=p.parse_args(); print(f'Analyzed {len(run(a.input,a.out))} tracks')
