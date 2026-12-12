import numpy as np
import soundfile as sf
import pytest
from demo import generate
from rhythm import analyze,run

def test_known_tempo(tmp_path):
    generate(tmp_path); r,_=analyze(tmp_path/'beat_120_noise_0.wav'); assert abs(r['tempo_bpm']-120)<3

def test_silence(tmp_path):
    p=tmp_path/'silence.wav'; sf.write(p,np.zeros(22050*4),22050); r,_=analyze(p); assert r['tempo_bpm'] is None; assert r['onset_count']==0

def test_short(tmp_path):
    p=tmp_path/'short.wav'; sf.write(p,np.zeros(100),22050)
    with pytest.raises(ValueError): analyze(p)

def test_reports(tmp_path):
    generate(tmp_path/'audio'); rows=run(tmp_path/'audio'/'beat_90_noise_0.wav',tmp_path/'out'); assert len(rows)==1; assert (tmp_path/'out'/'index.html').exists()
