"""Generate original synthetic percussion signals with known beat times."""
from pathlib import Path
import json
import numpy as np
import soundfile as sf
from rhythm import run

def generate(root):
    root=Path(root); root.mkdir(parents=True,exist_ok=True); rng=np.random.default_rng(42); sr=22050; truth={}
    for bpm in [72,90,120,150,180]:
        for noise in [0,.025]:
            x=rng.normal(0,noise,sr*12); tt=np.arange(int(.07*sr))/sr; pulse=.65*np.sin(2*np.pi*180*tt)*np.exp(-tt*65)
            for b in np.arange(.25,11.9,60/bpm):
                j=int(b*sr); x[j:j+len(pulse)]+=pulse
            name=f'beat_{bpm}_noise_{noise}.wav'; sf.write(root/name,x,sr); truth[name]=bpm
    return truth

if __name__=='__main__':
    truth=generate('data/demo'); rows=run('data/demo','results/demo'); errors=[abs(r['tempo_bpm']-truth[r['file']]) for r in rows if r['tempo_bpm'] is not None]; report={'tracks':len(rows),'estimated':len(errors),'tempo_mae_bpm':round(float(np.mean(errors)),3),'within_5_percent':sum(r['tempo_bpm'] is not None and abs(r['tempo_bpm']-truth[r['file']])<=truth[r['file']]*.05 for r in rows)/len(rows),'ground_truth_bpm':truth}; Path('results/demo/benchmark.json').write_text(json.dumps(report,indent=2)); print(json.dumps(report,indent=2))
